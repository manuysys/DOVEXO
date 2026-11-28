import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { api, setAccessToken, type InvitationAcceptResponse } from "@/lib/api";

const fetchMock = vi.fn<typeof fetch>();

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

/** Respuesta real del backend: `MobileAuthResponse`, con `tenants` en plural. */
const acceptPayload: InvitationAcceptResponse = {
  access_token: "access-token",
  refresh_token: "refresh-token",
  token_type: "bearer",
  expires_in: 900,
  tenants: [
    { id: "tenant-9", name: "Servicios Demo", slug: "servicios-demo", role: "technician" },
  ],
  user: { id: "user-9", email: "tecnico@example.com", full_name: "Técnico Demo", status: "active" },
};

describe("api.publicInvitations", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", fetchMock);
    fetchMock.mockReset();
    setAccessToken(null);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("accepts a new user with credentials so the HttpOnly refresh cookie is stored", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(200, acceptPayload));

    const result = await api.publicInvitations.acceptNewUser("raw-token", {
      full_name: "Técnico Demo",
      password: "secreto-123",
    });

    const [url, init] = fetchMock.mock.calls[0] ?? [];
    expect(String(url)).toContain("/api/v1/public/invitations/raw-token/accept");
    expect(init?.method).toBe("POST");
    expect(init?.credentials).toBe("include");
    expect(new Headers(init?.headers).get("Content-Type")).toBe("application/json");
    expect(result.tenants.map((tenant) => tenant.id)).toEqual(["tenant-9"]);
    expect(result.tenants[0]?.role).toBe("technician");
    expect(result.access_token).toBe("access-token");
  });

  it("keeps the session flow with credentials and reads the same `tenants` contract", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse(200, acceptPayload));
    setAccessToken("existing-token");

    const result = await api.publicInvitations.acceptWithSession("raw-token");

    const init = fetchMock.mock.calls[0]?.[1];
    expect(init?.credentials).toBe("include");
    expect(new Headers(init?.headers).get("Authorization")).toBe("Bearer existing-token");
    expect(result.tenants[0]?.id).toBe("tenant-9");
  });

  it("keeps public reads and quote actions without cookies", async () => {
    fetchMock.mockResolvedValue(jsonResponse(200, {}));

    await api.publicInvitations.get("raw-token");
    await api.publicQuotes.get("quote-token");
    await api.publicQuotes.approve("quote-token");

    expect(fetchMock).toHaveBeenCalledTimes(3);
    for (const [, init] of fetchMock.mock.calls) {
      expect(init?.credentials).toBe("omit");
    }
  });
});
