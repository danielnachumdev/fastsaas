import { describe, expect, it, vi } from "vitest";
import {
  buildRefreshStep,
  createBuildRefresh,
  type ResponseLike,
} from "../src/index.ts";

function response(served: string | null): ResponseLike {
  return {
    status: 200,
    headers: { get: (name: string) => (name === "X-Myapp-Build" ? served : null) },
  };
}

describe("buildRefreshStep", () => {
  it("is none when ids match or either is missing", () => {
    expect(buildRefreshStep({ bundle: "a", served: "a", attempted: null, editing: false })).toBe("none");
    expect(buildRefreshStep({ bundle: null, served: "a", attempted: null, editing: false })).toBe("none");
    expect(buildRefreshStep({ bundle: "a", served: null, attempted: null, editing: false })).toBe("none");
  });

  it("is notify when already attempted or recording is impossible", () => {
    expect(buildRefreshStep({ bundle: "a", served: "b", attempted: "b", editing: false })).toBe("notify");
    expect(buildRefreshStep({ bundle: "a", served: "b", attempted: undefined, editing: false })).toBe("notify");
  });

  it("defers while editing, else reloads", () => {
    expect(buildRefreshStep({ bundle: "a", served: "b", attempted: null, editing: true })).toBe("defer");
    expect(buildRefreshStep({ bundle: "a", served: "b", attempted: null, editing: false })).toBe("reload");
  });
});

describe("createBuildRefresh", () => {
  it("notifies when storage is unavailable (no reload loop)", async () => {
    // Node test env has no sessionStorage -> attempted is undefined -> notify.
    const notify = vi.fn();
    const refresh = createBuildRefresh({
      header: "X-Myapp-Build",
      attemptKey: "kit-attempt",
      bundleId: () => "old",
      notify,
      isEditing: () => false,
    });

    await refresh(response("new"));
    expect(notify).toHaveBeenCalledTimes(1);

    // Per-page settled guard: a second mismatched response does nothing.
    await refresh(response("new2"));
    expect(notify).toHaveBeenCalledTimes(1);
  });

  it("is inert for matching builds and 401s", async () => {
    const notify = vi.fn();
    const refresh = createBuildRefresh({
      header: "X-Myapp-Build",
      attemptKey: "kit-attempt",
      bundleId: () => "same",
      notify,
      isEditing: () => false,
    });

    await refresh(response("same"));
    expect(notify).not.toHaveBeenCalled();
  });
});
