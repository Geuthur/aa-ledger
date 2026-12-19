// Third Party
import { describe, expect, it } from "vitest";

// AA Ledger
import { formatAmount, periodLabel } from "@/Utils/finance";

describe("periodLabel", () => {
  it("shows the month of a year view", () => {
    expect(periodLabel("2026-02", "en")).toBe("Feb");
  });

  it("shows the day of a month view", () => {
    expect(periodLabel("2026-02-05", "en")).toBe("5");
  });

  it("shows the hour of a day view", () => {
    expect(periodLabel("2026-02-05 13:00", "en")).toBe("13:00");
  });
});

describe("formatAmount", () => {
  it("keeps the sign of negative amounts", () => {
    expect(formatAmount(-1500)).toMatch(/^-/);
    expect(formatAmount(1500)).not.toMatch(/^-/);
  });
});
