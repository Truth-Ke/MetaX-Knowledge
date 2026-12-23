// Lightweight MACA Runtime API smoke (device query, memory, stream/event, launch, callback).
// Runs in a temporary directory in the container; no persistent files.
#include <mc_runtime.h>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <thread>
#include <vector>

static const int N = 1024;
static const int BLOCK = 256;

__global__ void add_kernel(const float *a, const float *b, float *c, int n) {
  int i = blockDim.x * blockIdx.x + threadIdx.x;
  if (i < n) c[i] = a[i] + b[i];
}

struct CallbackState {
  std::atomic<int> calls{0};
  std::atomic<int> done{0};
  int status{-1};
  int last_error{-1};
};

static void stream_cb(mcStream_t stream, mcError_t status, void *userData) {
  // Per header docs, callbacks must not call any MACA API.
  CallbackState *s = static_cast<CallbackState *>(userData);
  s->status = static_cast<int>(status);
  s->calls.fetch_add(1, std::memory_order_acq_rel);
  s->done.store(1, std::memory_order_release);
  (void)stream;
}

static void host_fn(void *userData) {
  CallbackState *s = static_cast<CallbackState *>(userData);
  s->calls.fetch_add(1, std::memory_order_acq_rel);
  s->done.store(1, std::memory_order_release);
}

static const char *ename(mcError_t e) { return mcGetErrorName(e); }
static const char *estr(mcError_t e) { return mcGetErrorString(e); }

int main() {
  int failures = 0;
  auto fail = [&](const char *what) { failures++; std::printf("SMOKE_FAIL %s\n", what); };

  // ---- 1. Device query / selection ----
  int dev_count = -1, cur = -1, dev0 = -1;
  mcError_t rc_count = mcGetDeviceCount(&dev_count);
  mcError_t rc_getdev = mcGetDevice(&cur);
  mcDeviceProp_t prop;
  std::memset(&prop, 0, sizeof(prop));
  mcError_t rc_prop = mcGetDeviceProperties(&prop, 0);
  int compute_mode = -1, mp_count = -1;
  mcError_t rc_cm = mcDeviceGetAttribute(&compute_mode, mcDeviceAttributeComputeMode, 0);
  mcError_t rc_mp = mcDeviceGetAttribute(&mp_count, mcDeviceAttributeMultiProcessorCount, 0);
  mcError_t rc_setdev = mcSetDevice(0);
  mcError_t rc_getdev2 = mcGetDevice(&dev0);
  if (rc_count != mcSuccess || rc_getdev != mcSuccess || rc_prop != mcSuccess ||
      rc_cm != mcSuccess || rc_mp != mcSuccess || rc_setdev != mcSuccess ||
      rc_getdev2 != mcSuccess)
    fail("device_query");
  std::printf(
      "RUNTIME_ENV {\"device_count\":%d,\"current_device_before\":%d,\"current_device_after\":%d,"
      "\"name\":\"%s\",\"major\":%d,\"minor\":%d,\"multi_processor_count\":%d,"
      "\"attr_multi_processor_count\":%d,\"warp_size\":%d,\"wave_size\":%d,"
      "\"max_threads_per_block\":%d,\"max_threads_per_multi_processor\":%d,"
      "\"shared_mem_per_block\":%zu,\"shared_mem_per_multiprocessor\":%zu,"
      "\"shared_mem_per_block_optin\":%zu,\"regs_per_multiprocessor\":%d,"
      "\"l2_cache_size\":%d,\"total_global_mem\":%zu,"
      "\"compute_mode_attr\":%d,\"rc_count\":%d,\"rc_prop\":%d,\"rc_set_device\":%d}\n",
      dev_count, cur, dev0, prop.name, prop.major, prop.minor,
      prop.multiProcessorCount, mp_count, prop.warpSize, prop.waveSize,
      prop.maxThreadsPerBlock, prop.maxThreadsPerMultiProcessor,
      prop.sharedMemPerBlock, prop.sharedMemPerMultiprocessor,
      prop.sharedMemPerBlockOptin, prop.regsPerMultiprocessor,
      prop.l2CacheSize, prop.totalGlobalMem, compute_mode, (int)rc_count,
      (int)rc_prop, (int)rc_setdev);

  // ---- 2. Error state semantics (invalid device id; no device state changed) ----
  mcError_t bad_set = mcSetDevice(-1);
  mcError_t peek1 = mcPeekAtLastError();
  mcError_t peek2 = mcPeekAtLastError();
  mcError_t last1 = mcGetLastError();
  mcError_t last2 = mcGetLastError();
  std::printf(
      "RUNTIME_ERR {\"bad_set_device_rc\":%d,\"bad_set_device_name\":\"%s\","
      "\"bad_set_device_str\":\"%s\",\"peek1\":%d,\"peek2\":%d,"
      "\"get_last_error1\":%d,\"get_last_error2\":%d,\"peek1_name\":\"%s\","
      "\"get_last_error1_name\":\"%s\"}\n",
      (int)bad_set, ename(bad_set), estr(bad_set), (int)peek1, (int)peek2,
      (int)last1, (int)last2, ename(peek1), ename(last1));

  // ---- 3. Memory: mcMalloc/mcFree, pinned host, sync/async copy, memset ----
  size_t bytes = (size_t)N * sizeof(float);
  std::vector<float> hA(N), hB(N), hC(N, -1.0f), hD(N, -1.0f);
  for (int i = 0; i < N; i++) {
    hA[i] = (float)(i % 8);
    hB[i] = (float)((i % 5) * 2);
  }
  void *h_pinned = nullptr;
  mcError_t rc_ph = mcMallocHost(&h_pinned, bytes);
  float *dA = nullptr, *dB = nullptr, *dC = nullptr, *dD = nullptr;
  mcError_t rc_ma = mcMalloc((void **)&dA, bytes);
  mcError_t rc_mb = mcMalloc((void **)&dB, bytes);
  mcError_t rc_mc = mcMalloc((void **)&dC, bytes);
  mcError_t rc_md = mcMalloc((void **)&dD, bytes);
  mcError_t rc_ca = mcMemcpy(dA, hA.data(), bytes, mcMemcpyHostToDevice);
  mcError_t rc_cb = mcMemcpy(dB, hB.data(), bytes, mcMemcpyHostToDevice);
  if (rc_ph != mcSuccess || rc_ma != mcSuccess || rc_mb != mcSuccess ||
      rc_mc != mcSuccess || rc_md != mcSuccess || rc_ca != mcSuccess ||
      rc_cb != mcSuccess)
    fail("memory_alloc_copy");
  std::printf(
      "RUNTIME_MEM {\"mcMallocHost_rc\":%d,\"pinned_ptr_nonnull\":%s,"
      "\"mcMalloc_A_B_C_D_rc\":[%d,%d,%d,%d],\"mcMemcpy_H2D_rc\":[%d,%d],"
      "\"bytes\":%zu}\n",
      (int)rc_ph, h_pinned ? "true" : "false", (int)rc_ma, (int)rc_mb,
      (int)rc_mc, (int)rc_md, (int)rc_ca, (int)rc_cb, bytes);

  // ---- 4. Streams and events: fork/join + memset async + launch ----
  mcStream_t s1 = nullptr, s2 = nullptr;
  mcError_t rc_s1 = mcStreamCreate(&s1);
  mcError_t rc_s2 = mcStreamCreateWithFlags(&s2, mcStreamNonBlocking);
  mcEvent_t evFork = nullptr, evDone = nullptr, evStart = nullptr, evStop = nullptr, evUnrec = nullptr;
  mcError_t rc_e1 = mcEventCreate(&evFork);
  mcError_t rc_e2 = mcEventCreate(&evDone);
  mcError_t rc_e3 = mcEventCreate(&evStart);
  mcError_t rc_e4 = mcEventCreate(&evStop);
  mcError_t rc_e5 = mcEventCreate(&evUnrec);
  if (rc_s1 != mcSuccess || rc_s2 != mcSuccess || rc_e1 != mcSuccess ||
      rc_e2 != mcSuccess || rc_e3 != mcSuccess || rc_e4 != mcSuccess ||
      rc_e5 != mcSuccess)
    fail("stream_event_create");

  // mcMemsetAsync with byte value on s1, sync, verify.
  mcError_t rc_mset = mcMemsetAsync(dC, 0x5A, bytes, s1);
  mcError_t rc_sync_mset = mcStreamSynchronize(s1);
  mcError_t rc_c2h = mcMemcpy(hC.data(), dC, bytes, mcMemcpyDeviceToHost);
  int memset_bad = 0;
  for (size_t i = 0; i < bytes; i++) {
    if (reinterpret_cast<unsigned char *>(hC.data())[i] != 0x5A) memset_bad++;
  }
  if (rc_mset != mcSuccess || rc_sync_mset != mcSuccess || rc_c2h != mcSuccess || memset_bad)
    fail("memset_async");

  // Cross-stream fork/join: s1 copies A/B, s2 waits evFork then launches kernel,
  // s1 waits evDone then copies C back.
  int grid = (N + BLOCK - 1) / BLOCK;
  mcError_t rc_wa = mcMemcpyAsync(dA, hA.data(), bytes, mcMemcpyHostToDevice, s1);
  mcError_t rc_wb = mcMemcpyAsync(dB, hB.data(), bytes, mcMemcpyHostToDevice, s1);
  mcError_t rc_fork = mcEventRecord(evFork, s1);
  mcError_t rc_wait1 = mcStreamWaitEvent(s2, evFork, 0);
  mcError_t rc_start = mcEventRecord(evStart, s2);
  add_kernel<<<grid, BLOCK, 0, s2>>>(dA, dB, dC, N);
  mcError_t rc_launcherr = mcGetLastError();
  mcError_t rc_stop = mcEventRecord(evStop, s2);
  mcError_t rc_done = mcEventRecord(evDone, s2);
  mcError_t rc_wait2 = mcStreamWaitEvent(s1, evDone, 0);
  mcError_t rc_c2h2 = mcMemcpyAsync(hC.data(), dC, bytes, mcMemcpyDeviceToHost, s1);
  mcError_t query_s1_before = mcStreamQuery(s1);
  mcError_t query_ev_before = mcEventQuery(evDone);
  mcError_t sync_s1 = mcStreamSynchronize(s1);
  mcError_t sync_s2 = mcStreamSynchronize(s2);
  mcError_t query_s1_after = mcStreamQuery(s1);
  mcError_t query_ev_after = mcEventQuery(evDone);
  mcError_t query_ev_unrec = mcEventQuery(evUnrec);
  float elapsed_ms = -1.0f;
  mcError_t rc_elapsed = mcEventElapsedTime(&elapsed_ms, evStart, evStop);
  int add_bad = 0;
  for (int i = 0; i < N; i++) {
    if (std::fabs(hC[i] - (hA[i] + hB[i])) > 1e-6f) add_bad++;
  }
  if (rc_wa != mcSuccess || rc_wb != mcSuccess || rc_fork != mcSuccess ||
      rc_wait1 != mcSuccess || rc_start != mcSuccess || rc_launcherr != mcSuccess ||
      rc_stop != mcSuccess || rc_done != mcSuccess || rc_wait2 != mcSuccess ||
      rc_c2h2 != mcSuccess || sync_s1 != mcSuccess || sync_s2 != mcSuccess ||
      add_bad)
    fail("stream_event_kernel");
  std::printf(
      "RUNTIME_STREAM_EVENT {\"memset_async_rc\":%d,\"memset_sync_rc\":%d,"
      "\"memset_bad_bytes\":%d,\"stream_create_rc\":[%d,%d],\"event_create_rc\":[%d,%d,%d,%d,%d],"
      "\"memcpy_async_rc\":[%d,%d],\"event_record_fork_rc\":%d,\"stream_wait_event_rc\":[%d,%d],"
      "\"event_record_start_stop_done_rc\":[%d,%d,%d],\"stream_launch_getLastError_rc\":%d,"
      "\"memcpy_async_c2h_rc\":%d,\"stream_query_before_sync\":%d,\"stream_query_before_name\":\"%s\","
      "\"event_query_done_before_sync\":%d,\"event_query_done_before_name\":\"%s\","
      "\"stream_sync_rc\":[%d,%d],\"stream_query_after_sync\":%d,"
      "\"event_query_done_after_sync\":%d,\"event_query_unrecorded\":%d,"
      "\"event_query_unrecorded_name\":\"%s\",\"elapsed_ms\":%.6f,\"elapsed_rc\":%d,"
      "\"add_mismatch\":%d,\"stream_launch_getLastError_name\":\"%s\"}\n",
      (int)rc_mset, (int)rc_sync_mset, memset_bad, (int)rc_s1, (int)rc_s2,
      (int)rc_e1, (int)rc_e2, (int)rc_e3, (int)rc_e4, (int)rc_e5,
      (int)rc_wa, (int)rc_wb, (int)rc_fork, (int)rc_wait1, (int)rc_wait2,
      (int)rc_start, (int)rc_stop, (int)rc_done, (int)rc_launcherr,
      (int)rc_c2h2, (int)query_s1_before, ename(query_s1_before),
      (int)query_ev_before, ename(query_ev_before), (int)sync_s1, (int)sync_s2,
      (int)query_s1_after, (int)query_ev_after, (int)query_ev_unrec,
      ename(query_ev_unrec), elapsed_ms, (int)rc_elapsed, add_bad,
      ename(rc_launcherr));

  // ---- 5. mcLaunchKernel (function address + args array) and mcFuncGetAttributes ----
  mcError_t rc_zero = mcMemset(dD, 0, bytes);
  int n_arg = N;
  void *args[] = {(void *)&dA, (void *)&dB, (void *)&dD, (void *)&n_arg};
  mcError_t rc_lk = mcLaunchKernel((const void *)add_kernel, dim3(grid), dim3(BLOCK),
                                   args, 0, s1);
  mcError_t rc_lk_err = mcGetLastError();
  mcError_t rc_lk_sync = mcStreamSynchronize(s1);
  mcError_t rc_lk_c2h = mcMemcpy(hD.data(), dD, bytes, mcMemcpyDeviceToHost);
  mcError_t rc_devsync = mcDeviceSynchronize();
  int lk_bad = 0;
  for (int i = 0; i < N; i++) {
    if (std::fabs(hD[i] - (hA[i] + hB[i])) > 1e-6f) lk_bad++;
  }
  struct mcFuncAttributes fattr;
  std::memset(&fattr, 0, sizeof(fattr));
  mcError_t rc_fattr = mcFuncGetAttributes(&fattr, (const void *)add_kernel);
  if (rc_zero != mcSuccess || rc_lk != mcSuccess || rc_lk_err != mcSuccess ||
      rc_lk_sync != mcSuccess || rc_lk_c2h != mcSuccess || rc_devsync != mcSuccess ||
      lk_bad)
    fail("launch_kernel");
  std::printf(
      "RUNTIME_LAUNCH {\"memset_rc\":%d,\"mcLaunchKernel_rc\":%d,"
      "\"mcLaunchKernel_getLastError_rc\":%d,\"stream_sync_rc\":%d,"
      "\"memcpy_c2h_rc\":%d,\"mcDeviceSynchronize_rc\":%d,\"mismatch\":%d,"
      "\"mcFuncGetAttributes_rc\":%d,\"attr_numRegs\":%d,\"attr_maxThreadsPerBlock\":%d,"
      "\"attr_sharedSizeBytes\":%zu,\"attr_constSizeBytes\":%zu,"
      "\"attr_localSizeBytes\":%zu,\"attr_maxDynamicSharedSizeBytes\":%d,"
      "\"attr_binaryVersion\":%d,\"attr_ptxVersion\":%d}\n",
      (int)rc_zero, (int)rc_lk, (int)rc_lk_err, (int)rc_lk_sync,
      (int)rc_lk_c2h, (int)rc_devsync, lk_bad, (int)rc_fattr, fattr.numRegs,
      fattr.maxThreadsPerBlock, fattr.sharedSizeBytes, fattr.constSizeBytes,
      fattr.localSizeBytes, fattr.maxDynamicSharedSizeBytes,
      fattr.binaryVersion, fattr.ptxVersion);

  // ---- 6. Stream callback and host function (success path only; no error injection) ----
  CallbackState cb_state, hf_state;
  mcError_t rc_cb_add = mcStreamAddCallback(s1, stream_cb, &cb_state, 0);
  mcError_t rc_cb_sync = mcStreamSynchronize(s1);
  int cb_immediate = cb_state.done.load(std::memory_order_acquire);
  auto t0 = std::chrono::steady_clock::now();
  while (!cb_state.done.load(std::memory_order_acquire) &&
         std::chrono::steady_clock::now() - t0 < std::chrono::seconds(2)) {
    std::this_thread::yield();
  }
  auto cb_wait_ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                        std::chrono::steady_clock::now() - t0).count();

  mcError_t rc_hf_add = mcLaunchHostFunc(s1, host_fn, &hf_state);
  mcError_t rc_hf_sync = mcStreamSynchronize(s1);
  int hf_immediate = hf_state.done.load(std::memory_order_acquire);
  auto t1 = std::chrono::steady_clock::now();
  while (!hf_state.done.load(std::memory_order_acquire) &&
         std::chrono::steady_clock::now() - t1 < std::chrono::seconds(2)) {
    std::this_thread::yield();
  }
  auto hf_wait_ms = std::chrono::duration_cast<std::chrono::milliseconds>(
                        std::chrono::steady_clock::now() - t1).count();
  if (rc_cb_add != mcSuccess || rc_hf_add != mcSuccess || !cb_state.done.load() ||
      !hf_state.done.load() || cb_state.calls.load() != 1 || hf_state.calls.load() != 1 ||
      cb_state.status != (int)mcSuccess)
    fail("callback_hostfunc");
  std::printf(
      "RUNTIME_CALLBACK {\"streamAddCallback_rc\":%d,\"callback_sync_rc\":%d,"
      "\"callback_done_at_sync_return\":%s,\"callback_wait_ms\":%lld,"
      "\"callback_calls\":%d,\"callback_status\":%d,\"callback_status_name\":\"%s\","
      "\"launchHostFunc_rc\":%d,\"hostfunc_sync_rc\":%d,"
      "\"hostfunc_done_at_sync_return\":%s,\"hostfunc_wait_ms\":%lld,\"hostfunc_calls\":%d}\n",
      (int)rc_cb_add, (int)rc_cb_sync, cb_immediate ? "true" : "false",
      (long long)cb_wait_ms, cb_state.calls.load(), cb_state.status,
      ename((mcError_t)cb_state.status), (int)rc_hf_add, (int)rc_hf_sync,
      hf_immediate ? "true" : "false", (long long)hf_wait_ms,
      hf_state.calls.load());

  // ---- 7. Teardown ----
  mcError_t rc_destroy_events[5] = {mcEventDestroy(evFork), mcEventDestroy(evDone),
                                    mcEventDestroy(evStart), mcEventDestroy(evStop),
                                    mcEventDestroy(evUnrec)};
  mcError_t rc_destroy_streams[2] = {mcStreamDestroy(s1), mcStreamDestroy(s2)};
  mcError_t rc_free[4] = {mcFree(dA), mcFree(dB), mcFree(dC), mcFree(dD)};
  mcError_t rc_freehost = mcFreeHost(h_pinned);
  int destroy_bad = 0;
  for (int i = 0; i < 5; i++)
    if (rc_destroy_events[i] != mcSuccess) destroy_bad++;
  for (int i = 0; i < 2; i++)
    if (rc_destroy_streams[i] != mcSuccess) destroy_bad++;
  for (int i = 0; i < 4; i++)
    if (rc_free[i] != mcSuccess) destroy_bad++;
  if (rc_freehost != mcSuccess) destroy_bad++;
  if (destroy_bad) fail("teardown");
  std::printf(
      "RUNTIME_TEARDOWN {\"destroy_bad\":%d,\"event_destroy_rc\":[%d,%d,%d,%d,%d],"
      "\"stream_destroy_rc\":[%d,%d],\"mcFree_rc\":[%d,%d,%d,%d],\"mcFreeHost_rc\":%d}\n",
      destroy_bad, (int)rc_destroy_events[0], (int)rc_destroy_events[1],
      (int)rc_destroy_events[2], (int)rc_destroy_events[3],
      (int)rc_destroy_events[4], (int)rc_destroy_streams[0],
      (int)rc_destroy_streams[1], (int)rc_free[0], (int)rc_free[1],
      (int)rc_free[2], (int)rc_free[3], (int)rc_freehost);

  std::printf("RUNTIME_SMOKE_EXIT {\"failed_checks\":%d,\"passed\":%s}\n",
              failures, failures == 0 ? "true" : "false");
  return failures == 0 ? 0 : 1;
}
