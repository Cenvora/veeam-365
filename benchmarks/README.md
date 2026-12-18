# Benchmarks: veeam-365 0.5.2 (pure Python) vs 1.1 (Rust core)

Both SDKs run against the same local mock VB365 server (`mock_vb365.py`) with the API version pinned to v8, so the numbers measure what the SDK itself costs: startup, memory, CPU and per-call overhead. A real VB365 server adds network and server time on top of both.

Each run is a fresh Python process. The workload logs in, then fetches one page of 200 backup jobs (`GET /v8/Jobs?limit=200`, about 188 KB of JSON; the call the Home Assistant integration polls through `job_get`) 200 times in sequence and 200 more times across 20 concurrent tasks.

Results (2026-12-18; WSL2 Ubuntu on Windows 11, AMD Ryzen 7 7800X3D, Python 3.13, release wheel):

Median of 7 fresh-process runs each.

| Metric | veeam-365 0.5.2 | veeam-365 1.1 (Rust core) | Change |
|---|---:|---:|---:|
| Install size, package + deps (MB) | 17.2 | 11.7 | 1.5x smaller |
| Installed files | 4,051 | 188 | 21.5x fewer |
| Distributions | 11 | 6 | |
| Import time (ms) | 50 | 78 | 1.6x slower |
| Process start to first result (ms) | 579 | 161 | 3.6x faster |
| RSS after import (MB) | 27.9 | 33.9 | 1.2x larger |
| RSS after first call (MB) | 57.0 | 39.9 | 1.4x smaller |
| RSS after 400 calls (MB) | 58.1 | 52.0 | 1.1x smaller |
| Latency p50, 200 jobs (ms) | 4.74 | 2.47 | 1.9x faster |
| Latency p95 (ms) | 8.55 | 3.64 | 2.3x faster |
| Sequential calls/s | 181 | 385 | 2.1x faster |
| Concurrent calls/s (20 tasks) | 188 | 594 | 3.2x faster |
| CPU per call (ms) | 5.00 | 2.03 | 2.5x faster |

- *Install size* counts each SDK's whole dependency closure: httpx, attrs, dateutil and others for 0.5.2; Pydantic and its dependencies for 1.1.
- 1.1 imports Pydantic and builds its model classes at import, so its import time is higher; every call after that is cheaper.
- Both SDKs return model objects. 1.1 builds Pydantic models from the JSON the Rust core fetched.
