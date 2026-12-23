#!/usr/bin/env python3
"""Read actual MetaX C500 device properties and version info with torch.

Read-only; prints one deterministic JSON line. Run inside a MACA container with
one visible GPU:

  CUDA_VISIBLE_DEVICES=0 MACA_VISIBLE_DEVICES=0 python3 - < probe_device_env.py

Device UUID and PCI identifiers are intentionally omitted from the output.
"""
import json
import sys

import torch

p = torch.cuda.get_device_properties(0)
keep = [
    "name", "gcnArchName", "major", "minor", "total_memory",
    "multi_processor_count", "warp_size",
    "max_threads_per_multi_processor", "max_threads_per_block",
    "shared_memory_per_multiprocessor", "shared_memory_per_block",
    "shared_memory_per_block_optin", "regs_per_multiprocessor",
    "L2_cache_size", "clock_rate", "memory_clock_rate", "memory_bus_width",
    "is_integrated", "is_multi_gpu_board",
]
props = {}
for k in keep:
    if hasattr(p, k):
        props[k] = getattr(p, k)

out = {
    "python": sys.version.split()[0],
    "torch": torch.__version__,
    "torch_version_cuda_compat": getattr(torch.version, "cuda", None),
    "torch_version_maca": getattr(torch.version, "maca", None),
    "device_count_visible": torch.cuda.device_count(),
    "current_device": torch.cuda.current_device(),
    "device_name": torch.cuda.get_device_name(0),
    "capability": list(torch.cuda.get_device_capability(0)),
    "device_properties": props,
    "all_property_names": sorted(a for a in dir(p) if not a.startswith("_")),
}
print("DEVICE_ENV " + json.dumps(out, ensure_ascii=False, sort_keys=True))
