# platform-kit

**Shared building blocks for danielnachumdev apps — published, not copy-pasted.**

Every app repo (raft, tummytime, waymark) had hand-copied the same primitives
with renamed constants: the build-id middleware + stale-bundle refresh, UTC
timestamp columns. This repo is the single source of truth. Apps depend on the
published packages and get every fix as a Dependabot bump.

| Package | Registry | Import / install |
|---------|----------|------------------|
| `api-kit` | **PyPI** | `uv add api-kit` |
| `spakit` | **npm** | `npm install spakit` |

**One version train:** a release tag `vX.Y.Z` (from your `bumpPatch` /
`bumpMinor` / `bumpMajor` / `noBump` PR labels via `danielnachumdev/actions`
semver-cd) publishes **both** registries at the same version.

## What ships today

- `api_kit.BuildIdMiddleware` + `FileBuildId` / `EnvBuildId` — echoes the
  served SPA build id (`X-<App>-Build`) so stale tabs reload (the raft →
  tummytime → waymark lineage, parameterized)
- `api_kit.UTCDateTime` — SQLite-safe timezone-aware timestamp column (waymark)
- `spakit.buildIdPlugin` — Vite plugin baking `<APP>_BUILD_ID` into the bundle
  and emitting `build.json` (never precached)
- `spakit.createBuildRefresh` — mismatch → drop service workers + caches →
  reload once per served id per tab, deferred while editing, else notify

Roadmap (extracted when a third copy appears): RBAC `require()` primitives,
API-token hashing, VAPID fallback, rate-limit middleware, i18n en+he kit +
locale checker, SW push handlers, preferences codec.

## Consumer wiring (FastAPI + Vite)

```python
from api_kit import BuildIdMiddleware, EnvBuildId, FileBuildId

app.add_middleware(
    BuildIdMiddleware,
    sources=[FileBuildId(SPA_BUILD_JSON), EnvBuildId("MYAPP_BUILD_ID")],
    header="X-Myapp-Build",
)
```

```ts
// vite.config.ts
import { buildIdPlugin } from "spakit";
plugins: [buildIdPlugin({ globalName: "__MYAPP_BUILD_ID__", envVar: "MYAPP_BUILD_ID" })]

// api client
import { createBuildRefresh } from "spakit";
const refreshIfStale = createBuildRefresh({
  header: "X-Myapp-Build",
  attemptKey: "myapp-build-refresh-for",
  bundleId: () => (typeof __MYAPP_BUILD_ID__ === "string" ? __MYAPP_BUILD_ID__ : null),
  notify: myToast,
});
```

## Publishing setup (one-time)

Both publishes use OIDC **trusted publishing** — no tokens stored in CI:

1. **PyPI:** create the `api-kit` project, then add a trusted publisher:
   owner `danielnachumdev`, repo `platform-kit`, branch `main`, workflow
   `cd.yml`, environment `pypi`, job `publish-pypi`.
2. **npm:** on the `spakit` package → Publishing → Trusted publisher with the
   same workflow/job. (`spakit` is used because `spa-kit` is already taken on
   npm; `api-kit` was free on PyPI.)

`noBump` releases create no version → publish jobs skip.

## Development

```bash
cd python && uv sync --extra dev && uv run pytest
cd js && npm install && npm test && npm run build
```

Agent conventions: [`AGENTS.md`](AGENTS.md).
