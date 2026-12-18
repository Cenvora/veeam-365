"""The Python wrapper against a stdlib mock of the VB365 REST API."""

from __future__ import annotations

import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, ClassVar
from urllib.parse import parse_qs, urlparse

import pytest
import veeam_365
from veeam_365 import ApiError, ArgumentError, NotInVersionError, SessionError, VeeamClient, models

IDS = [f"00000000-0000-0000-0000-00000000000{i}" for i in range(5)]
JOBS: list[dict[str, Any]] = [
    {"id": job_id, "name": f"job {i}", "backupType": "EntireOrganization", "isEnabled": True}
    for i, job_id in enumerate(IDS)
]
J2 = IDS[2]
NEW = "00000000-0000-0000-0000-0000000000ee"
ODD = "00000000-0000-0000-0000-0000000000ff"  # a job whose JSON breaks the spec
ODD_JOB = {"id": ODD, "name": "odd", "backupType": "FutureJobType", "isEnabled": "sometimes", "extraField": 7}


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
            self._send(201, {"id": NEW, **json.loads(body)})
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
            job = ODD_JOB if job_id == ODD else next((j for j in JOBS if j["id"] == job_id), None)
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
    vb365 = VeeamClient(url, "svc", "pw", api_version=version)
    await vb365.connect()
    return vb365


def test_module_metadata():
    assert "v8" in veeam_365.KNOWN_VERSIONS
    client = VeeamClient("vb365", "u", "p")
    assert {"job_get", "job_get_all", "job_get_by_id"} <= set(dir(client))
    with pytest.raises(ValueError, match="v99"):
        VeeamClient("vb365", "u", "p", api_version="v99")


def test_0x_constructor_signature():
    # 0.x: (host, username, password, api_version, verify_ssl, disable_antiforgery_token, timeout)
    client = VeeamClient("vb365", "u", "p", "v8", False, True, 12.0)
    assert client.api_version == "v8"
    assert client.disable_antiforgery_token is True


def test_supports_tracks_operation_and_parameter_versions():
    assert veeam_365.supports("v8", "job_get", "limit")
    assert not veeam_365.supports("v7", "job_get", "limit")
    assert veeam_365.supports("v7", "Job_Get")
    assert veeam_365.supports("v8", "job_session_get", "status")
    assert not veeam_365.supports("v7", "job_session_get", "status")
    assert not veeam_365.supports("v6", "health_get")
    assert not veeam_365.supports("not a version", "job_get")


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
    assert not veeam_365.supports("v8", "job_enable_action", "body")
    assert not veeam_365.supports("v8", "no_such_operation")


async def test_typed_model_and_positional_path_param(server):
    vb365 = await connect(server)
    assert vb365.api_version == "v8"
    job = await vb365.job_get_by_id(J2)
    assert isinstance(job, models.RESTJob)
    assert job.id == uuid.UUID(J2)
    assert job.backup_type is models.RESTJobBackupType.ENTIREORGANIZATION
    assert job.name == "job 2"
    assert job.to_dict() == JOBS[2]
    method, path, headers = Handler.log[-1]
    assert (method, path) == ("GET", f"/v8/Jobs/{J2}")
    assert headers["authorization"] == "Bearer t1"


async def test_first_call_connects(server):
    vb365 = VeeamClient(server, "svc", "pw", api_version="v8")
    job = await vb365.job_get_by_id(J2)
    assert job.name == "job 2"
    assert Handler.log[0][:2] == ("POST", "/v8/token")


async def test_paged_result_and_all_variant(server):
    vb365 = await connect(server)
    page = await vb365.job_get(limit=2, offset=1)
    assert isinstance(page, models.PageOfRESTJob)
    assert page.limit == 2 and page.results is not None
    assert [str(j.id) for j in page.results] == IDS[1:3]
    jobs = await vb365.job_get_all(organization_id="org-1")
    assert all(isinstance(j, models.RESTJob) for j in jobs)
    assert [str(j.id) for j in jobs] == IDS
    first = urlparse(Handler.log[2][1])
    assert parse_qs(first.query)["organizationId"] == ["org-1"]


async def test_body_as_model_or_dict(server):
    vb365 = await connect(server)
    spec = models.RESTCreateBackupJob(name="nightly", backup_type=models.RESTCreateBackupJobBackupType.SELECTEDITEMS)
    created = await vb365.job_add(body=spec)
    assert isinstance(created, models.RESTJob)
    assert created.backup_type is models.RESTJobBackupType.SELECTEDITEMS
    assert created.to_dict() == {"id": NEW, "name": "nightly", "backupType": "SelectedItems"}
    assert Handler.log[-1][:2] == ("POST", "/v8/Jobs")
    sent = await vb365.call_raw("job_add", body={"name": "raw", "backupType": "EntireOrganization"})
    assert sent == {"id": NEW, "name": "raw", "backupType": "EntireOrganization"}


async def test_values_off_spec_are_kept_or_dropped_with_a_warning(server):
    vb365 = await connect(server)
    with pytest.warns(UserWarning, match=r"job_get_by_id: .*isEnabled"):
        job = await vb365.job_get_by_id(ODD)
    assert job.is_enabled is None  # "sometimes" is not a bool: dropped
    assert job.backup_type == "FutureJobType"  # unknown enum values pass through
    assert str(job.backup_type) == "FutureJobType"
    assert job.additional_properties == {"extraField": 7}
    assert job["extraField"] == 7
    assert models.RESTJobBackupType("selecteditems") is models.RESTJobBackupType.SELECTEDITEMS


async def test_0x_call_styles(server):
    from veeam_365.v8.api.job import job_get_by_id  # ty: ignore[import-not-found]
    from veeam_365.v8.models import RESTJob  # ty: ignore[import-not-found]
    from veeam_365.v8.models.rest_job import RESTJob as ByModule  # ty: ignore[import-not-found]
    from veeam_365.v8.types import UNSET  # ty: ignore[import-not-found]

    vb365 = await connect(server)
    assert RESTJob is ByModule is models.RESTJob
    assert not UNSET
    by_module = await vb365.call(job_get_by_id.asyncio, job_id=J2, client=object())
    by_name = await vb365.call("job_get_by_id", J2)
    by_namespace = await vb365.api("job").job_get_by_id(J2)
    assert by_module == by_name == by_namespace
    assert isinstance(by_module, RESTJob)


def test_0x_module_paths():
    from veeam_365.client import VeeamClient as Client
    from veeam_365.exceptions import VeeamAuthenticationError, VeeamError, VeeamSessionError
    from veeam_365.versions import VERSION_TO_PACKAGE

    assert Client is VeeamClient
    assert VeeamAuthenticationError is veeam_365.AuthError
    assert VeeamSessionError is SessionError
    assert issubclass(VeeamSessionError, VeeamError)
    assert issubclass(VeeamAuthenticationError, PermissionError)
    assert VERSION_TO_PACKAGE == {"v6": "veeam_365.v6", "v7": "veeam_365.v7", "v8": "veeam_365.v8"}


async def test_api_error_carries_status_and_code(server):
    vb365 = await connect(server)
    missing = "00000000-0000-0000-0000-0000000000aa"
    with pytest.raises(ApiError) as exc:
        await vb365.job_get_by_id(missing)
    assert exc.value.status == 404
    assert exc.value.code == "ItemNotFound"
    assert missing in str(exc.value)
    assert exc.value.body == {"errorCode": "ItemNotFound", "message": f"job {missing} not found"}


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
        await vb365.job_get(limit=1)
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
        await vb365.job_get_by_id(J2)
    assert Handler.log[-1][:2] == ("POST", "/v8/token/logout")


async def test_detect_api_version(server):
    assert await veeam_365.detect_api_version(server) == "v7"
    # Nothing listening: None, not an error.
    assert await veeam_365.detect_api_version("http://127.0.0.1:9", timeout=2) is None
    with pytest.raises(ArgumentError):
        await veeam_365.detect_api_version("ftp://vb365")


async def test_detect_takes_0x_arguments(server):
    from veeam_365 import discovery

    # 0.x keywords: verify_ssl, versions, client (ignored); verify_tls is the 1.x alias.
    assert await discovery.detect_api_version(server, verify_ssl=False, client=object()) == "v7"
    assert await discovery.detect_api_version(server, versions=["v6", "junk"]) == "v6"
    assert await discovery.detect_api_version(server, versions=["v8"]) is None
    assert await discovery.detect_api_version(server, versions=["junk"]) is None
    assert await discovery.detect_api_version(server, verify_tls=False) == "v7"
    assert discovery.newest_first(["v6", "x", "v10", "v8"]) == ["v10", "v8", "v6"]
    assert discovery.probe_url("https://h:4443/", "v8") == "https://h:4443/v8/ServiceInstance"
    assert discovery.DEFAULT_PORTS == (discovery.REST_PORT,) == (4443,)


async def test_detect_rest_api_none_and_endpoint_shape():
    assert await veeam_365.detect_rest_api("127.0.0.1", ports=[9], timeout=2) is None
    ep = veeam_365.RestApiEndpoint(4443, "v8")
    assert ep.base_url_suffix == ":4443" and ep.port == 4443
    with pytest.raises(ArgumentError):
        await veeam_365.detect_rest_api("vb365/x")


async def test_connect_detects_version(server):
    async with VeeamClient(server, "svc", "pw", timeout=5.5) as vb365:
        await vb365.connect()
        assert vb365.api_version == "v7"


async def test_second_401_is_session_error(server):
    vb365 = await connect(server)
    with pytest.raises(SessionError) as exc:
        await vb365.job_get_by_id("revoked")
    assert isinstance(exc.value, PermissionError)
    assert exc.value.status == 401
    assert issubclass(veeam_365.AuthError, PermissionError)
