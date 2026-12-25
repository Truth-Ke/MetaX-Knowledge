// C500 real-hardware verification probe for merged MetaX-Knowledge claims (2026-12-24).
// Deterministic, self-contained; run on one idle C500 GPU with:
//   CUDA_VISIBLE_DEVICES=4 MACA_VISIBLE_DEVICES=4 ./probe
#include <mc_runtime.h>
#include <common/maca_bfloat16.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <vector>

#define MC_CHECK(expr) do { \
  mcError_t e__ = (expr); \
  if ((int)e__ != 0) { \
    std::fprintf(stderr, "MACA_ERROR rc=%d expr=%s line=%d\n", (int)e__, #expr, __LINE__); \
    std::exit(1); \
  } \
} while (0)

static __host__ __device__ uint32_t f2u(float f) {
  union { float f; uint32_t u; } v; v.f = f; return v.u;
}
static __host__ __device__ float u2f(uint32_t u) {
  union { float f; uint32_t u; } v; v.u = u; return v.f;
}
static double median(std::vector<double> v) {
  if (v.empty()) return 0.0;
  std::sort(v.begin(), v.end());
  size_t n = v.size();
  return (n & 1) ? v[n / 2] : 0.5 * (v[n / 2 - 1] + v[n / 2]);
}

// Check 1: 64-bit ballot + 32-bit truncation + 6-step Wave64 shuffle reduction.
__global__ void k_check1(const float* row, unsigned long long* out_mask,
                         uint32_t* out_mask32, double* out_sum) {
  int lane = threadIdx.x;
  int pred = (lane == 0 || lane == 32 || lane == 63) ? 1 : 0;
  unsigned long long mask = __ballot_sync(0xffffffffffffffffULL, pred);
  uint32_t m32 = (uint32_t)mask;
  double v = (double)row[lane];
  if (lane == 0) v += (double)row[64];
  #pragma unroll
  for (int off = 32; off > 0; off >>= 1) {
    v += __shfl_down_sync(0xffffffffffffffffULL, v, off, 64);
  }
  if (lane == 0) {
    out_mask[0] = mask;
    out_mask32[0] = m32;
    out_sum[0] = v;
  }
}

// Check 2: FMA contraction vs explicit __fmul_rn/__fadd_rn on runtime inputs.
__global__ void k_check2(const float* a_in, const float* b_in,
                         uint32_t* out_bits) {
  if (threadIdx.x != 0) return;
  float a = a_in[0], b = b_in[0];
  float v_fma = fmaf(a, b, -1.0f);
  float v_rn = __fadd_rn(__fmul_rn(a, b), -1.0f);
  float v_def = a * b - 1.0f;  // -O2 default: observes contraction behavior
  out_bits[0] = f2u(v_fma);
  out_bits[1] = f2u(v_rn);
  out_bits[2] = f2u(v_def);
  out_bits[3] = f2u(a);
  out_bits[4] = f2u(b);
}

// Check 3: FP32->BF16 midpoint tie (software RNE vs __float2bfloat16[_rn]).
__global__ void k_check3(const uint32_t* in_bits, uint16_t* sw_out,
                         uint16_t* hw_out, uint16_t* hw_rn_out) {
  int i = threadIdx.x;
  if (i >= 2) return;
  uint32_t bits = in_bits[i];
  uint32_t lsb = (bits >> 16) & 1u;
  uint16_t sw = (uint16_t)((bits + 0x7fffu + lsb) >> 16);
  float f = u2f(bits);
  __maca_bfloat16 b = __float2bfloat16(f);
  __maca_bfloat16 brn = __float2bfloat16_rn(f);
  union { __maca_bfloat16 b; uint16_t u; } ub, ubr;
  ub.b = b; ubr.b = brn;
  uint16_t hu = ub.u, hurn = ubr.u;
  sw_out[i] = sw;
  hw_out[i] = hu;
  hw_rn_out[i] = hurn;
}

// Check 4: 2-read-1-write FP32 vector add kernel.
__global__ void k_add_f32(const float* a, const float* b, float* out, int n) {
  int idx = blockIdx.x * blockDim.x + threadIdx.x;
  int stride = blockDim.x * gridDim.x;
  for (int i = idx; i < n; i += stride) out[i] = a[i] + b[i];
}

// Check 5: small single-block 64-thread FP64 shuffle-reduction kernel.
__global__ void k_small_fp64_reduce(const double* in, double* out) {
  int lane = threadIdx.x;
  double v = in[lane];
  #pragma unroll
  for (int off = 32; off > 0; off >>= 1) {
    v += __shfl_down_sync(0xffffffffffffffffULL, v, off, 64);
  }
  if (lane == 0) out[0] = v;
}

int main() {
  std::printf("PROBE_BEGIN C500_MACA_CLAIMS\n");
  int dev = 0;
  mcDeviceProp_t prop;
  std::memset(&prop, 0, sizeof(prop));
  if (mcGetDeviceProperties(&prop, dev) == mcSuccess) {
    std::printf("DEVICE {\"name\":\"%s\",\"multi_processor_count\":%d,\"warp_size\":%d,"
                "\"shared_memory_per_block\":%zu,\"total_memory\":%zu}\n",
                prop.name, prop.multiProcessorCount, prop.warpSize,
                (size_t)prop.sharedMemPerBlock, (size_t)prop.totalGlobalMem);
  }

  // ---- Check 1 ----
  std::vector<float> hrow(65, 0.0f);
  hrow[32] = 1.0f; hrow[63] = 1.0f; hrow[64] = 1.0f;
  float* drow = nullptr;
  unsigned long long* dmask = nullptr;
  uint32_t* dmask32 = nullptr;
  double* dsum = nullptr;
  MC_CHECK(mcMalloc((void**)&drow, 65 * sizeof(float)));
  MC_CHECK(mcMalloc((void**)&dmask, sizeof(unsigned long long)));
  MC_CHECK(mcMalloc((void**)&dmask32, sizeof(uint32_t)));
  MC_CHECK(mcMalloc((void**)&dsum, sizeof(double)));
  MC_CHECK(mcMemcpy(drow, hrow.data(), 65 * sizeof(float), mcMemcpyHostToDevice));
  k_check1<<<1, 64>>>(drow, dmask, dmask32, dsum);
  MC_CHECK(mcDeviceSynchronize());
  unsigned long long h_mask = 0; uint32_t h_mask32 = 0; double h_sum = 0;
  MC_CHECK(mcMemcpy(&h_mask, dmask, sizeof(h_mask), mcMemcpyDeviceToHost));
  MC_CHECK(mcMemcpy(&h_mask32, dmask32, sizeof(h_mask32), mcMemcpyDeviceToHost));
  MC_CHECK(mcMemcpy(&h_sum, dsum, sizeof(h_sum), mcMemcpyDeviceToHost));
  std::printf("CHECK1_WAVE64 {\"ballot_hex\":\"0x%016llx\",\"ballot_expected\":\"0x8000000100000001\","
              "\"mask32_hex\":\"0x%08x\",\"mask32_expected\":\"0x00000001\","
              "\"shuffle_sum\":%.9g,\"shuffle_sum_expected\":3.0,"
              "\"ballot_match\":%s,\"trunc_match\":%s,\"sum_match\":%s}\n",
              h_mask, h_mask32, h_sum,
              h_mask == 0x8000000100000001ULL ? "true" : "false",
              h_mask32 == 0x1u ? "true" : "false",
              std::fabs(h_sum - 3.0) < 1e-12 ? "true" : "false");

  // ---- Check 2 ----
  float a_host = 1.0f + std::ldexp(1.0f, -13);
  float b_host = 1.0f - std::ldexp(1.0f, -13);
  float* da = nullptr; float* db = nullptr; uint32_t* dbits = nullptr;
  MC_CHECK(mcMalloc((void**)&da, sizeof(float)));
  MC_CHECK(mcMalloc((void**)&db, sizeof(float)));
  MC_CHECK(mcMalloc((void**)&dbits, 5 * sizeof(uint32_t)));
  MC_CHECK(mcMemcpy(da, &a_host, sizeof(float), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(db, &b_host, sizeof(float), mcMemcpyHostToDevice));
  k_check2<<<1, 1>>>(da, db, dbits);
  MC_CHECK(mcDeviceSynchronize());
  uint32_t hbits[5];
  MC_CHECK(mcMemcpy(hbits, dbits, sizeof(hbits), mcMemcpyDeviceToHost));
  std::printf("CHECK2_ROPE_FMA {\"a_bits\":\"0x%08x\",\"b_bits\":\"0x%08x\","
              "\"fmaf_bits\":\"0x%08x\",\"fmul_rn_fadd_rn_bits\":\"0x%08x\","
              "\"default_expr_bits\":\"0x%08x\",\"fmaf_value\":%.9g,"
              "\"fmul_rn_fadd_rn_value\":%.9g,\"default_expr_value\":%.9g,"
              "\"expected_fmaf_bits\":\"0xb2800000\",\"expected_explicit_rn_bits\":\"0x00000000\","
              "\"fmaf_is_minus_2pow26\":%s,\"explicit_rn_is_zero\":%s,"
              "\"default_contracts_to_fma\":%s}\n",
              hbits[3], hbits[4], hbits[0], hbits[1], hbits[2],
              u2f(hbits[0]), u2f(hbits[1]), u2f(hbits[2]),
              hbits[0] == 0xb2800000u ? "true" : "false",
              hbits[1] == 0x00000000u ? "true" : "false",
              hbits[2] == 0xb2800000u ? "true" : "false");

  // ---- Check 3 ----
  uint32_t in_bf[2] = {0x3f808000u, 0x3f818000u};
  uint32_t* din = nullptr;
  uint16_t *dsw = nullptr, *dhw = nullptr, *dhrn = nullptr;
  MC_CHECK(mcMalloc((void**)&din, sizeof(in_bf)));
  MC_CHECK(mcMalloc((void**)&dsw, 2 * sizeof(uint16_t)));
  MC_CHECK(mcMalloc((void**)&dhw, 2 * sizeof(uint16_t)));
  MC_CHECK(mcMalloc((void**)&dhrn, 2 * sizeof(uint16_t)));
  MC_CHECK(mcMemcpy(din, in_bf, sizeof(in_bf), mcMemcpyHostToDevice));
  k_check3<<<1, 2>>>(din, dsw, dhw, dhrn);
  MC_CHECK(mcDeviceSynchronize());
  uint16_t sw[2], hw[2], hrn[2];
  MC_CHECK(mcMemcpy(sw, dsw, sizeof(sw), mcMemcpyDeviceToHost));
  MC_CHECK(mcMemcpy(hw, dhw, sizeof(hw), mcMemcpyDeviceToHost));
  MC_CHECK(mcMemcpy(hrn, dhrn, sizeof(hrn), mcMemcpyDeviceToHost));
  std::printf("CHECK3_BF16_RNE {\"in0\":\"0x%08x\",\"sw0\":\"0x%04x\",\"hw0\":\"0x%04x\","
              "\"hw_rn0\":\"0x%04x\",\"in1\":\"0x%08x\",\"sw1\":\"0x%04x\","
              "\"hw1\":\"0x%04x\",\"hw_rn1\":\"0x%04x\",\"expected0\":\"0x3f80\","
              "\"expected1\":\"0x3f82\",\"sw_match\":%s,\"hw_match\":%s,\"hw_rn_match\":%s}\n",
              in_bf[0], sw[0], hw[0], hrn[0], in_bf[1], sw[1], hw[1], hrn[1],
              (sw[0] == 0x3f80 && sw[1] == 0x3f82) ? "true" : "false",
              (hw[0] == 0x3f80 && hw[1] == 0x3f82) ? "true" : "false",
              (hrn[0] == 0x3f80 && hrn[1] == 0x3f82) ? "true" : "false");

  // ---- Check 4 ----
  const int N = 1048576;
  std::vector<float> hx(N), hy(N), houtA(N), houtB(N);
  for (int i = 0; i < N; ++i) {
    hx[i] = (float)(i % 8);
    hy[i] = 1.0f - hx[i];
  }
  float *dx = nullptr, *dy = nullptr, *doutA = nullptr, *doutB = nullptr;
  MC_CHECK(mcMalloc((void**)&dx, (size_t)N * sizeof(float)));
  MC_CHECK(mcMalloc((void**)&dy, (size_t)N * sizeof(float)));
  MC_CHECK(mcMalloc((void**)&doutA, (size_t)N * sizeof(float)));
  MC_CHECK(mcMalloc((void**)&doutB, (size_t)N * sizeof(float)));
  MC_CHECK(mcMemcpy(dx, hx.data(), (size_t)N * sizeof(float), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dy, hy.data(), (size_t)N * sizeof(float), mcMemcpyHostToDevice));
  const int block = 256;
  const int grid = (N + block - 1) / block;
  k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
  k_add_f32<<<grid, block>>>(dy, dx, doutB, N);
  MC_CHECK(mcDeviceSynchronize());
  MC_CHECK(mcMemcpy(houtA.data(), doutA, (size_t)N * sizeof(float), mcMemcpyDeviceToHost));
  MC_CHECK(mcMemcpy(houtB.data(), doutB, (size_t)N * sizeof(float), mcMemcpyDeviceToHost));
  int mismA = 0, mismB = 0;
  const uint32_t one_bits = 0x3f800000u;
  for (int i = 0; i < N; ++i) {
    if (f2u(houtA[i]) != one_bits) ++mismA;
    if (f2u(houtB[i]) != one_bits) ++mismB;
  }
  std::printf("CHECK4_VECTOR_ADD_VERIFY {\"N\":%d,\"x_i_mod8_y_1_minus_x\":true,"
              "\"outA_mismatch\":%d,\"outB_mismatch\":%d,\"exact_one\":%s}\n",
              N, mismA, mismB, (mismA == 0 && mismB == 0) ? "true" : "false");

  for (int w = 0; w < 10; ++w) {
    k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
    k_add_f32<<<grid, block>>>(dy, dx, doutB, N);
  }
  MC_CHECK(mcDeviceSynchronize());

  mcEvent_t ev0, ev1, ev2;
  MC_CHECK(mcEventCreate(&ev0));
  MC_CHECK(mcEventCreate(&ev1));
  MC_CHECK(mcEventCreate(&ev2));

  const int PAIRS = 31;
  std::vector<double> aa_deltas, ab_deltas;
  std::vector<double> aa_first, aa_second, ab_first, ab_second;
  std::vector<double> ab_A_times, ab_B_times, all_ab_calls;
  std::vector<double> ab_order_second_first, ba_order_second_first;
  std::vector<double> ab_order_BminusA, ba_order_BminusA;
  for (int p = 0; p < PAIRS; ++p) {
    float ms1 = 0.0f, ms2 = 0.0f;
    // A/A pair: same kernel add_f32(x, y) twice.
    MC_CHECK(mcEventRecord(ev0, nullptr));
    k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
    MC_CHECK(mcEventRecord(ev1, nullptr));
    k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
    MC_CHECK(mcEventRecord(ev2, nullptr));
    MC_CHECK(mcDeviceSynchronize());
    MC_CHECK(mcEventElapsedTime(&ms1, ev0, ev1));
    MC_CHECK(mcEventElapsedTime(&ms2, ev1, ev2));
    double t1 = (double)ms1 * 1000.0, t2 = (double)ms2 * 1000.0;
    double d = (t2 - t1) / t1 * 100.0;
    aa_deltas.push_back(d); aa_first.push_back(t1); aa_second.push_back(t2);
    std::printf("PAIR_AA {\"pair\":%d,\"order\":\"AA\",\"first_us\":%.4f,\"second_us\":%.4f,\"delta_pct\":%.6f}\n",
                p + 1, t1, t2, d);
  }
  for (int p = 0; p < PAIRS; ++p) {
    float ms1 = 0.0f, ms2 = 0.0f;
    bool ab_order = (p % 2 == 0);
    double tA = 0.0, tB = 0.0;
    if (ab_order) {
      // A first: add_f32(x, y); B second: add_f32(y, x).
      MC_CHECK(mcEventRecord(ev0, nullptr));
      k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
      MC_CHECK(mcEventRecord(ev1, nullptr));
      k_add_f32<<<grid, block>>>(dy, dx, doutB, N);
      MC_CHECK(mcEventRecord(ev2, nullptr));
      MC_CHECK(mcDeviceSynchronize());
      MC_CHECK(mcEventElapsedTime(&ms1, ev0, ev1));
      MC_CHECK(mcEventElapsedTime(&ms2, ev1, ev2));
      tA = (double)ms1 * 1000.0; tB = (double)ms2 * 1000.0;
    } else {
      // BA order: B first, A second.
      MC_CHECK(mcEventRecord(ev0, nullptr));
      k_add_f32<<<grid, block>>>(dy, dx, doutB, N);
      MC_CHECK(mcEventRecord(ev1, nullptr));
      k_add_f32<<<grid, block>>>(dx, dy, doutA, N);
      MC_CHECK(mcEventRecord(ev2, nullptr));
      MC_CHECK(mcDeviceSynchronize());
      MC_CHECK(mcEventElapsedTime(&ms1, ev0, ev1));
      MC_CHECK(mcEventElapsedTime(&ms2, ev1, ev2));
      tB = (double)ms1 * 1000.0; tA = (double)ms2 * 1000.0;
    }
    double d = (tB - tA) / tA * 100.0;
    double sf = (ms2 - ms1) / ms1 * 100.0;
    ab_deltas.push_back(d);
    ab_first.push_back(ab_order ? tA : tB);
    ab_second.push_back(ab_order ? tB : tA);
    ab_A_times.push_back(tA); ab_B_times.push_back(tB);
    all_ab_calls.push_back(tA); all_ab_calls.push_back(tB);
    if (ab_order) {
      ab_order_second_first.push_back(sf);
      ab_order_BminusA.push_back(d);
    } else {
      ba_order_second_first.push_back(sf);
      ba_order_BminusA.push_back(d);
    }
    std::printf("PAIR_AB {\"pair\":%d,\"order\":\"%s\",\"first_us\":%.4f,\"second_us\":%.4f,"
                "\"A_us\":%.4f,\"B_us\":%.4f,\"B_minus_A_pct\":%.6f,\"second_vs_first_pct\":%.6f}\n",
                p + 1, ab_order ? "AB" : "BA", (double)ms1 * 1000.0, (double)ms2 * 1000.0,
                tA, tB, d, sf);
  }

  auto bootstrap_ci = [&](const std::vector<double>& vals, int reps, double lo, double hi,
                          unsigned seed) {
    std::mt19937 rng(seed);
    std::uniform_int_distribution<size_t> dist(0, vals.size() - 1);
    std::vector<double> meds;
    meds.reserve(reps);
    std::vector<double> sample(vals.size());
    for (int r = 0; r < reps; ++r) {
      for (size_t j = 0; j < vals.size(); ++j) sample[j] = vals[dist(rng)];
      meds.push_back(median(sample));
    }
    std::sort(meds.begin(), meds.end());
    return std::pair<double, double>(meds[(size_t)(lo * (meds.size() - 1))],
                                     meds[(size_t)(hi * (meds.size() - 1))]);
  };
  auto ci_aa = bootstrap_ci(aa_deltas, 10000, 0.025, 0.975, 20261224u);
  auto ci_ab = bootstrap_ci(ab_deltas, 10000, 0.025, 0.975, 20261225u);
  double aa_med = median(aa_deltas), ab_med = median(ab_deltas);
  double ab_order_delta = median(ab_order_second_first);
  double ba_order_delta = median(ba_order_second_first);
  double ab_order_bma = median(ab_order_BminusA);
  double ba_order_bma = median(ba_order_BminusA);
  double base_a_med = median(ab_A_times);
  double swap_b_med = median(ab_B_times);
  double all_med = median(all_ab_calls);
  double bytes = 12.0 * (double)N;
  double bw_A = bytes / (base_a_med * 1e-6) / 1e9;
  double bw_B = bytes / (swap_b_med * 1e-6) / 1e9;
  double bw_all = bytes / (all_med * 1e-6) / 1e9;
  std::printf("CHECK4_VECTOR_ADD_SUMMARY {\"pairs_per_arm\":%d,\"bytes_per_call\":%.0f,"
              "\"aa_median_delta_pct\":%.6f,\"aa_ci95_low_pct\":%.6f,\"aa_ci95_high_pct\":%.6f,"
              "\"ab_median_delta_pct\":%.6f,\"ab_ci95_low_pct\":%.6f,\"ab_ci95_high_pct\":%.6f,"
              "\"ab_order_second_vs_first_pct\":%.6f,\"ba_order_second_vs_first_pct\":%.6f,"
              "\"ab_vs_ba_bias_pct\":%.6f,\"ab_order_B_minus_A_pct\":%.6f,"
              "\"ba_order_B_minus_A_pct\":%.6f,\"base_A_median_us\":%.4f,"
              "\"swapped_B_median_us\":%.4f,\"all_calls_median_us\":%.4f,"
              "\"base_A_bw_gb_s\":%.4f,\"swapped_B_bw_gb_s\":%.4f,\"all_calls_bw_gb_s\":%.4f,"
              "\"aa_first_median_us\":%.4f,\"aa_second_median_us\":%.4f,"
              "\"ab_first_median_us\":%.4f,\"ab_second_median_us\":%.4f,"
              "\"bootstrap_reps\":10000}\n",
              PAIRS, bytes, aa_med, ci_aa.first, ci_aa.second,
              ab_med, ci_ab.first, ci_ab.second,
              ab_order_delta, ba_order_delta, ab_order_delta - ba_order_delta,
              ab_order_bma, ba_order_bma, base_a_med, swap_b_med, all_med,
              bw_A, bw_B, bw_all, median(aa_first), median(aa_second),
              median(ab_first), median(ab_second));

  // ---- Check 5 ----
  std::vector<double> hin(64);
  for (int i = 0; i < 64; ++i) hin[i] = (double)((i * 7) % 13) * 0.125 + 0.5;
  double *din64 = nullptr, *dout64 = nullptr;
  MC_CHECK(mcMalloc((void**)&din64, 64 * sizeof(double)));
  MC_CHECK(mcMalloc((void**)&dout64, sizeof(double)));
  MC_CHECK(mcMemcpy(din64, hin.data(), 64 * sizeof(double), mcMemcpyHostToDevice));
  for (int w = 0; w < 20; ++w) k_small_fp64_reduce<<<1, 64>>>(din64, dout64);
  MC_CHECK(mcDeviceSynchronize());
  double expected_sum = 0.0;
  for (double v : hin) expected_sum += v;
  double hsmall = 0.0;
  MC_CHECK(mcMemcpy(&hsmall, dout64, sizeof(double), mcMemcpyDeviceToHost));
  const int REPS = 200;
  std::vector<double> lat;
  lat.reserve(REPS);
  mcEvent_t evs, eve;
  MC_CHECK(mcEventCreate(&evs));
  MC_CHECK(mcEventCreate(&eve));
  for (int r = 0; r < REPS; ++r) {
    float ms = 0.0f;
    MC_CHECK(mcEventRecord(evs, nullptr));
    k_small_fp64_reduce<<<1, 64>>>(din64, dout64);
    MC_CHECK(mcEventRecord(eve, nullptr));
    MC_CHECK(mcDeviceSynchronize());
    MC_CHECK(mcEventElapsedTime(&ms, evs, eve));
    lat.push_back((double)ms * 1000.0);
  }
  std::vector<double> sorted = lat;
  std::sort(sorted.begin(), sorted.end());
  auto pct = [&](double q) {
    size_t idx = (size_t)std::floor(q * (double)(sorted.size() - 1));
    return sorted[std::min(idx, sorted.size() - 1)];
  };
  double mn = sorted.front(), mx = sorted.back();
  double p5 = pct(0.05), p25 = pct(0.25), p50 = pct(0.50), p75 = pct(0.75), p95 = pct(0.95);
  std::printf("CHECK5_SMALL_KERNEL {\"warmups\":20,\"reps\":%d,\"sum_value\":%.9g,"
              "\"sum_expected\":%.9g,\"sum_match\":%s,\"min_us\":%.4f,\"p5_us\":%.4f,"
              "\"p25_us\":%.4f,\"p50_us\":%.4f,\"p75_us\":%.4f,\"p95_us\":%.4f,"
              "\"max_us\":%.4f,\"iqr_us\":%.4f}\n",
              REPS, hsmall, expected_sum, std::fabs(hsmall - expected_sum) < 1e-12 ? "true" : "false",
              mn, p5, p25, p50, p75, p95, mx, p75 - p25);
  int bin_lo = (int)std::floor(mn);
  int bin_hi = (int)std::floor(mx) + 1;
  for (int b = bin_lo; b < bin_hi; ++b) {
    int cnt = 0;
    for (double t : lat) if (t >= (double)b && t < (double)(b + 1)) ++cnt;
    if (cnt > 0) {
      std::printf("CHECK5_HIST {\"bin\":\"[%d,%d)\",\"count\":%d}\n", b, b + 1, cnt);
    }
  }
  // Also emit the 200 raw samples for transparent distribution inspection.
  std::printf("CHECK5_SAMPLES_US [");
  for (int r = 0; r < REPS; ++r) {
    if (r) std::printf(",");
    std::printf("%.4f", lat[r]);
  }
  std::printf("]\n");

  mcFree(drow); mcFree(dmask); mcFree(dmask32); mcFree(dsum);
  mcFree(da); mcFree(db); mcFree(dbits);
  mcFree(din); mcFree(dsw); mcFree(dhw); mcFree(dhrn);
  mcFree(dx); mcFree(dy); mcFree(doutA); mcFree(doutB);
  mcFree(din64); mcFree(dout64);
  mcEventDestroy(ev0); mcEventDestroy(ev1); mcEventDestroy(ev2);
  mcEventDestroy(evs); mcEventDestroy(eve);
  std::printf("PROBE_END C500_MACA_CLAIMS\n");
  return 0;
}
