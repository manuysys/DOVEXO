import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { InvitationAcceptance } from "@/components/team/invitation-acceptance";
import { api, type InvitationAcceptResponse, type PublicInvitation } from "@/lib/api";

const routerReplace = vi.hoisted(() => vi.fn());

const authState = vi.hoisted(() => ({
  user: null as { email: string } | null,
  adoptSession: vi.fn(),
  logout: vi.fn(),
}));

vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: routerReplace }),
}));

vi.mock("@/lib/auth", () => ({
  useAuth: () => ({
    user: authState.user,
    loading: false,
    adoptSession: authState.adoptSession,
    logout: authState.logout,
  }),
}));

vi.mock("@/lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api")>();
  return {
    ...actual,
    api: {
      ...actual.api,
      publicInvitations: {
        get: vi.fn(),
        acceptNewUser: vi.fn(),
        acceptWithSession: vi.fn(),
      },
    },
  };
});

const invitation: PublicInvitation = {
  tenant_name: "Servicios Demo",
  email_masked: "t*****@example.com",
  role: "technician",
  expires_at: "2026-12-31T12:00:00Z",
  status: "pending",
};

/** Respuesta real del backend: `MobileAuthResponse`, con `tenants` en plural. */
function acceptResponse(overrides: Partial<InvitationAcceptResponse> = {}) {
  return {
    access_token: "access-token",
    refresh_token: "refresh-token",
    token_type: "bearer",
    expires_in: 900,
    tenants: [
      { id: "tenant-9", name: "Servicios Demo", slug: "servicios-demo", role: "technician" },
    ],
    user: { id: "user-9", email: "tecnico@example.com", full_name: "Técnico Demo", status: "active" },
    ...overrides,
  } satisfies InvitationAcceptResponse;
}

function renderPage() {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <InvitationAcceptance token="raw-token" />
    </QueryClientProvider>,
  );
}

async function submitNewUserForm() {
  fireEvent.change(await screen.findByLabelText("Nombre y apellido"), {
    target: { value: "Técnico Demo" },
  });
  fireEvent.change(screen.getByLabelText("Contraseña"), {
    target: { value: "secreto-123" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Aceptar invitación" }));
}

describe("InvitationAcceptance", () => {
  beforeEach(() => {
    routerReplace.mockReset();
    authState.adoptSession.mockReset();
    authState.adoptSession.mockResolvedValue(undefined);
    authState.logout.mockReset();
    authState.user = null;
    vi.mocked(api.publicInvitations.get).mockReset();
    vi.mocked(api.publicInvitations.acceptNewUser).mockReset();
    vi.mocked(api.publicInvitations.acceptWithSession).mockReset();
    vi.mocked(api.publicInvitations.get).mockResolvedValue(invitation);
  });

  it("adopts the tenant from the `tenants` array and navigates with its role", async () => {
    vi.mocked(api.publicInvitations.acceptNewUser).mockResolvedValue(acceptResponse());
    renderPage();
    await submitNewUserForm();

    await waitFor(() =>
      expect(authState.adoptSession).toHaveBeenCalledWith("access-token", "tenant-9"),
    );
    expect(routerReplace).toHaveBeenCalledWith("/tech");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("navigates to the dashboard for office roles returned in `tenants`", async () => {
    vi.mocked(api.publicInvitations.acceptNewUser).mockResolvedValue(
      acceptResponse({
        tenants: [
          { id: "tenant-9", name: "Servicios Demo", slug: "servicios-demo", role: "dispatcher" },
        ],
      }),
    );
    renderPage();
    await submitNewUserForm();

    await waitFor(() => expect(routerReplace).toHaveBeenCalledWith("/dashboard"));
    expect(authState.adoptSession).toHaveBeenCalledWith("access-token", "tenant-9");
  });

  it("shows a clear error and does not start a session when the response has no tenant", async () => {
    vi.mocked(api.publicInvitations.acceptNewUser).mockResolvedValue(
      acceptResponse({ tenants: [] }),
    );
    renderPage();
    await submitNewUserForm();

    expect(await screen.findByRole("alert")).toHaveTextContent("no pudimos identificar tu empresa");
    expect(authState.adoptSession).not.toHaveBeenCalled();
    expect(routerReplace).not.toHaveBeenCalled();
  });

  it("keeps the logged-in flow using `acceptWithSession` and its `tenants`", async () => {
    authState.user = { email: "tecnico@example.com" };
    vi.mocked(api.publicInvitations.acceptWithSession).mockResolvedValue(
      acceptResponse({
        tenants: [
          { id: "tenant-9", name: "Servicios Demo", slug: "servicios-demo", role: "technician" },
        ],
      }),
    );
    renderPage();

    fireEvent.click(await screen.findByRole("button", { name: "Aceptar invitación" }));

    await waitFor(() =>
      expect(authState.adoptSession).toHaveBeenCalledWith("access-token", "tenant-9"),
    );
    expect(api.publicInvitations.acceptWithSession).toHaveBeenCalledWith("raw-token");
    expect(api.publicInvitations.acceptNewUser).not.toHaveBeenCalled();
    expect(routerReplace).toHaveBeenCalledWith("/tech");
  });

  it("reports a session error instead of navigating when adoptSession fails", async () => {
    authState.adoptSession.mockRejectedValue(new Error("me failed"));
    vi.mocked(api.publicInvitations.acceptNewUser).mockResolvedValue(acceptResponse());
    renderPage();
    await submitNewUserForm();

    expect(await screen.findByRole("alert")).toHaveTextContent("no pudimos iniciar tu sesión");
    expect(routerReplace).not.toHaveBeenCalled();
  });
});
