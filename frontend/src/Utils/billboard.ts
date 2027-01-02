// AA Ledger
import type { BillboardData } from "@/Api/schema";

const asNumber = (value: unknown): number => (typeof value === "number" ? value : 0);

export type ChordKind = "income" | "costs" | "source";

export interface ChordModel {
  names: string[];
  // Per name: income category, cost category or source (character, corporation, ...).
  kinds: ChordKind[];
  matrix: number[][];
}

/** Number of sources shown by name; the smallest ones beyond it become "Other". */
export const MAX_SOURCES = 8;
/** Categories below this share of their side (income or costs) become "Other". */
export const MIN_CATEGORY_SHARE = 0.02;

interface Flow {
  source: string;
  category: string;
  value: number;
  kind: "income" | "costs";
}

/** Sum of the flows per name, largest first. */
function totalsBy(flows: Flow[], name: (flow: Flow) => string): [string, number][] {
  const totals = new Map<string, number>();
  for (const flow of flows) totals.set(name(flow), (totals.get(name(flow)) ?? 0) + flow.value);
  return [...totals].sort((a, b) => b[1] - a[1]);
}

/**
 * Names of one group of nodes and the node index of every original name. The names in
 * `small` share one node "Other" at the end; a single small one keeps its name.
 */
function groupNames(names: string[], small: string[], otherLabel: string) {
  const merged = new Set(small.length > 1 ? small : []);
  const shown = names.filter((name) => !merged.has(name));
  const index = new Map(names.map((name) => [name, merged.has(name) ? shown.length : shown.indexOf(name)]));
  return { names: merged.size > 0 ? [...shown, otherLabel] : shown, index };
}

/**
 * Chord diagram input: a square matrix where `matrix[from][to]` is the flow value.
 * Rows look like `{from: "Pilot", to: "Bounty", value: 100, kind: "income"}`.
 * Income flows from its category to the source, costs flow from the source to their category.
 * Income categories come first, then the sources, then the cost categories, each largest first.
 * Small categories and sources are summed up as `otherLabel`.
 */
export function buildChordMatrix(billboard?: BillboardData | null, otherLabel = "Other"): ChordModel {
  if (!billboard) return { names: [], kinds: [], matrix: [] };

  const flows: Flow[] = billboard.series.map((row) => ({
    source: String(row.from),
    category: String(row.to),
    value: asNumber(row.value),
    kind: row.kind === "costs" ? "costs" : "income",
  }));
  const categories = (kind: Flow["kind"]) => {
    const totals = totalsBy(flows.filter((flow) => flow.kind === kind), (flow) => flow.category);
    const limit = totals.reduce((sum, [, value]) => sum + value, 0) * MIN_CATEGORY_SHARE;
    const small = totals.filter(([, value]) => value < limit).map(([name]) => name);
    return groupNames(totals.map(([name]) => name), small, otherLabel);
  };
  const income = categories("income");
  const costs = categories("costs");
  const sourceNames = totalsBy(flows, (flow) => flow.source).map(([name]) => name);
  const sources = groupNames(sourceNames, sourceNames.slice(MAX_SOURCES), otherLabel);

  const names = [...income.names, ...sources.names, ...costs.names];
  const kinds: ChordKind[] = [
    ...income.names.map(() => "income" as const),
    ...sources.names.map(() => "source" as const),
    ...costs.names.map(() => "costs" as const),
  ];
  const matrix = names.map(() => names.map(() => 0));
  for (const flow of flows) {
    const source = income.names.length + (sources.index.get(flow.source) ?? 0);
    if (flow.kind === "income") matrix[income.index.get(flow.category) ?? 0][source] += flow.value;
    else matrix[source][income.names.length + sources.names.length + (costs.index.get(flow.category) ?? 0)] += flow.value;
  }
  return { names, kinds, matrix };
}

export interface ChordLabel {
  index: number;
  x: number;
  y: number;
  side: "left" | "right";
}

/**
 * Horizontal labels around a circle, one per angle (clockwise from 12 o'clock). Labels on
 * the same side keep at least `lineHeight` between them, so that small nodes stay readable.
 */
export function placeChordLabels(angles: number[], radius: number, lineHeight: number): ChordLabel[] {
  const labels = angles.map((angle, index): ChordLabel => {
    const x = radius * Math.sin(angle);
    const y = -radius * Math.cos(angle);
    return { index, x, y, side: x >= 0 ? "right" : "left" };
  });
  for (const side of ["right", "left"] as const) {
    const column = labels.filter((label) => label.side === side).sort((a, b) => a.y - b.y);
    // Spread crowded labels evenly up and down: the mean of pushing all down and pushing all up.
    const down: number[] = [];
    const up: number[] = [];
    for (let i = 0; i < column.length; i++) down[i] = i ? Math.max(column[i].y, down[i - 1] + lineHeight) : column[i].y;
    for (let i = column.length - 1; i >= 0; i--)
      up[i] = i < column.length - 1 ? Math.min(column[i].y, up[i + 1] - lineHeight) : column[i].y;
    column.forEach((label, i) => {
      // Not above the circle, and below the previous label.
      label.y = Math.max((down[i] + up[i]) / 2, i ? column[i - 1].y + lineHeight : -radius);
    });
    // Labels below the circle move up again.
    for (let i = column.length - 1; i >= 0; i--) {
      const limit = i < column.length - 1 ? column[i + 1].y - lineHeight : radius;
      column[i].y = Math.min(column[i].y, limit);
    }
    for (const label of column) {
      // Follow the circle at the new height, never closer to the centre than before.
      const edge = Math.sqrt(Math.max(0, radius ** 2 - label.y ** 2));
      label.x = Math.max(Math.abs(label.x), edge) * (side === "right" ? 1 : -1);
    }
  }
  return labels;
}
