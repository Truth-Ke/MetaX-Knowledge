// Minimal mcTlass dense GEMM probe for installed MACA SDK mcTlass headers.
// One dense problem through device::MacaGemmGrouped (problem_count=1).
// BF16 inputs/output, FP32 accumulate, A row-major (M,K), B stored (N,K)
// row-major (logical (K,N) column-major), C/D row-major (M,N), alpha=1, beta=0.
#include <mc_runtime.h>
#include <mctlass/mctlass.h>
#include <mctlass/version.h>
#include <mctlass/gemm/device/maca_gemm_grouped.h>
#include <mctlass/gemm/threadblock/threadblock_swizzle.h>
#include <mctlass/epilogue/thread/linear_combination.h>
#include <mctlass/layout/matrix.h>
#include <mctlass/bfloat16.h>

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

template <typename Element>
using DenseGemm = mctlass::gemm::device::MacaGemmGrouped<
    Element, mctlass::layout::RowMajor,
    Element, mctlass::layout::ColumnMajor,
    Element, mctlass::layout::RowMajor,
    float,
    mctlass::arch::OpClassTensorOp,
    mctlass::arch::Sm80,
    mctlass::gemm::GemmShape<128, 128, 128>,
    mctlass::gemm::GemmShape<64, 64, 128>,
    mctlass::gemm::GemmShape<16, 16, 16>,
    mctlass::epilogue::thread::LinearCombination<Element, 4, float, float>,
    mctlass::gemm::threadblock::GemmBatchedIdentityThreadblockSwizzle,
    2, 4, 4>;

#define MC_CHECK(expr) do { \
  mcError_t e__ = (expr); \
  if ((int)e__ != 0) { \
    std::fprintf(stderr, "MACA_ERROR rc=%d expr=%s line=%d\n", (int)e__, #expr, __LINE__); \
    std::exit(1); \
  } \
} while (0)

int main() {
  using Element = mctlass::bfloat16_t;
  using Gemm = DenseGemm<Element>;
  static_assert(Gemm::GemmKernel::Mma::MacaSpecialTag,
                "selected MacaMmaMultistage is not the specialized template");

  const int M = 128, N = 128, K = 128;
  const char* dtype = "bf16";
  std::printf("MCTLASS_INFO version=%s git_revision=%s major=%u minor=%u patch=%u\n",
              mctlass::getVersionString().c_str(), mctlass::getGitRevision().c_str(),
              mctlass::getVersionMajor(), mctlass::getVersionMinor(), mctlass::getVersionPatch());

  std::vector<Element> hA((size_t)M * K), hB((size_t)N * K), hC((size_t)M * N);
  // Deterministic values rounded to BF16; the CPU reference uses the stored BF16 values.
  for (int i = 0; i < M; ++i)
    for (int k = 0; k < K; ++k)
      hA[(size_t)i * K + k] = Element(float(((i * 3 + k * 5) % 13) - 6) * 0.1f);
  for (int j = 0; j < N; ++j)
    for (int k = 0; k < K; ++k)
      hB[(size_t)j * K + k] = Element(float(((j * 7 + k * 11) % 17) - 8) * 0.1f);
  // BF16 quiet-NaN bit pattern as sentinel for "output never written".
  const uint16_t kSentinel = 0x7FC0;
  std::vector<uint16_t> hCSentinel((size_t)M * N, kSentinel);

  Element *dA = nullptr, *dB = nullptr, *dC = nullptr;
  MC_CHECK(mcMalloc((void**)&dA, hA.size() * sizeof(Element)));
  MC_CHECK(mcMalloc((void**)&dB, hB.size() * sizeof(Element)));
  MC_CHECK(mcMalloc((void**)&dC, hC.size() * sizeof(Element)));
  MC_CHECK(mcMemcpy(dA, hA.data(), hA.size() * sizeof(Element), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dB, hB.data(), hB.size() * sizeof(Element), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dC, hCSentinel.data(), hCSentinel.size() * sizeof(uint16_t), mcMemcpyHostToDevice));

  mctlass::gemm::GemmCoord hProblem(M, N, K);
  mctlass::gemm::GemmCoord* dProblem = nullptr;
  MC_CHECK(mcMalloc((void**)&dProblem, sizeof(hProblem)));
  MC_CHECK(mcMemcpy(dProblem, &hProblem, sizeof(hProblem), mcMemcpyHostToDevice));
  Element **dAptr = nullptr, **dBptr = nullptr, **dCptr = nullptr;
  MC_CHECK(mcMalloc((void**)&dAptr, sizeof(Element*)));
  MC_CHECK(mcMalloc((void**)&dBptr, sizeof(Element*)));
  MC_CHECK(mcMalloc((void**)&dCptr, sizeof(Element*)));
  MC_CHECK(mcMemcpy(dAptr, &dA, sizeof(Element*), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dBptr, &dB, sizeof(Element*), mcMemcpyHostToDevice));
  MC_CHECK(mcMemcpy(dCptr, &dC, sizeof(Element*), mcMemcpyHostToDevice));
  using LongIndex = typename mctlass::layout::RowMajor::Stride::LongIndex;
  LongIndex* dLd = nullptr;
  MC_CHECK(mcMalloc((void**)&dLd, 4 * sizeof(LongIndex)));
  LongIndex ld[4] = {(LongIndex)K, (LongIndex)K, (LongIndex)N, (LongIndex)N};
  MC_CHECK(mcMemcpy(dLd, ld, sizeof(ld), mcMemcpyHostToDevice));

  typename Gemm::EpilogueOutputOp::Params epilogue(1.0f, 0.0f);
  typename Gemm::Arguments args(dProblem, 1, 1, epilogue, dAptr, dBptr, dCptr, dCptr,
                                dLd, dLd + 1, dLd + 2, dLd + 3, &hProblem);
  size_t workspace_bytes = Gemm::get_workspace_size(args);
  void* workspace = nullptr;
  if (workspace_bytes != 0) MC_CHECK(mcMalloc(&workspace, workspace_bytes));
  int can_implement = (int)Gemm::can_implement(args);

  Gemm gemm_op;
  mctlass::Status init_status = gemm_op.initialize(args, workspace, nullptr);
  mctlass::Status run_status = mctlass::Status::kInvalid;
  if (init_status == mctlass::Status::kSuccess) run_status = gemm_op.run(nullptr);
  mcError_t sync_rc = mcDeviceSynchronize();
  MC_CHECK(mcMemcpy(hC.data(), dC, hC.size() * sizeof(Element), mcMemcpyDeviceToHost));

  int sentinel_remaining = 0, nan_count = 0;
  const uint16_t* raw = reinterpret_cast<const uint16_t*>(hC.data());
  for (size_t i = 0; i < hC.size(); ++i) {
    if (raw[i] == kSentinel) ++sentinel_remaining;
    float v = static_cast<float>(hC[i]);
    if (!std::isfinite(v)) ++nan_count;
  }
  // Independent CPU reference: exact BF16 input values converted to double, double accumulate.
  double max_abs = 0.0, sum_sq = 0.0;
  int mismatch = 0;
  const double atol = 0.01, rtol = 0.01;
  for (int i = 0; i < M; ++i) {
    for (int j = 0; j < N; ++j) {
      double ref = 0.0;
      for (int k = 0; k < K; ++k)
        ref += static_cast<double>(static_cast<float>(hA[(size_t)i * K + k])) *
               static_cast<double>(static_cast<float>(hB[(size_t)j * K + k]));
      double got = static_cast<double>(static_cast<float>(hC[(size_t)i * N + j]));
      double diff = std::fabs(got - ref);
      max_abs = std::fmax(max_abs, diff);
      sum_sq += diff * diff;
      if (!(diff <= atol + rtol * std::fabs(ref))) ++mismatch;
    }
  }
  double rmse = std::sqrt(sum_sq / (double)((size_t)M * N));
  bool pass = (init_status == mctlass::Status::kSuccess &&
               run_status == mctlass::Status::kSuccess && (int)sync_rc == 0 &&
               sentinel_remaining == 0 && nan_count == 0 && mismatch == 0);
  std::printf("MCTLASS_GEMM {\"dtype\":\"%s\",\"M\":%d,\"N\":%d,\"K\":%d,"
              "\"threadblock\":\"%dx%dx%d\",\"warp\":\"%dx%dx%d\",\"instr\":\"%dx%dx%d\","
              "\"stages\":%d,\"alignA\":%d,\"alignB\":%d,\"threads\":%d,"
              "\"workspace\":%zu,\"can_implement\":%d,\"init_status\":%d,\"run_status\":%d,"
              "\"sync_rc\":%d,\"sync_name\":\"%s\",\"sentinel_bit_pattern\":\"0x7FC0\",\"sentinel_remaining\":%d,\"nan_count\":%d,\"mismatch\":%d,"
              "\"max_abs\":%.9g,\"rmse\":%.9g,\"atol\":%.3g,\"rtol\":%.3g,"
              "\"c0\":%.9g,\"c11\":%.9g,\"c_last\":%.9g,\"passed\":%s}\n",
              dtype, M, N, K,
              (int)Gemm::ThreadblockShape::kM, (int)Gemm::ThreadblockShape::kN, (int)Gemm::ThreadblockShape::kK,
              (int)Gemm::WarpShape::kM, (int)Gemm::WarpShape::kN, (int)Gemm::WarpShape::kK,
              (int)Gemm::InstructionShape::kM, (int)Gemm::InstructionShape::kN, (int)Gemm::InstructionShape::kK,
              (int)Gemm::kStages, (int)Gemm::kAlignmentA, (int)Gemm::kAlignmentB,
              (int)Gemm::GemmKernel::kThreadCount, workspace_bytes, can_implement,
              (int)init_status, (int)run_status, (int)sync_rc, mcGetErrorString(sync_rc), sentinel_remaining, nan_count,
              mismatch, max_abs, rmse, atol, rtol,
              (double)static_cast<float>(hC[0]), (double)static_cast<float>(hC[(size_t)N + 1]),
              (double)static_cast<float>(hC[(size_t)M * N - 1]), pass ? "true" : "false");
  mcFree(dA); mcFree(dB); mcFree(dC); mcFree(dProblem);
  mcFree(dAptr); mcFree(dBptr); mcFree(dCptr); mcFree(dLd);
  if (workspace) mcFree(workspace);
  return pass ? 0 : 4;
}
