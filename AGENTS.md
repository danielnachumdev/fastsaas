# AGENTS.md

Implementation guide for coding agents changing **fastsaas**. Human pitch:
[`README.md`](README.md).

---

## Orientation (read this first)

| Question | Answer |
| -------- | ------ |
| What is this? | The shared-primitives source of truth for danielnachumdev apps, published to registries instead of copy-pasted |
| Packages | `python/` → PyPI **fastsaas**; `js/` → npm **fastsaas** (one name on both registries; import `fastsaas` / `fastsaas`) |
| Version train | ONE repo semver (`vX.Y.Z`) publishes BOTH registries at the same version — never split versions |
| Semver | PR labels `bumpPatch` / `bumpMinor` / `bumpMajor` / `noBump` via `danielnachumdev/actions` semver-cd; `noBump` skips publishing |
| CD | [`.github/workflows/cd.yml`](.github/workflows/cd.yml): CI green on main → semver release → `publish-pypi` + `publish-npm` (OIDC trusted publishing, no tokens) |
| Wheel contract | `scripts/release/build_release_wheel.sh <tag> <out>` stamps `fastsaas.__version__` and prints `wheel=<path>` — a no-op echo breaks every bumpPatch release |
| Consumers | raft / tummytime / waymark (and future apps) depend on the published packages; their AGENTS.md point here |
| Registry setup | One-time trusted-publisher config on PyPI and npm (see README **Publishing setup**); the `pypi` GitHub environment must exist |
| License | MIT — this is the floor layer under app repos; keep it permissive |

## What belongs here (extraction rule)

- **Primitive, proven, product-free.** Extract a mechanism only when it has
  appeared in **2–3 app repos** with the same semantics (the build-id stack and
  `UTCDateTime` qualify). Rename-and-inline copies are the signal.
- Parameterize what differed between copies: header names, env var names,
  global names, storage keys. Options beat constants.
- **Never** product domain models (tummytime families, waymark claim/lease,
  raft gate/router/firewall). Those stay in the apps.
- Roadmap candidates when the next copy appears: RBAC `require()` primitives +
  principal middleware, API-token hashing (shown-once), VAPID auto-fallback,
  per-token rate limiting, i18n en+he kit + locale-key checker, SW
  push/notificationclick helpers, preferences codec.

## Breaking-change discipline

Consumers are live apps. A breaking export = `bumpMajor` + a migration note in
the PR body + follow-up PRs in each consumer repo swapping the import. Prefer
additive options (`bumpMinor`) over renaming APIs. `0.x` is allowed to move,
but each move updates at least one consumer in the same release train.

## Conventions

- Python: class-first, ~200-line files, methods ≤ ~20 lines, imports at module
  scope, `__init__.__all__` eager exports. Ruff (`E,F,I,UP,B`).
- TS: strict, typed public options interfaces, no ambient globals in the kit —
  consumers declare their own (`__MYAPP_BUILD_ID__`) and pass callbacks.
- Tests under `tests/unit` (python) and `tests/` (vitest). The pure decision
  function (`buildRefreshStep`) stays testable without DOM/browser.
- No PII/live inventory in fixtures or examples: `MYAPP`, `@example.com`.

## Tests (commands)

```bash
cd python && uv sync --extra dev && uv run pytest
cd js && npm ci && npm test && npm run build
```

Only commit when asked.

## After bootstrap (repo settings)

1. Soft-protect `main`: require **`CI`** and **`Semver / Semver`**; Dependabot
   auto-merge via the actions hub HOW-TO-USE.
2. Every PR needs exactly one of `bumpPatch` | `bumpMinor` | `bumpMajor` |
   `noBump` (Dependabot gets `noBump`).
3. Create the GitHub **`pypi`** environment (no reviewers needed) and run the
   one-time registry trusted-publisher setup from README.
