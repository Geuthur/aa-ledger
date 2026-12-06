// AA Ledger
import type { BillboardData } from "@/Api/schema";

export interface ChartSeries {
  name: string;
  data: number[];
}

export interface ChartModel {
  categories: string[];
  series: ChartSeries[];
}

const asNumber = (value: unknown): number => (typeof value === "number" ? value : 0);

/**
 * Time based chart: one stacked column per date, one series per ledger category.
 * Rows look like `{date: "2026-10", Bounty: 100, ESS: 50}`.
 */
export function buildTimelineChart(billboard?: BillboardData | null): ChartModel {
  if (!billboard) return { categories: [], series: [] };

  const categories = billboard.series.map((row) => String(row.date ?? ""));
  const series = billboard.categories.map((category) => ({
    name: String(category.label ?? category.name),
    data: billboard.series.map((row) => asNumber(row[String(category.name)])),
  }));
  return { categories, series };
}

export type ChordKind = "income" | "costs" | "source";

export interface ChordModel {
  names: string[];
  // Per name: income category, cost category or source (character, corporation, ...).
  kinds: ChordKind[];
  matrix: number[][];
}

/**
 * Chord diagram input: a square matrix where `matrix[from][to]` is the flow value.
 * Rows look like `{from: "Pilot", to: "Bounty", value: 100, kind: "income"}`.
 * Income flows from its category to the source, costs flow from the source to their category.
 * Income categories come first, then the sources, then the cost categories.
 */
export function buildChordMatrix(billboard?: BillboardData | null): ChordModel {
  if (!billboard) return { names: [], kinds: [], matrix: [] };

  const rows = billboard.series.map((row) => ({
    source: String(row.from),
    category: String(row.to),
    value: asNumber(row.value),
    kind: row.kind === "costs" ? ("costs" as const) : ("income" as const),
  }));
  const unique = (values: string[]) => [...new Set(values)];
  const income = unique(rows.filter((row) => row.kind === "income").map((row) => row.category));
  const costs = unique(rows.filter((row) => row.kind === "costs").map((row) => row.category));
  const sources = unique(rows.map((row) => row.source));

  const names = [...income, ...sources, ...costs];
  const kinds: ChordKind[] = [
    ...income.map(() => "income" as const),
    ...sources.map(() => "source" as const),
    ...costs.map(() => "costs" as const),
  ];
  const matrix = names.map(() => names.map(() => 0));
  for (const row of rows) {
    const source = sources.indexOf(row.source) + income.length;
    if (row.kind === "income") matrix[income.indexOf(row.category)][source] += row.value;
    else matrix[source][income.length + sources.length + costs.indexOf(row.category)] += row.value;
  }
  return { names, kinds, matrix };
}
