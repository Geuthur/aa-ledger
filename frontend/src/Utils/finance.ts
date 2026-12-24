// Third Party
import { formatCompactNumber } from "aa-geuthur-react";

/**
 * Short label of a finance period in the user's language: "YYYY-MM" becomes the
 * month ("Dec"), "YYYY-MM-DD" the day ("15") and "YYYY-MM-DD HH:00" the hour ("12:00").
 */
export function periodLabel(period: string, language: string): string {
  if (period.length > 10) return period.slice(11);
  if (period.length > 7) return String(Number(period.slice(8, 10)));
  return new Date(`${period}-01T00:00:00Z`).toLocaleDateString(language, { month: "short", timeZone: "UTC" });
}

/**
 * Share of a total in percent. Whole numbers from 1 %, below that up to two decimals,
 * so that a small amount does not show up as "0%".
 */
export function formatShare(part: number, total: number, language: string): string {
  const share = total > 0 ? (part / total) * 100 : 0;
  if (share > 0 && share < 0.01) return `<${(0.01).toLocaleString(language)}%`;
  return `${share.toLocaleString(language, { maximumFractionDigits: share < 1 ? 2 : 0 })}%`;
}

/** Compact ISK amount, also for negative values (e.g. "-1.2B ISK"). */
export function formatAmount(value: number, withUnit = true): string {
  const unit = withUnit ? "ISK" : undefined;
  return value < 0 ? `-${formatCompactNumber(-value, unit)}` : formatCompactNumber(value, unit);
}
