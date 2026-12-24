// Third Party
import { describe, expect, it } from "vitest";

// AA Ledger
import { formatAmount, formatShare, periodLabel } from "@/Utils/finance";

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

describe("formatShare", () => {
  it.each([
    [0, 0, "0%"],
    [0, 100, "0%"],
    [0.001, 100, "<0.01%"],
    [0.161, 100, "0.16%"],
    [1.4, 100, "1%"],
    [88.2, 100, "88%"],
    [100, 100, "100%"],
  ])("formats %d of %d as %s", (part, total, expected) => {
    expect(formatShare(part, total, "en")).toBe(expected);
  });

  it("uses the decimal separator of the language", () => {
    expect(formatShare(0.161, 100, "de")).toBe("0,16%");
  });
});
