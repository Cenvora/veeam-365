# Design

## Why one Rust core

The old SDKs were generated separately for each language and API version.

- The Python wheel `veeam_365` 0.5.2 is 4.2 MB and holds about 3,800 files; installed with its dependencies it is 17.3 MB and 4,051 files. `veeam_spc` 0.5.0 is 79.4 MB.
- Every Veeam release meant regenerating, fixing and releasing each repo.

Here, auth, version negotiation, pagination, error mapping and the operation table live once in Rust. The wrappers only translate types.

| | Old Python wheel | This prototype |
|---|---|---|
| Native code | none (all generated Python) | 3.5 MB extension, 1.6 MB wheel |
| Files | about 3,800 | 14 in the wheel |
| Go side | separate SDK | 3.2 MB library and about 330 lines of Go |

## Layout

```
specs/                      vb365_rest_<version>.json, one per API version (v6, v7, v8)
codegen/gen.py              merges the specs and writes the three generated files (stdlib only)
crates/veeam-365-core        Rust client: Config, Client::{connect, call, call_all, logout}
  src/generated.rs          operation table (method, path, params, first/last API version, older paths)
crates/veeam-365-py          PyO3 module veeam_365._core (abi3-py310, async through pyo3-async-runtimes)
crates/veeam-365-ffi         cdylib "veeam_365": a C ABI that passes JSON envelopes, used by Go
python/veeam_365             VeeamClient (dynamic snake_case methods), _api.pyi and models.pyi (generated types)
go/vb365                      Client over purego; operations.go (generated Op* constants)
```

## Key decisions

- **One merged operation table, not one client per version.** Each operation records the API versions that have it, and each query parameter records the version that added it. When a call names an operation or parameter the connected server doesn't support, it fails with `NotInVersion` before any request is sent.
- **Generic calls, generated models.** The core makes every call as `call(operation, params, body)` and returns the server's JSON, so a new VB365 release is still one spec file. The wrappers parse that JSON into generated types: Pydantic v2 models in Python (`veeam_365.models`, with the 0.x class, field and enum names, merged across all spec versions) and structs in Go (`go/vb365/models`). Both are lenient: unknown fields are kept, unknown enum values are accepted, and a value that contradicts the spec is dropped with a warning instead of failing the call. `call_raw` and `call_all_raw` return the JSON unparsed.
- **Version negotiation.** If `api_version` isn't set, the client probes `GET /vN/ServiceInstance` for each known version (2xx, 401 or 403 means the version is served) and picks the newest version that both sides know.
- **Paths that moved.** A few operations changed path between versions (for example `Job_Add` moved from `/Organizations/{organizationId}/Jobs` to `/Jobs` in v8). The table keeps the older paths per version, and the core sends each call to the path the connected version uses. Parameters that a later version dropped stay optional in the stubs.
- **Auth.** `POST /vN/token` with a form body; on v7+ the core adds `disable_antiforgery_token=true`. Logout (`POST /vN/token/logout`) exists only on v7+, so on v6 `logout` just drops the token.
- **Errors.** Five categories, identical in all three languages:
  - `Api` (with status and Veeam `errorCode`)
  - `Auth`
  - `NotInVersion`
  - `Unsupported`
  - `Transport`

  Argument errors come from the wrappers.
- **TLS.** rustls on the ring backend; a custom CA can be passed as PEM. `verify_tls=false` exists for lab servers.
- **Go without cgo.** purego loads the library at runtime, so `go build` needs no C toolchain and cross-compiles normally.

## Limits of the prototype

- Binary and multipart operations (file downloads and uploads) return `Unsupported`.
- A Go `context` is checked before a call but does not cancel a request already in flight.
- Go users need the native library, which each GitHub release attaches per platform. A `go:embed` of every platform's library (zero setup, a bigger module) is still an option for later.
- Token refresh is implemented but only exercised by the mock tests, not by a real VB365 server yet.

## Migration from 0.x (1.1)

1.1 keeps the 0.x API wherever it can, so most 0.x code runs unchanged:

- Results are models again: `job.name`, `models.RESTJob`, `RESTJobBackupType.SELECTEDITEMS`. Fields are snake_case, and dates, UUIDs and enums are parsed as in 0.x.
- The 0.x import paths still work: `veeam_365.v8.models`, `veeam_365.v8.api.job` (call `job_get.asyncio` through `vb365.call(...)`), and `veeam_365.v8.types.UNSET`, which is now `None`.
- `VeeamClient(host, username, password, api_version, verify_ssl, disable_antiforgery_token, timeout)` and `await client.connect()` work as before. `disable_antiforgery_token` is accepted but the core always disables the check.
- Errors are raised (`ApiError`, `AuthError`, ...) instead of being returned as an `Error` model. `VeeamError`, `VeeamAuthenticationError` and `VeeamSessionError` are aliases for them.
- Every operation is also a method in snake_case (`await vb365.job_get(limit=50)`), which is the recommended style for new code.
- 1.0.0 and its betas returned plain dicts. They are yanked on PyPI; pin `veeam-365>=1.1,<2`.

The language-specific repos keep their `-python` and `-go` names and are archived. The PyPI package keeps the name `veeam-365`.
