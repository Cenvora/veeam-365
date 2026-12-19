<h1 align="center">
<br>
<img src="https://raw.githubusercontent.com/Cenvora/veeam-365/main/media/Veeam_logo_2024_RGB_main_20.png"
     alt="Veeam Logo"
     height="100">
<br>
<br>
Veeam Backup for Microsoft 365 API Client
</h1>

<h4 align="center">
One Rust core with Python and Go wrappers for the Veeam Backup for Microsoft 365 REST API
</h4>

<!-- Summary -->
This project is an independent, open source client for the Veeam Backup for Microsoft 365 <a href="https://helpcenter.veeam.com/references/vbo365/8/rest/tag/SectionAbout">REST API</a>. It is not affiliated with, endorsed by, or sponsored by Veeam Software.
<!-- Summary -->

> **1.1.** This repository replaces [veeam-365-python](https://github.com/Cenvora/veeam-365-python) and the separate Go SDK. The PyPI package keeps the name `veeam-365`, and 1.1 keeps the 0.x models and imports. [DESIGN.md](DESIGN.md) explains the design and lists what changed from 0.x.

## Why one core

The HTTP client, login, token refresh, version negotiation and pagination are written once, in Rust. Each language wrapper is a thin layer over that core, so a new Veeam release means one change in one repository instead of one per language.

| | veeam-365 0.5 (Python) | veeam-365 1.1 |
| --- | --- | --- |
| Wheel | 4.2 MB, about 3,800 files | about 1.7 MB, 30 files |
| API versions | one generated package per version | one operation table for all versions |
| Languages | Python | Python, Go, Rust |

| Language | Package | How it reaches the core |
| --- | --- | --- |
| Python ≥3.10 | `veeam-365` on PyPI (abi3 wheel) | PyO3 extension module |
| Go ≥1.25 | `github.com/Cenvora/veeam-365/go/vb365` | C ABI library loaded with purego (no cgo) |
| Rust | `veeam-365-core` crate | native |

[benchmarks/](benchmarks/README.md) compares 0.5.2 and 1.1 on startup, memory, latency and CPU.

## Supported Versions

<table>
  <tr><th>VB365 Version</th><th>API Version</th><th>Supported</th></tr>
  <tr><td>8.0.2.159</td><td>v8</td><td>&#9989;</td></tr>
  <tr><td>7.0.0.2911</td><td>v7</td><td>&#9989;</td></tr>
  <tr><td>6.0.0.367</td><td>v6</td><td>&#9989;</td></tr>
  <tr><td>&lt; 6.0.0.367</td><td>&lt; v6</td><td>&#10060;</td></tr>
</table>

All 525 operations across these versions are available in every language. Each operation and query parameter records which API versions have it. If the connected server's version can't serve a call, the client refuses it with a clear error instead of sending it and getting an error back. Operations whose path moved between versions (for example `Job_Add`, which was `/Organizations/{organizationId}/Jobs` before v8 and is `/Jobs` on v8) are sent to the right path for the connected version.

## How to support new API versions

No local tooling is needed:

1. Download the new version's OpenAPI JSON from the VB365 server's Swagger UI (see [Evaluation with Swagger UI](https://helpcenter.veeam.com/references/vbo365/8/rest/tag/SectionOverview#section/Evaluation-with-Swagger-UI) in the REST reference).
2. On GitHub, open the `specs/` folder and choose **Add file → Upload files**. Upload the spec as `vb365_rest_vN.json`, then pick **Create a new branch and start a pull request**.
3. The *Regenerate* workflow runs the code generator and commits the regenerated Rust, Python and Go files to your pull request. CI then builds and tests all three languages.
4. Add the release to the table above, merge, and publish a GitHub release. The release workflow builds the wheels and native libraries and publishes them to PyPI.

To do it locally instead, put the spec in `specs/`, run `python codegen/gen.py` (standard library only), and commit the result.

## Install

### From PyPI
```sh
pip install veeam-365
```

### Go
```sh
go get github.com/Cenvora/veeam-365/go@latest
```
Download the native library for your platform from the [releases page](https://github.com/Cenvora/veeam-365/releases). The Go package looks for it in `$VEEAM_365_LIB`, then next to the executable, then on the system library path. The file is `veeam_365.dll`, `libveeam_365.so` or `libveeam_365.dylib`, depending on the platform.

### From Source
```sh
git clone https://github.com/Cenvora/veeam-365.git
cd veeam-365
pip install maturin
maturin develop            # builds the Rust core and installs the Python package
```

## Usage

### Python

#### Create a client and connect
The client keeps the 0.x API: build it, then `connect()` (or let the first call connect).

```python
import asyncio
from veeam_365 import VeeamClient


async def main():
    vb365 = VeeamClient(
        "https://vb365.example.com:4443",
        "administrator",
        "SuperSecretPassword",
        verify_ssl=False,  # VB365 ships a self-signed certificate
    )
    await vb365.connect()
    print(vb365.api_version)  # negotiated, e.g. "v8"

    # use the client...

    await vb365.close()


asyncio.run(main())
```

`VeeamClient` is also an async context manager that logs out on exit:

```python
async with VeeamClient(base_url, username, password) as vb365:
    ...
```

If you leave `api_version` unset, the client picks the newest version that both the server and this library speak. Pass `api_version="v7"` to pin one. `verify_ssl` takes `True`, `False`, a CA bundle path or an `ssl.SSLContext`, as in 0.x; `ca_pem="-----BEGIN CERTIFICATE-----..."` trusts a certificate given as text. Redirects are refused by default (`follow_redirects=True` allows them for a server you trust), and each response body is capped at 16 MiB (`max_response_bytes=0` lifts the cap). The Go client has the same two settings, `FollowRedirects` and `MaxResponseBytes`.

On v7 and later the client asks for a token without the antiforgery check (`disable_antiforgery_token=true`), so the 0.x `disable_antiforgery_token` argument is still accepted but has no effect.

#### Timeouts
Every request times out after 30 seconds by default. Pass `timeout=` in seconds to change it.

#### Detect the API version and port

The REST API has no endpoint that reports its supported versions. `detect_api_version` probes `GET /vN/ServiceInstance` for each version it knows: a server that serves a version answers with data or asks for a login (401 or 403); any other answer means the version isn't served. It needs no credentials. It returns the newest version both sides speak, or `None` if none answered:

```python
from veeam_365 import detect_api_version, detect_rest_api

api_version = await detect_api_version("https://vb365.example.com:4443", verify_ssl=False)
```

If you don't know the port either, `detect_rest_api` finds both at once. VB365 serves the REST API on 4443 by default; pass `ports=` if yours was changed:

```python
endpoint = await detect_rest_api("vb365.example.com", verify_ssl=False)
if endpoint:
    print(endpoint.port, endpoint.api_version)  # e.g. 4443 v8
    base_url = f"https://vb365.example.com{endpoint.base_url_suffix}"
```

Detect once and store the result rather than detecting on every start. Otherwise a server upgrade would move you onto a newer API version without warning.

To check before calling whether a version has an operation, or one of its parameters, use `supports`. It reads the specs compiled into the SDK and makes no request:

```python
from veeam_365 import supports

supports("v7", "health_get")  # False: /Health arrived in v8
supports("v8", "job_session_get", "status")  # True
```

#### Call an API endpoint
Every operation is a method named after its operation ID in snake_case. Path parameters can be positional, and everything else is a keyword argument. Results are Pydantic models from `veeam_365.models`, with the same class, field and enum names as 0.x:

```python
from veeam_365 import models

job = await vb365.job_get_by_id("6f2c7b1e-...")  # models.RESTJob
print(job.name, job.backup_type, job.last_run)  # snake_case fields; UUIDs, datetimes and enums are parsed
await vb365.job_start_action(job.id, body=models.RESTStartJobOptions(full=False))
await vb365.job_start_action(job.id, body={"full": False})  # dicts work too
```

Models accept and keep fields the spec doesn't list (`job.additional_properties`, `job["newField"]`), and enums accept values the spec doesn't list yet, so a newer server doesn't break parsing. If the server sends a value that contradicts the spec (a string where the spec says a number, say), that value is dropped to `None` with a warning instead of failing the whole call. `to_dict()` and `from_dict()` convert to and from the server's camelCase JSON. To skip the models, `call_raw("job_get_by_id", {"jobId": ...})` and `call_all_raw(...)` return plain JSON.

Code written for 0.x keeps working: `from veeam_365.v8.models import RESTJob`, `from veeam_365.v8.api.job import job_get` with `await vb365.call(job_get.asyncio, ...)`, `vb365.api("job")`, and the `VeeamAuthenticationError`/`VeeamSessionError` names all resolve to the new classes. The one difference: a failed call raises (see Errors below) instead of returning an `Error` model.

#### Pagination
List operations take `limit` and `offset` and return one page (`models.PageOf...`, with `offset`, `limit` and `results`). Every paginated operation has an `_all` twin that follows the pages for you and returns the combined `results`:

```python
page = await vb365.job_get(limit=50, offset=0)
jobs = await vb365.job_get_all()
```

#### Errors
The client handles authentication for you:

- An expired token is refreshed once, even when several calls need it at the same time.
- If the server refuses the refresh, the client falls back to the password login.
- A call that hits a revoked session is retried once after a fresh login.

| Exception | Meaning | What to do |
| --- | --- | --- |
| `veeam_365.AuthError` | The server refused the username or password. | Ask for new credentials. |
| `veeam_365.SessionError` | The server rejected the session even after a fresh login. | Retry later; it isn't a credentials problem. |
| `veeam_365.ApiError` | The server returned an error. `.status` holds the HTTP status, `.code` Veeam's `errorCode`, `.message` the server's message, and `.body` the parsed JSON body, if any (`/Health` answers 503 with the full report). | Depends on the call. |
| `veeam_365.NotInVersionError` | The operation or parameter needs a different API version than the server has. | Upgrade VB365 or skip the feature. |
| `veeam_365.TransportError` | The server couldn't be reached, or the request timed out. | Treat as transient. |

All of them subclass `veeam_365.VeeamError`. `AuthError` and `SessionError` also subclass `PermissionError`, so code that catches `PermissionError` keeps working.

### Go

```go
c, err := vb365.Connect(ctx, vb365.Config{
    BaseURL:            "https://vb365.example.com:4443",
    Username:           "administrator",
    Password:           "SuperSecretPassword",
    InsecureSkipVerify: true, // VB365 ships a self-signed certificate
})
if err != nil {
    return err
}
defer c.Logout(ctx)

// One typed method per operation, named after its operationId, returning structs from vb365/models.
job, err := c.Job_GetById(ctx, id) // *models.RESTJob
fmt.Println(*job.Name, *job.BackupType)

// Optional query parameters go in a <Name>Params struct.
limit := int64(50)
page, err := c.Job_Get(ctx, &vb365.Job_GetParams{Limit: &limit}) // *models.PageOfRESTJob

// <Name>All follows the pagination for you and returns every item.
jobs, err := c.Job_GetAll(ctx, nil) // []models.RESTJob

// Request bodies are model structs too.
full := false
_, err = c.Job_StartAction(ctx, id, &models.RESTStartJobOptions{Full: &full})

// Find the port and API version without credentials (nil ports means 4443).
endpoint, err := vb365.DetectRESTAPI(ctx, "vb365.example.com", nil, vb365.ProbeOptions{InsecureSkipVerify: true})
```

Each method's doc comment names the HTTP route and the first API version that has it; calling it against an older server returns a `not_in_version` error.

Fields are pointers, so a field the server left out is `nil`. Date-time fields are `models.Time`, which embeds `time.Time`, reads timestamps with or without a zone, and keeps text it can't parse in `Raw`. When a server sends a value of the wrong type for a field, the call still succeeds: that field is left zero and `Config.OnSpecMismatch` is called, or a warning is logged with `log/slog` if it's nil. The untyped `Call`, `CallInto` and `CallAll` (`json.RawMessage`) take the same operations.

Errors are `*vb365.Error` values. Each has a `Kind`: `api`, `auth`, `session`, `not_in_version`, `unsupported`, `transport` or `argument`. API errors also carry `Status` and `Code`.

## Development

```sh
cargo test --workspace                       # Rust core, with a mock VB365 server
cargo build --release -p veeam-365-ffi
maturin develop && pytest python/tests       # Python
ruff format --check . && ruff check . && ty check   # Python lint and types
cd go && VEEAM_365_LIB=../target/release/libveeam_365.so go test ./...   # Go
```

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes, with tests
4. Submit a pull request

## 🤝 Core Contributors
This project is made possible thanks to the efforts of:

- [Jonah May](https://github.com/JonahMMay)
- [Maurice Kevenaar](https://github.com/mkevenaar)

We’re grateful for their continued support and contributions.

## License

Apache-2.0
