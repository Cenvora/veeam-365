"""The Python wrapper against a stdlib mock of the VB365 REST API."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, ClassVar
from urllib.parse import parse_qs, urlparse

import pytest
import veeam_365
from veeam_365 import ApiError, ArgumentError, NotInVersionError, SessionError, VeeamClient
from veeam_365.models import RESTCreateBackupJob

JOBS = [{"id": f"j{i}", "name": f"job {i}"} for i in range(5)]


class Handler(BaseHTTPRequestHandler):
    log: ClassVar[list[tuple[str, str, dict]]] = []

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002  # keep pytest output quiet
        pass

    def _send(self, status: int, body: object | None = None) -> None:
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode()
        self.log.append(("POST", self.path, dict(self.headers)))
        if self.path.endswith("/token"):
            self._send(200, {"access_token": "t1", "refresh_token": "r1", "expires_in": 3600})
        elif self.path.endswith("/token/logout"):
            self._send(204)
        elif self.path == "/v8/Jobs":
            self._send(201, {"id": "new", **json.loads(body)})
        else:
            self._send(404, {"errorCode": "NotFound", "message": "no route"})

    def do_GET(self) -> None:
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        self.log.append(("GET", self.path, dict(self.headers)))
        if url.path in ("/v6/ServiceInstance", "/v7/ServiceInstance"):
            self._send(401, {"message": "unauthorized"})  # served, but needs a token
        elif url.path == "/v8/Jobs/revoked":
            self._send(401, {"errorCode": "Unauthorized", "message": "session revoked"})
        elif url.path == "/v8/Health":
            self._send(503, {"status": "Unhealthy", "entries": {"db": {"status": "Unhealthy"}}})
        elif url.path == "/v8/Jobs":
            offset, limit = int(q.get("offset", 0)), min(int(q.get("limit", 200)), 2)  # server caps pages at 2
            self._send(200, {"offset": offset, "limit": limit, "results": JOBS[offset : offset + limit]})
        elif url.path.startswith("/v8/Jobs/"):
            job_id = url.path.rsplit("/", 1)[1]
            job = next((j for j in JOBS if j["id"] == job_id), None)
            if job:
                self._send(200, job)
            else:
                self._send(404, {"errorCode": "ItemNotFound", "message": f"job {job_id} not found"})
        else:
            self._send(404, {"errorCode": "NotFound", "message": "no route"})


@pytest.fixture
def server():
    Handler.log = []
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_port}"
    httpd.shutdown()


async def connect(url: str, version: str = "v8") -> VeeamClient:
    return await VeeamClient.connect(url, "svc", "pw", api_version=version)


def test_module_metadata():
    assert "v8" in veeam_365.KNOWN_VERSIONS
    assert "job_get_all" in dir(VeeamClient.__new__(VeeamClient))


def test_supports_tracks_operation_and_parameter_versions():
    assert veeam_365.supports("v8", "job_get", "limit")
    assert not veeam_365.supports("v7", "job_get", "limit")
    assert veeam_365.supports("v7", "Job_Get")
    assert veeam_365.supports("v8", "job_session_get", "status")
    assert not veeam_365.supports("v7", "job_session_get", "status")
    assert not veeam_365.supports("v6", "health_get")


def test_supports_keeps_newest_operations_on_newer_servers():
    assert veeam_365.supports("v9", "job_get", "limit")
    assert veeam_365.supports("v9", "job_remove_selected_items", "body")
    assert not veeam_365.supports("v9", "copy_job_start", "body")


def test_supports_tracks_which_versions_take_a_body():
    assert veeam_365.supports("v6", "copy_job_start", "body")
    assert not veeam_365.supports("v8", "copy_job_start", "body")
    assert not veeam_365.supports("v7", "job_remove_selected_items", "body")
    assert veeam_365.supports("v8", "job_remove_selected_items", "body")
    assert all(veeam_365.supports(v, "job_start_action", "body") for v in ("v6", "v7", "v8"))
    assert not veeam_365.supports("v8", "job_stop_action", "body")
    assert veeam_365.supports("v8", "job_start_action", "body")
    assert not veeam_365.supports("v8", "job_enable_action", "body")
    assert not veeam_365.supports("v8", "no_such_operation")


async def test_snake_case_methods_and_positional_path_param(server):
    vb365 = await connect(server)
    assert vb365.api_version == "v8"
    job = await vb365.job_get_by_id("j2")
    assert job == {"id": "j2", "name": "job 2"}
    method, path, headers = Handler.log[-1]
    assert (method, path) == ("GET", "/v8/Jobs/j2")
    assert headers["authorization"] == "Bearer t1"


async def test_all_variant_follows_pagination(server):
    vb365 = await connect(server)
    jobs = await vb365.job_get_all(organization_id="org-1")
    assert [j["id"] for j in jobs] == [j["id"] for j in JOBS]
    first = urlparse(Handler.log[1][1])
    assert parse_qs(first.query)["organizationId"] == ["org-1"]


async def test_body_keyword(server):
    vb365 = await connect(server)
    job: RESTCreateBackupJob = {
        "name": "nightly",
        "backupType": "EntireOrganization",
        "organizationId": "org-1",
        "repositoryId": "repo-1",
    }
    created = await vb365.job_add(job)
    assert created == {"id": "new", **job}
    assert Handler.log[-1][:2] == ("POST", "/v8/Jobs")


async def test_api_error_carries_status_and_code(server):
    vb365 = await connect(server)
    with pytest.raises(ApiError) as exc:
        await vb365.job_get_by_id("nope")
    assert exc.value.status == 404
    assert exc.value.code == "ItemNotFound"
    assert "nope" in str(exc.value)
    assert exc.value.message == "job nope not found"
    assert exc.value.body == {"errorCode": "ItemNotFound", "message": "job nope not found"}


async def test_api_error_keeps_json_body(server):
    # /Health answers 503 with the full report; callers still need it.
    vb365 = await connect(server)
    with pytest.raises(ApiError) as exc:
        await vb365.health_get()
    assert exc.value.status == 503
    assert exc.value.body == {"status": "Unhealthy", "entries": {"db": {"status": "Unhealthy"}}}


async def test_param_newer_than_server_version(server):
    vb365 = await connect(server, "v7")
    calls = len(Handler.log)
    with pytest.raises(NotInVersionError):
        await vb365.job_get(organization_id="org-1")
    assert len(Handler.log) == calls  # refused before any request


async def test_argument_errors(server):
    vb365 = await connect(server)
    with pytest.raises(ArgumentError):
        await vb365.job_get_by_id()  # ty: ignore[missing-argument]
    with pytest.raises(ArgumentError):
        await vb365.job_get_by_id("a", "b")  # ty: ignore[too-many-positional-arguments]
    with pytest.raises(AttributeError):
        vb365.not_an_operation  # noqa: B018


async def test_context_manager_logs_out(server):
    async with await connect(server) as vb365:
        await vb365.job_get_by_id("j0")
    assert Handler.log[-1][:2] == ("POST", "/v8/token/logout")


async def test_detect_api_version(server):
    assert await veeam_365.detect_api_version(server) == "v7"
    # Nothing listening: None, not an error.
    assert await veeam_365.detect_api_version("http://127.0.0.1:9", timeout=2) is None
    with pytest.raises(ArgumentError):
        await veeam_365.detect_api_version("ftp://vb365")


async def test_detect_rest_api_none_and_endpoint_shape():
    assert await veeam_365.detect_rest_api("127.0.0.1", ports=[9], timeout=2) is None
    ep = veeam_365.RestApiEndpoint(4443, "v8")
    assert ep.base_url_suffix == ":4443" and ep.port == 4443
    with pytest.raises(ArgumentError):
        await veeam_365.detect_rest_api("vb365/x")


async def test_connect_detects_version(server):
    async with await VeeamClient.connect(server, "svc", "pw", timeout=5.5) as vb365:
        assert vb365.api_version == "v7"


async def test_second_401_is_session_error(server):
    vb365 = await connect(server)
    with pytest.raises(SessionError) as exc:
        await vb365.job_get_by_id("revoked")
    assert isinstance(exc.value, PermissionError)
    assert exc.value.status == 401
    assert issubclass(veeam_365.AuthError, PermissionError)
