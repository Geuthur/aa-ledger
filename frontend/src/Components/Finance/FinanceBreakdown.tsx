// Third Party
import { Card, Col, ProgressBar, Row, Table } from "react-bootstrap";
import { useTranslation } from "react-i18next";

// AA Ledger
import type { FinanceCategorySchema, FinanceSchema } from "@/Api/schema";
import { formatAmount, formatShare } from "@/Utils/finance";
import { amountClass } from "@/Utils/ledger";

export interface FinanceBreakdownProps {
  finance: FinanceSchema;
  /** Narrow layout next to another chart: categories side by side, the wallet below. */
  compact?: boolean;
}

/** Number of categories listed by name; the rest is summed up as "Other". */
const MAX_CATEGORIES = 6;

/** Categories of PvE income, shown as share of all income. */
const PVE_CATEGORIES = ["BOUNTY", "ESS", "INCURSION", "MISSION_REWARD"];

/**
 * Categories with an amount in the field, largest first. Beyond `MAX_CATEGORIES`
 * the smallest ones are summed up in one row "Other".
 */
function topCategories(
  rows: FinanceCategorySchema[],
  field: "income" | "costs",
  otherLabel: string,
): FinanceCategorySchema[] {
  const sorted = rows.filter((row) => row[field] > 0).sort((a, b) => b[field] - a[field]);
  if (sorted.length <= MAX_CATEGORIES) return sorted;
  const rest = sorted.slice(MAX_CATEGORIES - 1);
  const other = { category: "OTHER", label: otherLabel, income: 0, costs: 0 };
  other[field] = rest.reduce((sum, row) => sum + row[field], 0);
  return [...sorted.slice(0, MAX_CATEGORIES - 1), other];
}

interface CategoryBarsProps {
  title: string;
  rows: FinanceCategorySchema[];
  field: "income" | "costs";
  variant: string;
  emptyText: string;
  otherLabel: string;
}

function CategoryBars({ title, rows, field, variant, emptyText, otherLabel }: CategoryBarsProps) {
  const { i18n } = useTranslation();
  const total = rows.reduce((sum, row) => sum + row[field], 0);
  const sorted = topCategories(rows, field, otherLabel);

  return (
    <Card className="bg-dark border-secondary h-100 p-3 shadow-sm">
      <div className="d-flex justify-content-between mb-3">
        <h6 className="mb-0">{title}</h6>
        <span className="text-muted small">{formatAmount(total)}</span>
      </div>
      {sorted.length === 0 ? (
        <div className="text-muted small">{emptyText}</div>
      ) : (
        <div className="d-flex flex-column gap-2">
          {sorted.map((row) => {
            const share = total > 0 ? (row[field] / total) * 100 : 0;
            return (
              <div key={row.category}>
                <div className="d-flex justify-content-between gap-2 small mb-1">
                  <span>{row.label}</span>
                  <span className="text-muted text-nowrap">
                    {formatAmount(row[field])} · {formatShare(row[field], total, i18n.language)}
                  </span>
                </div>
                <ProgressBar now={share} variant={variant} style={{ height: 8 }} aria-label={row.label} />
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
}

function WalletCard({ finance }: FinanceBreakdownProps) {
  const { t, i18n } = useTranslation();
  const totalIncome = finance.categories.reduce((sum, c) => sum + c.income, 0);
  const pveIncome = finance.categories
    .filter((c) => PVE_CATEGORIES.includes(c.category))
    .reduce((sum, c) => sum + c.income, 0);

  return (
    <Card className="bg-dark border-secondary h-100 p-3 shadow-sm">
      <h6 className="mb-3">{t("Wallet")}</h6>
      <div className="d-flex flex-column gap-3">
        {finance.balance !== null && finance.balance !== undefined && (
          <div>
            <div className="text-muted small">{t("Wallet balance")}</div>
            <h4 className="fw-bold mb-0">{formatAmount(finance.balance)}</h4>
          </div>
        )}
        <div>
          <div className="text-muted small">{t("Net result")}</div>
          <h4 className={`fw-bold mb-0 ${amountClass(finance.net) || "text-light"}`}>{formatAmount(finance.net)}</h4>
        </div>
        <div>
          <div className="text-muted small">{t("PvE share")}</div>
          <h4 className="fw-bold mb-0">{formatShare(pveIncome, totalIncome, i18n.language)}</h4>
          <div className="text-muted small">{t("Bounty, ESS, incursions and missions of all income")}</div>
        </div>
      </div>
    </Card>
  );
}

function DivisionsCard({ finance }: FinanceBreakdownProps) {
  const { t } = useTranslation();
  const divisionsNet = finance.divisions.reduce((sum, d) => sum + d.net, 0);
  const total = finance.balance ?? finance.divisions.reduce((sum, d) => sum + d.balance, 0);

  return (
    <Card className="bg-dark border-secondary h-100 p-3 shadow-sm">
      <h6 className="mb-2">{t("Wallet divisions")}</h6>
      <Table variant="dark" size="sm" className="mb-0 align-middle">
        <thead>
          <tr>
            <th scope="col">{t("Division")}</th>
            <th scope="col" className="text-end">
              {t("Balance")}
            </th>
            <th scope="col" className="text-end">
              {t("Net")}
            </th>
          </tr>
        </thead>
        <tbody>
          {finance.divisions.map((division) => (
            <tr key={division.division_id}>
              <th scope="row" className="fw-normal">
                {division.name}
              </th>
              <td className="text-end">{formatAmount(division.balance)}</td>
              <td className={`text-end ${amountClass(division.net)}`}>{formatAmount(division.net)}</td>
            </tr>
          ))}
        </tbody>
        <tfoot>
          <tr>
            <th scope="row">{t("Total")}</th>
            <td className="text-end fw-bold">{formatAmount(total)}</td>
            <td className={`text-end fw-bold ${amountClass(divisionsNet)}`}>{formatAmount(divisionsNet)}</td>
          </tr>
        </tfoot>
      </Table>
    </Card>
  );
}

/** Income and costs by category, and the wallet (divisions of a corporation). */
function FinanceBreakdown({ finance, compact = false }: FinanceBreakdownProps) {
  const { t } = useTranslation();
  const categoryCol = compact ? { xs: 12, md: 6 } : { xs: 12, lg: 6, xl: 4 };
  const walletCol = compact ? { xs: 12 } : { xs: 12, xl: 4 };

  return (
    <Row className="g-3">
      <Col {...categoryCol}>
        <CategoryBars
          title={t("Income by category")}
          rows={finance.categories}
          field="income"
          variant="primary"
          emptyText={t("No income in this period.")}
          otherLabel={t("Other")}
        />
      </Col>
      <Col {...categoryCol}>
        <CategoryBars
          title={t("Costs by category")}
          rows={finance.categories}
          field="costs"
          variant="warning"
          emptyText={t("No costs in this period.")}
          otherLabel={t("Other")}
        />
      </Col>
      <Col {...walletCol}>
        {finance.divisions.length > 0 ? <DivisionsCard finance={finance} /> : <WalletCard finance={finance} />}
      </Col>
    </Row>
  );
}

export default FinanceBreakdown;
