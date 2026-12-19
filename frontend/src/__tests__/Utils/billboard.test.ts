// Third Party
import { describe, expect, it } from "vitest";

// AA Ledger
import { buildChordMatrix } from "@/Utils/billboard";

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
});
