// Third Party
import { describe, expect, it } from "vitest";

// AA Ledger
import { MAX_SOURCES, buildChordMatrix, placeChordLabels } from "@/Utils/billboard";

describe("buildChordMatrix", () => {
  it("returns an empty matrix without data", () => {
    expect(buildChordMatrix(null)).toEqual({ names: [], kinds: [], matrix: [] });
  });

  it("puts income first, then the sources, then the costs and sums the flows", () => {
    // Test Data
    const billboard = {
      categories: [],
      series: [
        { from: "Alice", to: "Bounty", value: 10, kind: "income" },
        { from: "Alice", to: "Bounty", value: 5, kind: "income" },
        { from: "Bob", to: "Costs", value: 7, kind: "costs" },
        { from: "Bob", to: "ESS", value: 3, kind: "income" },
      ],
    };

    // Test Action
    const { names, kinds, matrix } = buildChordMatrix(billboard);

    // Expected Result
    expect(names).toEqual(["Bounty", "ESS", "Alice", "Bob", "Costs"]);
    expect(kinds).toEqual(["income", "income", "source", "source", "costs"]);
    expect(matrix[0][2]).toBe(15);
    expect(matrix[1][3]).toBe(3);
    expect(matrix[3][4]).toBe(7);
    expect(matrix[2][0]).toBe(0);
  });

  it("treats rows without a kind as income", () => {
    // Test Data
    const billboard = { categories: [], series: [{ from: "Alice", to: "Bounty", value: 10 }] };

    // Test Action
    const { names, kinds, matrix } = buildChordMatrix(billboard);

    // Expected Result
    expect(names).toEqual(["Bounty", "Alice"]);
    expect(kinds).toEqual(["income", "source"]);
    expect(matrix[0][1]).toBe(10);
  });

  it("sums small categories up as other and keeps a single one", () => {
    // Test Data
    const row = (to: string, value: number, kind: string) => ({ from: "Alice", to, value, kind });
    const billboard = {
      categories: [],
      series: [
        row("Goals", 1, "income"),
        row("Contract", 1, "income"),
        row("Market", 1000, "income"),
        row("Market", 1000, "costs"),
        row("Skills", 1, "costs"),
      ],
    };

    // Test Action
    const { names, matrix } = buildChordMatrix(billboard, "Rest");

    // Expected Result
    expect(names).toEqual(["Market", "Rest", "Alice", "Market", "Skills"]);
    expect(matrix[1][2]).toBe(2);
    expect(matrix[2][4]).toBe(1);
  });

  it("sums the smallest sources up as other", () => {
    // Test Data
    const series = Array.from({ length: MAX_SOURCES + 3 }, (_, i) => ({
      from: `Pilot ${i}`,
      to: "Bounty",
      value: i + 1,
      kind: "income",
    }));

    // Test Action
    const { names, matrix } = buildChordMatrix({ categories: [], series }, "Rest");

    // Expected Result
    expect(names).toHaveLength(1 + MAX_SOURCES + 1);
    expect(names.at(-1)).toBe("Rest");
    expect(matrix[0].at(-1)).toBe(1 + 2 + 3);
  });
});

describe("placeChordLabels", () => {
  it("keeps the labels of one side apart and inside the circle height", () => {
    // Test Data
    const angles = [0.1, 2.9, 2.95, 3, 3.05, 3.1, 4.7, 4.71, 4.72];

    // Test Action
    const labels = placeChordLabels(angles, 100, 15);

    // Expected Result
    for (const side of ["left", "right"]) {
      const ys = labels.filter((label) => label.side === side).map((label) => label.y).sort((a, b) => a - b);
      for (let i = 1; i < ys.length; i++) expect(ys[i] - ys[i - 1]).toBeGreaterThanOrEqual(15 - 1e-9);
      expect(ys.at(-1)).toBeLessThanOrEqual(100);
    }
  });
});
