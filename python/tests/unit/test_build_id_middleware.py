"""Unit tests for BuildIdMiddleware header behavior."""

from pathlib import Path

import pytest
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route
from starlette.testclient import TestClient

from fastsaas.build_id import BuildIdMiddleware, EnvBuildId, FileBuildId


def _client(middleware_kwargs: dict) -> TestClient:
    app = Starlette(routes=[Route("/", lambda request: PlainTextResponse("ok"))])
    app.add_middleware(BuildIdMiddleware, **middleware_kwargs)
    return TestClient(app)


class TestBuildIdMiddleware:
    def test_sends_header_when_source_resolves(self, monkeypatch) -> None:
        monkeypatch.setenv("MYAPP_BUILD_ID", "sha-123")
        client = _client({"sources": [EnvBuildId("MYAPP_BUILD_ID")], "header": "X-Myapp-Build"})
        response = client.get("/")
        assert response.headers["x-myapp-build"] == "sha-123"

    def test_no_header_when_no_source_resolves(self, monkeypatch, tmp_path: Path) -> None:
        monkeypatch.delenv("MYAPP_BUILD_ID", raising=False)
        absent = EnvBuildId("MYAPP_BUILD_ID", file_path=tmp_path / "absent")
        client = _client({"sources": [absent], "header": "X-Myapp-Build"})
        assert "x-myapp-build" not in response_headers(client)

    def test_first_resolving_source_wins(self, monkeypatch, tmp_path: Path) -> None:
        build_file = tmp_path / "build.json"
        build_file.write_text('{"buildId": "file-id"}', encoding="utf-8")
        monkeypatch.setenv("MYAPP_BUILD_ID", "env-id")
        client = _client(
            {
                "sources": [FileBuildId(build_file), EnvBuildId("MYAPP_BUILD_ID")],
                "header": "X-Myapp-Build",
            }
        )
        assert client.get("/").headers["x-myapp-build"] == "file-id"

    def test_rejects_unsafe_header_name(self) -> None:
        # Starlette instantiates middleware lazily — exercise the ctor directly.
        with pytest.raises(ValueError):
            BuildIdMiddleware(lambda scope, receive, send: None, sources=[], header="X Bad Header!")


def response_headers(client: TestClient) -> dict:
    return dict(client.get("/").headers)
