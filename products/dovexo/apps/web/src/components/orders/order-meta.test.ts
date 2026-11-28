import { describe, expect, it } from "vitest";

import { availableTransitions, needsScheduleFromAgenda } from "@/components/orders/order-meta";

describe("availableTransitions", () => {
  it("hides the scheduled transition for a new order without an appointment", () => {
    expect(availableTransitions("new", { scheduledAt: null })).toEqual(["cancelled"]);
  });

  it("offers scheduled when the order already has an appointment", () => {
    expect(availableTransitions("new", { scheduledAt: "2026-11-28T13:00:00Z" })).toEqual([
      "scheduled",
      "cancelled",
    ]);
  });

  it("keeps the execution transition once an order is scheduled", () => {
    expect(availableTransitions("scheduled", { scheduledAt: null })).toEqual([
      "in_progress",
      "cancelled",
    ]);
  });

  it("does not expose scheduled to technicians", () => {
    expect(availableTransitions("new", { scheduledAt: null, isTechnician: true })).toEqual([]);
    expect(
      availableTransitions("scheduled", {
        scheduledAt: "2026-11-28T13:00:00Z",
        isTechnician: true,
      }),
    ).toEqual(["in_progress"]);
  });

  it("returns no transitions for finished or cancelled orders", () => {
    expect(availableTransitions("finished", { scheduledAt: null })).toEqual([]);
    expect(availableTransitions("cancelled", { scheduledAt: null })).toEqual([]);
  });

  it("returns no transitions for an unknown status", () => {
    expect(availableTransitions("unknown", { scheduledAt: "2026-11-28T13:00:00Z" })).toEqual([]);
  });
});

describe("needsScheduleFromAgenda", () => {
  it("shows the hint only for a new order without appointment to managers", () => {
    expect(needsScheduleFromAgenda("new", null, true)).toBe(true);
    expect(needsScheduleFromAgenda("new", "2026-11-28T13:00:00Z", true)).toBe(false);
    expect(needsScheduleFromAgenda("scheduled", null, true)).toBe(false);
    expect(needsScheduleFromAgenda("new", null, false)).toBe(false);
  });
});
