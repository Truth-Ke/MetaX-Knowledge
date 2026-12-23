#!/usr/bin/env bash
# Read-only extraction of installed MACA SDK 3.10.1.11 runtime header metadata:
# version, header SHA256/line counts, cited declarations (line-numbered), and
# minimal verbatim doc excerpts supporting specific claims.
set -euo pipefail
INC=/opt/maca/include/mcr
H=$INC/mc_runtime_api.h
T=$INC/mc_runtime_types.h
D=$INC/mc_runtime_api_deprecated.h
echo "SDK_VERSION_FILE /opt/maca-3.10.1/Version.txt line1: $(head -1 /opt/maca-3.10.1/Version.txt)"
echo "MXCC_VERSION $(/opt/maca/mxgpu_llvm/bin/mxcc --version | head -1)"
echo ""
echo "## HEADER_HASHES sha256  bytes  lines  path"
for f in "$INC/mc_runtime.h" "$H" "$T" "$INC/maca.h" "$INC/mc_common.h" "$INC/mc_typedef.h" "$D"; do
  printf "%s  %s  %s  %s\n" "$(sha256sum "$f" | awk '{print $1}')" "$(stat -c %s "$f")" "$(wc -l < "$f" | tr -d ' ')" "$f"
done
printf "%s  %s  %s  %s\n" "$(sha256sum /opt/maca/lib/libmcruntime.so | awk '{print $1}')" "$(stat -c %s /opt/maca/lib/libmcruntime.so)" "-" "/opt/maca/lib/libmcruntime.so"
echo ""
echo "## API_SIGNATURES mc_runtime_api.h (declaration line ranges)"
for pair in "mcDeviceSynchronize 570 570" "mcGetDevice 585 585" "mcGetDeviceCount 596 596" "mcGetDeviceProperties 618 618" "mcDeviceGetAttribute 337 337" "mcSetDevice 651 651" "mcMalloc 2579 2579" "mcFree 2594 2594" "mcMallocHost 2628 2628" "mcFreeHost 2643 2643" "mcMemcpy 2859 2859" "mcMemcpyAsync 2891 2892" "mcMemset 3494 3494" "mcMemsetAsync 3513 3513" "mcStreamCreate 933 933" "mcStreamCreateWithFlags 952 952" "mcStreamDestroy 996 996" "mcStreamQuery 1101 1101" "mcStreamSynchronize 1116 1116" "mcStreamWaitEvent 1138 1138" "mcStreamAddCallback 1180 1181" "mcStreamBeginCapture 1270 1270" "mcStreamEndCapture 1291 1291" "mcLaunchKernel 1468 1469" "mcModuleLaunchKernel 1543 1547" "mcLaunchHostFunc 1736 1736" "mcFuncGetAttributes 1757 1757" "mcEventCreate 1876 1876" "mcEventCreateWithFlags 1899 1899" "mcEventCreate-cpp-overload 8050 8053" "mcEventRecord 1928 1928" "mcEventSynchronize 1981 1981" "mcEventElapsedTime 2013 2013" "mcEventQuery 2066 2066" "mcEventDestroy 2084 2084" "mcGetLastError 2296 2296" "mcPeekAtLastError 2308 2308" "mcGetErrorName 2322 2322" "mcGetErrorString 2336 2336" "mcModuleLoad 4548 4548" "mcModuleUnload 4561 4561" "mcModuleGetFunction 4575 4575" "mcGetFuncBySymbol 4588 4588" "mcMallocAsync 5683 5683" "mcFreeAsync 5649 5649" "mcMallocFromPoolAsync 5712 5712" "mcMemPoolCreate 5811 5811" "mcMemPoolDestroy 5833 5833" "mcMallocManaged 3993 3994"; do
  set -- $pair
  name=$1; a=$2; b=$3
  echo "--- $name mc_runtime_api.h#L$a-L$b"
  awk -v a="$a" -v b="$b" 'NR>=a && NR<=b {printf "%5d %s\n", NR, $0}' "$H"
done
echo ""
echo "## DOC_EXCERPTS mc_runtime_api.h (minimal verbatim lines)"
for pair in "device-sync 564 566" "getdevice-tls 579 581" "getdevicecount 594 594" "getdeviceproperties 615 616" "device-getattribute 147 148" "setdevice-valid-range-and-default 620 637" "malloc-free 2571 2592" "mallochost 2605 2614" "memcpy 2850 2856" "memcpyasync 2879 2889" "memsetasync 3506 3511" "streamcreate 923 926" "streamcreateflags 944 947" "streamdestroy 989 991" "streamquery 1094 1096" "streamsync 1109 1111" "streamwaitevent 1126 1133" "streamaddcallback 1140 1158" "streamcapture 1251 1260" "launchkernel 1456 1463" "modulelaunchkernel-params 1523 1536" "modulelaunchkernel-warning 1538 1541" "launchhostfunc 1704 1716" "launchhostfunc-contrast 1733 1734" "funcgetattributes 1746 1755" "eventcreateflags 1885 1892" "eventrecord 1909 1922" "eventsync 1968 1971" "eventelapsed 1992 2006" "eventquery 2057 2060" "eventdestroy 2074 2076" "getlasterror 2291 2292" "peekatlasterror 2303 2304" "geterrorname 2317 2318" "geterrorstring 2331 2332" "moduleload 4542 4546" "modulegetfunction 4572 4573" "mallocasync 5652 5668" "freeasync 5628 5641" "mallocus-pool-async 5694 5700" "mempool-create 5800 5806" "mallocused 3912 3920"; do
  set -- $pair
  name=$1; a=$2; b=$3
  echo "--- $name mc_runtime_api.h#L$a-L$b"
  awk -v a="$a" -v b="$b" 'NR>=a && NR<=b {printf "%5d %s\n", NR, $0}' "$H"
done
echo ""
echo "## TYPES_AND_FLAGS mc_runtime_types.h"
for pair in "mcError_t 178 185" "mcError_t-values 256 280" "event_flags 26 32" "event_wait_flags 54 56" "mcMallocHost-flags 98 114" "memattach-flags 142 152" "stream_flags 155 158" "launch_param_macros 119 121" "mcMemcpyKind 951 958" "mcDeviceProp_t-head 1083 1116" "mcDeviceProp_t-selected 1150 1159" "mcDeviceProp_t-optin 1178 1179" "mcDeviceProp_t-mc 1188 1195" "mcDeviceProp_t-end 1215 1215" "mcComputeMode 1400 1405" "mcDeviceAttribute-subset 688 692" "mcDeviceAttribute-wave 844 844" "mcStreamCallback_t 1590 1590" "mcHostFn_t 2103 2107" "mcEvent_t_mcDevice_t 1843 1845" "mcFuncAttributes 1625 1650" "mcStreamPerThread 1597 1600" "mcStreamCaptureMode 2720 2725"; do
  set -- $pair
  name=$1; a=$2; b=$3
  echo "--- $name mc_runtime_types.h#L$a-L$b"
  awk -v a="$a" -v b="$b" 'NR>=a && NR<=b {printf "%5d %s\n", NR, $0}' "$T"
done
echo ""
echo "## EXPORTED_SYMBOLS libmcruntime.so (nm -D selected)"
nm -D /opt/maca/lib/libmcruntime.so 2>/dev/null | grep -E " (mcStreamAddCallback|mcStreamAddCallback_spt|mcLaunchHostFunc|mcGetLaunchKernelError|mcResetLaunchKernelError)$" || true
echo ""
echo "## GLOBAL_EXCEPTION_SEARCH mcr headers"
grep -rniE "GlobalException|global[_ ]exception|mcSetGlobal|mcRegisterGlobal|mcGlobal" /opt/maca/include/mcr/ || echo "(no matches for GlobalException/mcSetGlobal/mcRegisterGlobal in /opt/maca/include/mcr/)"
echo ""
echo "## DEPRECATED_HEADER mc_runtime_api_deprecated.h#L74-L76"
awk 'NR>=74 && NR<=76 {printf "%5d %s\n", NR, $0}' "$D"
