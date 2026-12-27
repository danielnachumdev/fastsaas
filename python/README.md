# fastsaas (PyPI)

Shared FastAPI/ASGI primitives for danielnachumdev apps. Extracted from raft /
tummytime / waymark so each app consumes the fix-forward version instead of a
renamed copy.

```bash
uv add fastsaas
```

```python
from fastsaas import BuildIdMiddleware, EnvBuildId, FileBuildId, UTCDateTime

app.add_middleware(
    BuildIdMiddleware,
    sources=[FileBuildId(SPA_DIR / "build.json"), EnvBuildId("MYAPP_BUILD_ID")],
    header="X-Myapp-Build",
)
```

Pair with the npm package of the same name, `fastsaas` (Vite build-id plugin +
stale-bundle refresh). Repo: <https://github.com/danielnachumdev/fastsaas>
