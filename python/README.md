# api-kit

Shared FastAPI/ASGI primitives for danielnachumdev apps. Extracted from raft /
tummytime / waymark so each app consumes the fix-forward version instead of a
renamed copy.

```bash
uv add api-kit
```

```python
from api_kit import BuildIdMiddleware, EnvBuildId, FileBuildId, UTCDateTime

app.add_middleware(
    BuildIdMiddleware,
    sources=[FileBuildId(SPA_DIR / "build.json"), EnvBuildId("MYAPP_BUILD_ID")],
    header="X-Myapp-Build",
)
```

Pair with the npm package `spakit` on the SPA side (stale-bundle refresh).
Repo: <https://github.com/danielnachumdev/platform-kit>
