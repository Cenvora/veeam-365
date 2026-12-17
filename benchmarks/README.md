# Benchmarks: veeam-365 0.5.2 (pure Python) vs 1.0 (Rust core)

Both SDKs run against the same local mock VB365 server (`mock_vb365.py`) with the API version pinned to v8, so the numbers measure what the SDK itself costs: startup, memory, CPU and per-call overhead. A real VB365 server adds network and server time on top of both.

Each run is a fresh Python process. The workload logs in, then fetches one page of 200 backup jobs (`GET /v8/Jobs?limit=200`, about 188 KB of JSON; the call the Home Assistant integration polls through `job_get`) 200 times in sequence and 200 more times across 20 concurrent tasks.

Results (2026-12-17; Windows 11, AMD Ryzen 7 7800X3D, Python 3.13, `_core` release wheel):

Median of 7 fresh-process runs each; old dependency closure = 11 distributions.

| Metric | veeam-365 0.5.2 | veeam-365 1.0 (Rust core) | Change |
|---|---:|---:|---:|
| Install size, package + deps (MB) | 17.3 | 3.8 | 4.5x smaller |
| Installed files | 4,051 | 9 | 450.1x smaller |
| Import time (ms) | 205 | 5 | 39.2x faster |
| Process start to first result (ms) | 1650 | 232 | 7.1x faster |
| RSS after import (MB) | 33.2 | 27.5 | 1.2x smaller |
| RSS after first call (MB) | 67.5 | 30.2 | 2.2x smaller |
| RSS after 400 calls (MB) | 69.0 | 48.5 | 1.4x smaller |
| Peak memory (MB) | 73.0 | 67.4 | 1.1x smaller |
| Latency p50, 200 jobs (ms) | 4.66 | 2.59 | 1.8x faster |
| Latency p95 (ms) | 6.54 | 3.47 | 1.9x faster |
| Sequential calls/s | 198 | 371 | 1.9x faster |
| Concurrent calls/s (20 tasks) | 220 | 859 | 3.9x faster |
| CPU per call (ms) | 4.41 | 2.03 | 2.2x faster |

- *Install size* counts the old SDK's whole dependency closure (httpx, attrs, dateutil and others) against the new package's single native module.
- *Peak memory* is about the same for both SDKs. *RSS after 400 calls* is the better guide to what a long-running integration holds.
- The new SDK returns plain `dict`/`list` values; 0.5.2 builds attrs model objects, which accounts for much of its CPU per call.

## Re-running

```sh
uv venv old && uv pip install -p old veeam-365==0.5.2 psutil
uv venv new && uv pip install -p new veeam-365 psutil   # or a locally built wheel
python benchmarks/run.py old/Scripts/python.exe new/Scripts/python.exe "" \
    old/Lib/site-packages/veeam_365 new/Lib/site-packages/veeam_365 7
```
