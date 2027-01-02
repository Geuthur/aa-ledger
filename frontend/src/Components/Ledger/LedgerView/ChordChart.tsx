// React
import { Fragment, useMemo, useState } from "react";
import type { ReactNode } from "react";

// Third Party
import { formatIsk, renderTooltip } from "aa-geuthur-react";
import { chordDirected, ribbonArrow } from "d3-chord";
import type { Chord, ChordGroup, ChordSubgroup, Chords } from "d3-chord";
import { schemeTableau10 } from "d3-scale-chromatic";
import { arc } from "d3-shape";
import { Eye, EyeOff, Info } from "lucide-react";
import { Button } from "react-bootstrap";
import { useTranslation } from "react-i18next";

// AA Ledger
import type { BillboardData } from "@/Api/schema";
import { useAnimationProgress, prefersReducedMotion } from "@/Hooks/useAnimationProgress";
import { useMediaQuery } from "@/Hooks/useMediaQuery";
import { buildChordMatrix, placeChordLabels } from "@/Utils/billboard";
import type { ChordKind } from "@/Utils/billboard";

// The circle keeps its size in both layouts. On a phone the drawing shrinks to half its
// size, so the labels are drawn larger there and get shortened earlier.
const WIDE_LAYOUT = { width: 720, height: 410, fontSize: 13, lineHeight: 16, maxLength: 24 };
const PHONE_LAYOUT = { width: 670, height: 430, fontSize: 22, lineHeight: 25, maxLength: 12 };
const OUTER_RADIUS = 170;
const INNER_RADIUS = OUTER_RADIUS - 10;
const HOVER_POP = 6;
const DIMMED = 0.08;
const BULLET_RADIUS = 5;
const BRACKET_GAP = 4;
const BRACKET_WIDTH = 4;
const LABEL_RADIUS = OUTER_RADIUS + BRACKET_GAP + BRACKET_WIDTH + 8;

const INCOME_COLORS = ["#2e7d32", "#43a047", "#81c784", "#558b2f", "#66bb6a", "#a5d6a7", "#9ccc65", "#388e3c"];
const COSTS_COLORS = ["#e05252", "#c62828", "#ef9a9a", "#d8643c", "#b83a5a", "#f07c6c", "#a93226", "#f4b6a6"];
const INCOME_COLOR = "#43a047";
const COSTS_COLOR = "#e05252";

type Active = { kind: "group"; index: number } | { kind: "ribbon"; key: string } | null;

const shorten = (name: string, maxLength: number) => (name.length > maxLength ? `${name.slice(0, maxLength - 1)}…` : name);

const ribbonKey = (chord: Chord) => `${chord.source.index}-${chord.target.index}`;

/** Income categories are green, cost categories red and sources keep the Tableau colours. */
function nodeColors(kinds: ChordKind[]): string[] {
  const seen: Record<ChordKind, number> = { income: 0, costs: 0, source: 0 };
  return kinds.map((kind) => {
    const index = seen[kind]++;
    if (kind === "income") return INCOME_COLORS[index % INCOME_COLORS.length];
    if (kind === "costs") return COSTS_COLORS[index % COSTS_COLORS.length];
    return schemeTableau10[index % schemeTableau10.length];
  });
}

// d3 measures angles clockwise from 12 o'clock.
const point = (angle: number, radius: number) =>
  [radius * Math.cos(angle - Math.PI / 2), radius * Math.sin(angle - Math.PI / 2)] as const;
const middle = (subgroup: ChordSubgroup) => (subgroup.startAngle + subgroup.endAngle) / 2;

/** Path a bullet follows from the source to the target of a flow, bending through the centre. */
function bulletPath(chord: Chord): string {
  const [sx, sy] = point(middle(chord.source), INNER_RADIUS - 2);
  const [tx, ty] = point(middle(chord.target), INNER_RADIUS - 2);
  return `M${sx},${sy} Q0,0 ${tx},${ty}`;
}

// Deterministic spread so that the bullets do not move in lockstep (2s to 3s per run).
const bulletDuration = (index: number) => 2 + ((index * 37) % 100) / 100;
const bulletOffset = (index: number) => ((index * 53) % 100) / 100;

interface ChordDiagramProps {
  names: string[];
  kinds: ChordKind[];
  // Colour per name, so that hiding a node does not recolour the others.
  colors: string[];
  chords: Chords;
  title?: string;
  summary?: ReactNode;
  onSelect: (index: number) => void;
}

/** Arcs grow, ribbons fade in, bullets flow along the links and hovering highlights the connected flows, like the former amCharts diagram. */
function ChordDiagram({ names, kinds, colors, chords, title, summary, onSelect }: ChordDiagramProps) {
  const layout = useMediaQuery("(max-width: 575.98px)") ? PHONE_LAYOUT : WIDE_LAYOUT;
  const progress = useAnimationProgress();
  const [active, setActive] = useState<Active>(null);
  const animateBullets = !prefersReducedMotion();

  const ribbon = ribbonArrow<Chord, ChordSubgroup>().radius(INNER_RADIUS - 2);
  // Without a canvas context the generator returns the SVG path string.
  const ribbonPath = (chord: Chord) => String(ribbon(chord));

  const arcPath = (group: ChordGroup) =>
    arc<{ startAngle: number; endAngle: number }>()
      .innerRadius(INNER_RADIUS)
      .outerRadius(OUTER_RADIUS + (active?.kind === "group" && active.index === group.index ? HOVER_POP : 0))({
        startAngle: group.startAngle,
        // The arc sweeps out from its start angle while the diagram appears.
        endAngle: group.startAngle + (group.endAngle - group.startAngle) * progress,
      }) ?? undefined;

  // A flow takes the colour of its category: green for income, red for costs.
  const flowColor = (chord: Chord) =>
    kinds[chord.source.index] === "source" ? colors[chord.target.index] : colors[chord.source.index];

  // Brackets outside the arcs mark the income side and the cost side.
  const brackets = (["income", "costs"] as const).flatMap((kind) => {
    const groups = chords.groups.filter((group) => kinds[group.index] === kind);
    if (groups.length === 0) return [];
    const startAngle = Math.min(...groups.map((group) => group.startAngle));
    const endAngle = Math.max(...groups.map((group) => group.endAngle));
    return [{ kind, startAngle, endAngle, color: kind === "income" ? INCOME_COLOR : COSTS_COLOR }];
  });
  const bracketPath = (startAngle: number, endAngle: number) =>
    arc<{ startAngle: number; endAngle: number }>()
      .innerRadius(OUTER_RADIUS + BRACKET_GAP)
      .outerRadius(OUTER_RADIUS + BRACKET_GAP + BRACKET_WIDTH)({
        startAngle,
        endAngle: startAngle + (endAngle - startAngle) * progress,
      }) ?? undefined;

  const labels = placeChordLabels(
    chords.groups.map((group) => (group.startAngle + group.endAngle) / 2),
    LABEL_RADIUS,
    layout.lineHeight,
  );

  const ribbonOpacity = (chord: Chord) => {
    if (active === null) return 0.7;
    if (active.kind === "ribbon") return active.key === ribbonKey(chord) ? 0.95 : DIMMED;
    return chord.source.index === active.index || chord.target.index === active.index
      ? 0.95
      : DIMMED;
  };

  const groupOpacity = (group: ChordGroup) => {
    if (active === null) return 1;
    if (active.kind === "group") {
      const connected = chords.some(
        (chord) =>
          (chord.source.index === active.index && chord.target.index === group.index) ||
          (chord.target.index === active.index && chord.source.index === group.index),
      );
      return group.index === active.index || connected ? 1 : DIMMED * 2;
    }
    const chord = chords.find((item) => ribbonKey(item) === active.key);
    return chord && (chord.source.index === group.index || chord.target.index === group.index)
      ? 1
      : DIMMED * 2;
  };

  return (
    <figure className="m-0">
      {title && <figcaption className="fw-bold text-center">{title}</figcaption>}
      {summary}
      <svg
        viewBox={`${-layout.width / 2} ${-layout.height / 2} ${layout.width} ${layout.height}`}
        role="img"
        aria-label={title}
        className="w-100 lg-chord-svg"
        onMouseLeave={() => setActive(null)}
      >
        <g>
          {chords.map((chord) => (
            <Fragment key={ribbonKey(chord)}>
              {renderTooltip(
                `${names[chord.source.index]} → ${names[chord.target.index]}: ${formatIsk(chord.source.value)}`,
                <path
                  d={ribbonPath(chord)}
                  fill={flowColor(chord)}
                  fillOpacity={ribbonOpacity(chord) * progress}
                  className="lg-chord-ribbon"
                  onMouseEnter={() => setActive({ kind: "ribbon", key: ribbonKey(chord) })}
                />,
              )}
            </Fragment>
          ))}
        </g>
        {animateBullets && (
          <g aria-hidden="true" pointerEvents="none">
            {chords.map((chord, index) => (
              <circle
                key={ribbonKey(chord)}
                data-testid="chord-bullet"
                r={BULLET_RADIUS}
                fill={flowColor(chord)}
                opacity={Math.min(1, ribbonOpacity(chord) / 0.7) * progress}
              >
                <animateMotion
                  path={bulletPath(chord)}
                  dur={`${bulletDuration(index)}s`}
                  begin={`-${bulletOffset(index) * bulletDuration(index)}s`}
                  repeatCount="indefinite"
                />
              </circle>
            ))}
          </g>
        )}
        <g aria-hidden="true" pointerEvents="none">
          {brackets.map((bracket) => (
            <path
              key={bracket.kind}
              d={bracketPath(bracket.startAngle, bracket.endAngle)}
              fill={bracket.color}
              data-testid={`chord-bracket-${bracket.kind}`}
            />
          ))}
        </g>
        {chords.groups.map((group) => {
          const label = labels[group.index];
          const direction = label.side === "right" ? 1 : -1;
          return (
            <g
              key={group.index}
              opacity={groupOpacity(group)}
              className="lg-chord-group"
              onMouseEnter={() => setActive({ kind: "group", index: group.index })}
              onClick={() => onSelect(group.index)}
            >
              {renderTooltip(
                `${names[group.index]}: ${formatIsk(group.value)}`,
                <path d={arcPath(group)} fill={colors[group.index]} />,
              )}
              <text
                x={label.x + direction * 6}
                y={label.y}
                textAnchor={direction === 1 ? "start" : "end"}
                dominantBaseline="middle"
                fontSize={layout.fontSize}
                fill="currentColor"
                fillOpacity={progress}
              >
                {shorten(names[group.index], layout.maxLength)}
              </text>
            </g>
          );
        })}
      </svg>
    </figure>
  );
}

export interface ChordChartProps {
  billboard?: BillboardData | null;
  title?: string;
}

/** Flow from sources (e.g. characters) to ledger categories. */
function ChordChart({ billboard, title }: ChordChartProps) {
  const { t } = useTranslation();
  const [hidden, setHidden] = useState<string[]>([]);
  // Nodes are identified by kind and name, a category may have income and costs.
  const [selected, setSelected] = useState<string | null>(null);

  const full = useMemo(() => buildChordMatrix(billboard, t("Other")), [billboard, t]);
  const keys = useMemo(() => full.names.map((name, index) => `${full.kinds[index]}:${name}`), [full]);
  const fullColors = useMemo(() => nodeColors(full.kinds), [full]);
  const totals = useMemo(() => {
    // Income leaves its category row, costs arrive in their category column.
    const sum = (values: number[]) => values.reduce((total, value) => total + value, 0);
    const income = sum(full.kinds.map((kind, index) => (kind === "income" ? sum(full.matrix[index]) : 0)));
    const costs = sum(full.kinds.map((kind, index) => (kind === "costs" ? sum(full.matrix.map((row) => row[index])) : 0)));
    return { income, costs, net: income - costs };
  }, [full]);
  const signature = `${keys.join("|")}:${full.matrix.flat().reduce((sum, value) => sum + value, 0)}`;

  const model = useMemo(() => {
    const visible = full.names.map((_, index) => index).filter((index) => !hidden.includes(keys[index]));
    const matrix = visible.map((row) => visible.map((column) => full.matrix[row][column]));
    if (!matrix.flat().some((value) => value > 0)) return null;

    return {
      keys: visible.map((index) => keys[index]),
      names: visible.map((index) => full.names[index]),
      kinds: visible.map((index) => full.kinds[index]),
      colors: visible.map((index) => fullColors[index]),
      chords: chordDirected().padAngle(0.04).sortSubgroups((a, b) => b - a)(matrix),
    };
  }, [full, fullColors, hidden, keys]);

  const details = useMemo(() => {
    const index = selected === null ? -1 : keys.indexOf(selected);
    if (index < 0) return null;

    const flows = [
      ...full.names.map((name, other) => ({ name, other, value: full.matrix[index][other], outgoing: true })),
      ...full.names.map((name, other) => ({ name, other, value: full.matrix[other][index], outgoing: false })),
    ]
      .filter((flow) => flow.value > 0)
      .sort((a, b) => b.value - a.value);
    const total = flows.reduce((sum, flow) => sum + flow.value, 0);
    return { index, flows, total };
  }, [full, keys, selected]);

  if (full.names.length === 0) return null;

  const toggleHidden = (key: string) =>
    setHidden((current) => (current.includes(key) ? current.filter((item) => item !== key) : [...current, key]));
  const toggleSelected = (key: string) => setSelected((current) => (current === key ? null : key));

  const renderChip = (index: number) => {
    const name = full.names[index];
    const key = keys[index];
    const isHidden = hidden.includes(key);
    const toggleLabel = isHidden ? t("Show {{name}}", { name }) : t("Hide {{name}}", { name });
    const detailsLabel = t("Details for {{name}}", { name });
    return (
      <span key={key} className="lg-chord-chip d-inline-flex align-items-center overflow-hidden" data-hidden={isHidden}>
        {renderTooltip(
          toggleLabel,
          <button
            type="button"
            className="lg-chord-toggle d-inline-flex align-items-center gap-2 px-2 py-1"
            aria-label={toggleLabel}
            aria-pressed={!isHidden}
            onClick={() => toggleHidden(key)}
          >
            <span className="lg-chord-dot d-inline-block flex-shrink-0 rounded-circle" style={{ background: fullColors[index] }} />
            <span>{name}</span>
            {isHidden ? <EyeOff size={12} /> : <Eye size={12} />}
          </button>,
        )}
        {renderTooltip(
          detailsLabel,
          <button
            type="button"
            className="lg-chord-toggle d-inline-flex align-items-center gap-2 px-2 py-1"
            aria-label={detailsLabel}
            aria-pressed={selected === key}
            onClick={() => toggleSelected(key)}
          >
            <Info size={12} />
          </button>,
        )}
      </span>
    );
  };

  const legendGroups = (
    [
      { kind: "income", label: t("Income"), color: INCOME_COLOR },
      { kind: "costs", label: t("Costs"), color: COSTS_COLOR },
      { kind: "source", label: "", color: undefined },
    ] as const
  ).map((group) => ({
    ...group,
    indices: full.kinds.flatMap((kind, index) => (kind === group.kind ? [index] : [])),
  }));

  const summary = (
    <div className="lg-chord-totals d-flex flex-wrap justify-content-center gap-3 small fw-bold mb-1">
      <span style={{ color: INCOME_COLOR }}>
        {t("Income")} + {formatIsk(totals.income)}
      </span>
      <span style={{ color: COSTS_COLOR }}>
        {t("Costs")} − {formatIsk(totals.costs)}
      </span>
      <span>
        {t("Net")} {formatIsk(totals.net)}
      </span>
    </div>
  );

  return (
    <>
      {model ? (
        // A new signature remounts the diagram and plays the animation again.
        <ChordDiagram
          key={signature}
          names={model.names}
          kinds={model.kinds}
          colors={model.colors}
          chords={model.chords}
          title={title}
          summary={summary}
          onSelect={(index) => toggleSelected(model.keys[index])}
        />
      ) : (
        <p className="text-center text-muted my-5">{t("No flows to display")}</p>
      )}

      <div className="mt-3 d-flex flex-column gap-2">
        {legendGroups.map((group) =>
          group.indices.length > 0 ? (
            <div key={group.kind} className="d-flex flex-wrap align-items-center gap-2">
              {group.label && (
                <span className="lg-chord-group-label small fw-bold" style={{ color: group.color }}>
                  {group.label}
                </span>
              )}
              {group.indices.map(renderChip)}
            </div>
          ) : null,
        )}
        {hidden.length > 0 && (
          <div>
            <Button variant="secondary" size="sm" onClick={() => setHidden([])}>
              {t("Show All")}
            </Button>
          </div>
        )}
      </div>

      {details && (
        <div className="lg-chord-details mt-3 px-3 py-2 small rounded" role="region" aria-label={t("Details for {{name}}", { name: full.names[details.index] })}>
          <div className="d-flex justify-content-between align-items-center mb-2">
            <strong>{full.names[details.index]}</strong>
            <span>{formatIsk(details.total)}</span>
          </div>
          <ul className="list-unstyled m-0">
            {details.flows.map((flow) => (
              <li key={`${flow.outgoing}-${flow.other}`} className="d-flex align-items-center gap-2 py-1">
                <span className="lg-chord-dot d-inline-block flex-shrink-0 rounded-circle" style={{ background: fullColors[flow.other] }} />
                <span className="flex-grow-1">
                  {flow.outgoing ? `→ ${flow.name}` : `← ${flow.name}`}
                </span>
                <span>{formatIsk(flow.value)}</span>
                <span className="text-muted text-end lg-chord-share">
                  {((flow.value / details.total) * 100).toFixed(1)}%
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </>
  );
}

export default ChordChart;
