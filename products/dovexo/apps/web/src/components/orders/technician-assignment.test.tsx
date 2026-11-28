import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { TechnicianAssignment } from "@/components/orders/technician-assignment";
import type { Technician, WorkOrder } from "@/lib/api";

const technicians: Technician[] = [
  { id: "tech-1", full_name: "Lucía Fernández", email: "lucia@example.com" },
  { id: "tech-2", full_name: "Martín Rossi", email: "martin@example.com" },
];

function order(overrides: Partial<WorkOrder> = {}): WorkOrder {
  return {
    id: "order-1",
    tenant_id: "tenant-1",
    customer_id: "customer-1",
    service_request_id: null,
    code: "OT-0001",
    title: "Reparación de heladera",
    description: null,
    priority: "normal",
    commercial_status: "draft",
    operational_status: "new",
    payment_status: "pending",
    assigned_user_id: null,
    scheduled_at: null,
    started_at: null,
    finished_at: null,
    created_at: "2026-11-20T12:00:00Z",
    updated_at: "2026-11-20T12:00:00Z",
    ...overrides,
  };
}

function renderAssignment(target: WorkOrder) {
  const client = new QueryClient({ defaultOptions: { mutations: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <TechnicianAssignment tenantId="tenant-1" order={target} technicians={technicians} />
    </QueryClientProvider>,
  );
}

describe("TechnicianAssignment", () => {
  it("labels the empty option as unassigned when the order has no technician", () => {
    renderAssignment(order());

    expect(screen.getByRole("option", { name: "Sin técnico asignado" })).toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "Quitar asignación" })).not.toBeInTheDocument();
  });

  it("labels the empty option as a removal when the order already has a technician", () => {
    renderAssignment(order({ assigned_user_id: "tech-1" }));

    expect(screen.getByRole("option", { name: "Quitar asignación" })).toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "Sin técnico asignado" })).not.toBeInTheDocument();

    const select = screen.getByLabelText("Técnico") as HTMLSelectElement;
    expect(select.value).toBe("tech-1");
    expect(screen.getByRole("option", { name: "Lucía Fernández" })).toBeInTheDocument();
  });
});
