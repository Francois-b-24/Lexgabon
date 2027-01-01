import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("next/headers", () => ({ headers: async () => new Headers() }));

import { POST as chat } from "@/app/api/chat/route";
import { POST as webhook } from "@/app/api/webhooks/supabase/route";

function post(path: string, body: string, headers: Record<string, string> = {}): Request {
  return new Request(`http://localhost${path}`, { method: "POST", body, headers });
}

beforeEach(() => {
  vi.spyOn(console, "error").mockImplementation(() => {});
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("webhook Supabase", () => {
  const call = (sig?: string) =>
    webhook(post("/api/webhooks/supabase", "{}", sig ? { "x-supabase-signature": sig } : {}));

  it("est fermé quand le secret n'est pas configuré", async () => {
    vi.stubEnv("SUPABASE_WEBHOOK_SECRET", "");
    expect((await call("peu-importe")).status).toBe(503);
  });

  it("refuse une signature absente ou fausse, accepte la bonne", async () => {
    vi.stubEnv("SUPABASE_WEBHOOK_SECRET", "secret-de-test");
    expect((await call()).status).toBe(401);
    expect((await call("faux")).status).toBe(401);
    expect((await call("secret-de-test")).status).toBe(200);
  });
});

describe("proxy /api/chat", () => {
  beforeEach(() => vi.stubEnv("LEGAL_AGENT_API_BASE_URL", "http://backend.test"));

  it("rejette un corps démesuré sans appeler le backend", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const res = await chat(post("/api/chat", "x".repeat(1_000_001)));
    expect(res.status).toBe(413);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("ne divulgue pas l'erreur réseau interne", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("ECONNREFUSED 10.0.0.1")));
    const res = await chat(post("/api/chat", "{}"));
    expect(res.status).toBe(502);
    expect(await res.text()).not.toContain("10.0.0.1");
  });

  it("relaie la réponse JSON du backend", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ answer: "ok" })));
    const res = await chat(post("/api/chat", "{}"));
    expect(res.status).toBe(200);
    expect(await res.json()).toEqual({ answer: "ok" });
  });
});
