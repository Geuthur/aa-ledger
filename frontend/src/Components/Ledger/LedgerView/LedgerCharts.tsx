// Third Party
import { Card } from "react-bootstrap";
import { useTranslation } from "react-i18next";

// AA Ledger
import type { BillboardSchema } from "@/Api/schema";
import FinanceBreakdown from "@/Components/Finance/FinanceBreakdown";
import FinanceChart from "@/Components/Finance/FinanceChart";
import ChordChart from "@/Components/Ledger/LedgerView/ChordChart";

export interface LedgerChartsProps {
  billboard?: BillboardSchema;
}

function LedgerCharts({ billboard }: LedgerChartsProps) {
  const { t } = useTranslation();

  const finance = billboard?.finance;
  const hasChord = (billboard?.chord_chart?.series.length ?? 0) > 0;
  if (!finance && !hasChord) {
    return null;
  }

  const financeChart = finance && (
    <Card className="bg-dark border-secondary p-3 shadow-sm">
      <FinanceChart finance={finance} />
    </Card>
  );
  const chord = hasChord && (
    <Card className="bg-dark border-secondary p-3 shadow-sm h-100">
      <ChordChart billboard={billboard?.chord_chart} title={t("Distribution")} />
    </Card>
  );

  if (!finance) {
    return chord;
  }
  if (!hasChord) {
    return (
      <>
        {financeChart}
        <FinanceBreakdown finance={finance} />
      </>
    );
  }
  // Finance chart and breakdown on the left, the distribution next to them.
  return (
    <div className="row g-3">
      <div className="col-12 col-xl-6 d-flex flex-column gap-3">
        {financeChart}
        <FinanceBreakdown finance={finance} compact />
      </div>
      <div className="col-12 col-xl-6">{chord}</div>
    </div>
  );
}

export default LedgerCharts;
