import { describe, expect, it } from "vitest";

import { plans } from "@/lib/brand";

import { faqItems } from "./content";
import { formatCount } from "./pricing";

describe("FAQ de precios", () => {
  it("usa los precios oficiales del catálogo central", () => {
    const item = faqItems.find(
      (faq) => faq.question === "¿Cuánto cuesta y hay período de evaluación?",
    );
    expect(item).toBeDefined();
    if (!item) return;

    for (const plan of plans) {
      expect(item.answer).toContain(`$${formatCount(plan.priceArs)}`);
    }
  });
});
