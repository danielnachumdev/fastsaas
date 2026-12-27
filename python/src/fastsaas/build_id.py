"""Build-id primitives: sources for the served SPA build id + response header.

Pattern proven in raft (``BuildIdMiddleware`` / ``ServeBuildId``), tummytime,
and waymark; parameterized here so each consumer sets its own header name and
id source instead of copy-pasting renamed constants.
"""

import json
import os
import re
from collections.abc import Sequence
from pathlib import Path

from starlette.types import ASGIApp, Receive, Scope, Send

_SAFE_ID = re.compile(r"^[0-9A-Za-z._-]{1,64}$")
_SAFE_HEADER = re.compile(r"^[A-Za-z0-9-]{1,48}$")


def _safe_id(value: object) -> str | None:
    """Return the value when it is a header-safe id string, else ``None``."""
    if isinstance(value, str) and _SAFE_ID.match(value):
        return value
    return None


class FileBuildId:
    """Read ``build.json`` (Vite asset) beside the SPA bundle.

    Re-reads only when the file changes. ``current()`` is ``None`` when no
    bundle is baked (editable/dev install), so no header is sent.
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._cached: tuple[int, str | None] | None = None

    def current(self) -> str | None:
        try:
            mtime = self._path.stat().st_mtime_ns
        except OSError:
            return None
        if self._cached is None or self._cached[0] != mtime:
            self._cached = (mtime, self._read())
        return self._cached[1]

    def _read(self) -> str | None:
        try:
            doc = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return _safe_id(doc.get("buildId") if isinstance(doc, dict) else None)


class EnvBuildId:
    """Build id from an env var (CD git SHA), with a file fallback.

    Mirrors the tummytime/waymark image convention: ``<APP>_BUILD_ID`` env or
    ``/app/<APP>_BUILD_ID`` baked into the image.
    """

    def __init__(self, env_var: str, file_path: Path | None = None) -> None:
        self._env_var = env_var
        self._file_path = file_path or Path("/app") / env_var
        self._cached: str | None = None

    def current(self) -> str | None:
        if self._cached is None:
            self._cached = self._read()
        return self._cached

    def _read(self) -> str | None:
        value = os.environ.get(self._env_var) or self._read_file()
        return _safe_id(value)

    def _read_file(self) -> str | None:
        try:
            return self._file_path.read_text(encoding="utf-8").strip() or None
        except OSError:
            return None


class BuildIdMiddleware:
    """Echo the served SPA build id so a tab on an older bundle reloads.

    Sends ``<header>`` on every HTTP response when any source resolves an id;
    the first source with a value wins. Pair with ``fastsaas``'s
    ``createBuildRefresh`` on the SPA side.
    """

    def __init__(
        self, app: ASGIApp, sources: Sequence[FileBuildId | EnvBuildId], header: str
    ) -> None:
        if not _SAFE_HEADER.match(header):
            raise ValueError(f"invalid build header name: {header!r}")
        self.app = app
        self._sources = list(sources)
        self._header = header.lower().encode("ascii")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        build_id = self._current(scope)
        if build_id is None:
            await self.app(scope, receive, send)
            return
        value = build_id.encode("ascii")

        async def send_with_build(message: dict) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or [])
                headers.append((self._header, value))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_with_build)

    def _current(self, scope: Scope) -> str | None:
        if scope["type"] != "http":
            return None
        for source in self._sources:
            build_id = source.current()
            if build_id is not None:
                return build_id
        return None
