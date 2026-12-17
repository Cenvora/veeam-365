"""Minimal VB365 REST mock for SDK benchmarks: token, jobs (offset paging), ServiceInstance probe.

Usage: python mock_vb365.py PORT [JOBS]
"""

import json
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = int(sys.argv[1])
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 200
ORG = str(uuid.UUID(int=500))
REPO = str(uuid.UUID(int=999))

JOB_LIST = [
    {
        "id": str(uuid.UUID(int=i + 1)),
        "name": f"Backup Job {i:03d}",
        "description": "Nightly backup of Exchange, SharePoint, OneDrive and Teams",
        "backupType": "EntireOrganization",
        "organizationId": ORG,
        "repositoryId": REPO,
        "schedulePolicy": {
            "scheduleEnabled": True,
            "backupWindowEnabled": False,
            "type": "Daily",
            "dailyType": "Everyday",
            "dailyTime": "22:00:00",
            "retryEnabled": True,
            "retryNumber": 3,
            "retryWaitInterval": 10,
        },
        "lastRun": "2026-12-16T22:00:00.000Z",
        "nextRun": "2026-12-17T22:00:00.000Z",
        "lastBackup": "2026-12-16T22:41:12.000Z",
        "isEnabled": True,
        "lastStatus": "Success",
        "eTag": 7,
        "_links": {
            "self": {"href": f"/v8/Jobs/{uuid.UUID(int=i + 1)}"},
            "organization": {"href": f"/v8/Organizations/{ORG}"},
            "backupRepository": {"href": f"/v8/BackupRepositories/{REPO}"},
        },
    }
    for i in range(JOBS)
]

TOKEN = json.dumps(
    {
        "access_token": "bench-access",
        "token_type": "bearer",
        "refresh_token": "bench-refresh",
        "expires_in": 900,
        ".issued": "2026-12-17T00:00:00.000+00:00",
        ".expires": "2099-12-17T00:00:00.000+00:00",
    }
).encode()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):  # noqa: A002  # quiet
        pass

    def _send(self, code, body=b"", ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _drain(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            self.rfile.read(n)

    def do_POST(self):
        self._drain()
        path = urlparse(self.path).path
        if path == "/v8/token":
            return self._send(200, TOKEN)
        if path == "/v8/token/logout":
            return self._send(204)
        self._send(404, b'{"errorCode":"NotFound","message":"no route"}')

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/v8/ServiceInstance":
            return self._send(401, b'{"message":"Authorization has been denied for this request."}')
        if u.path == "/v8/Jobs":
            q = parse_qs(u.query)
            offset = int(q.get("offset", ["0"])[0])
            limit = min(int(q.get("limit", ["200"])[0]), 1000)
            page = JOB_LIST[offset : offset + limit]
            body = json.dumps({"offset": offset, "limit": limit, "results": page}).encode()
            return self._send(200, body)
        self._send(404, b'{"errorCode":"NotFound","message":"no route"}')


ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer.request_queue_size = 256
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
