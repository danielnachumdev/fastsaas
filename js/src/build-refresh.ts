/**
 * Reload a tab that runs a stale SPA bundle once a newer deploy is served.
 *
 * Vite bakes one id into the bundle (``buildIdPlugin``) and into
 * ``build.json``; the API echoes the served id as ``X-<App>-Build`` on every
 * response (``fastsaas.BuildIdMiddleware``). A mismatch means this tab runs an
 * old bundle (cached shell / stale service worker): drop workers and caches,
 * then reload. At most one reload per served id per tab, so a broken deploy
 * cannot loop; after that the user only gets a notice.
 *
 * Generalized from raft / tummytime / waymark ``buildRefresh.ts``.
 */

export type BuildRefreshStep = "none" | "defer" | "reload" | "notify";

export interface BuildRefreshInput {
  bundle: string | null;
  served: string | null;
  /** Served id this tab already reloaded for; ``undefined`` = cannot record. */
  attempted: string | null | undefined;
  editing: boolean;
}

export function buildRefreshStep(input: BuildRefreshInput): BuildRefreshStep {
  const { bundle, served, attempted } = input;
  if (!bundle || !served || bundle === served) return "none";
  if (attempted === undefined || attempted === served) return "notify";
  return input.editing ? "defer" : "reload";
}

export interface ResponseLike {
  status: number;
  headers: { get(name: string): string | null };
}

export interface BuildRefreshOptions {
  /** Response header the API echoes, e.g. ``X-Myapp-Build``. */
  header: string;
  /** sessionStorage key recording the last reload attempt per tab. */
  attemptKey: string;
  /** This bundle's baked id (from the plugin global); null = inert. */
  bundleId: () => string | null;
  /** Notice shown when a reload already happened for this served id. */
  notify?: () => void;
  /** Override the "don't yank an open form" probe. */
  isEditing?: () => boolean;
}

export type StaleBuildRefresher = (res: ResponseLike) => Promise<void>;

/** Build a per-app refresher; call it from every API response path. */
export function createBuildRefresh(options: BuildRefreshOptions): StaleBuildRefresher {
  const notify = options.notify ?? defaultNotify;
  const isEditing = options.isEditing ?? domIsEditing;
  let settled = false;

  return async (res: ResponseLike): Promise<void> => {
    if (settled || res.status === 401) return;
    const served = res.headers.get(options.header);
    const step = buildRefreshStep({
      bundle: options.bundleId(),
      served,
      attempted: readAttempt(options.attemptKey),
      editing: isEditing(),
    });
    if (step === "none" || step === "defer") return;
    settled = true;
    if (step === "reload" && served !== null && recordAttempt(options.attemptKey, served)) {
      await reloadFresh();
      return;
    }
    notify();
  };
}

function readAttempt(attemptKey: string): string | null | undefined {
  try {
    return globalThis.sessionStorage.getItem(attemptKey);
  } catch {
    return undefined;
  }
}

function recordAttempt(attemptKey: string, served: string): boolean {
  try {
    globalThis.sessionStorage.setItem(attemptKey, served);
    return true;
  } catch {
    return false;
  }
}

/** Don't yank an open form or a focused field; the next API call retries. */
function domIsEditing(): boolean {
  const doc = globalThis.document;
  if (!doc) return false;
  if (doc.querySelector('[role="dialog"], dialog[open]')) return true;
  const el = doc.activeElement as HTMLElement | null;
  if (!el) return false;
  return el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName);
}

async function dropServiceWorkers(
  container: Pick<ServiceWorkerContainer, "getRegistrations"> | undefined,
): Promise<void> {
  if (!container) return;
  try {
    const regs = await container.getRegistrations();
    await Promise.all(regs.map((reg) => reg.unregister()));
  } catch {
    /* unsupported / insecure context — reload anyway */
  }
}

async function reloadFresh(): Promise<void> {
  await dropServiceWorkers(globalThis.navigator?.serviceWorker);
  try {
    const keys = await caches.keys();
    await Promise.all(keys.map((key) => caches.delete(key)));
  } catch {
    /* Cache Storage unavailable — reload anyway */
  }
  window.location.reload();
}

function defaultNotify(): void {
  console.warn("A newer build is live — reload the page to update.");
}
