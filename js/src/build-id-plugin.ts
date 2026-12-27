/**
 * One id per production build: baked into the bundle as a define and written
 * to ``build.json`` (read by the API → ``X-<App>-Build`` header). A mismatch
 * tells a tab it runs a stale bundle. Dev builds define nothing.
 *
 * Generalized from raft's ``raftBuildId`` and the tummytime/waymark CD SHA
 * baking (``<APP>_BUILD_ID`` env): when ``envVar`` is set and present, its
 * value becomes the id; otherwise a build-time id is generated.
 */

import type { Plugin } from "vite";

export interface BuildIdPluginOptions {
  /** Global baked into the bundle, e.g. ``__MYAPP_BUILD_ID__``. */
  globalName: string;
  /** Env var carrying the deploy id (CD git SHA). Optional. */
  envVar?: string;
  /** Asset emitted beside ``index.html``. Default ``build.json``. */
  buildJsonName?: string;
}

export function buildIdPlugin(options: BuildIdPluginOptions): Plugin {
  const fromEnv = options.envVar ? process.env[options.envVar] : undefined;
  const buildId = fromEnv || Date.now().toString(36);
  const buildJsonName = options.buildJsonName ?? "build.json";

  return {
    name: "fastsaas:build-id",
    config(_config, { command }) {
      if (command !== "build") return;
      return { define: { [options.globalName]: JSON.stringify(buildId) } };
    },
    generateBundle() {
      this.emitFile({
        type: "asset",
        fileName: buildJsonName,
        source: `${JSON.stringify({ buildId })}\n`,
      });
    },
  };
}

/** ``typeof``-safe read of a baked global for ``createBuildRefresh`` callers. */
export function readBakedBuildId(value: unknown): string | null {
  return typeof value === "string" ? value : null;
}
