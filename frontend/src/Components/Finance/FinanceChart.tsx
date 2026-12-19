// React
import { useMemo } from "react";

// Third Party
import { formatIsk } from "aa-geuthur-react";
import type { ApexOptions } from "apexcharts";
import Chart from "react-apexcharts";
import { useTranslation } from "react-i18next";

// AA Ledger
import type { FinanceSchema } from "@/Api/schema";
import { formatAmount, periodLabel } from "@/Utils/finance";

const FINANCE_COLORS = { income: "#3d8bfd", costs: "#e8833a", net: "#75d39c" };

export interface FinanceChartProps {
  finance: FinanceSchema;
}

/** Income and costs as columns and the result as line, per month, day or hour. */
function FinanceChart({ finance }: FinanceChartProps) {
  const { t, i18n } = useTranslation();
  const periods = finance.periods;

  const options = useMemo<ApexOptions>(
    () => ({
      chart: { type: "bar", toolbar: { show: false }, background: "transparent" },
      colors: [FINANCE_COLORS.income, FINANCE_COLORS.costs, FINANCE_COLORS.net],
      stroke: { width: [0, 0, 3], curve: "straight" },
      plotOptions: { bar: { columnWidth: "60%", borderRadius: 3 } },
      title: { text: t("Income vs costs") },
      xaxis: { categories: periods.map((p) => periodLabel(p.period, i18n.language)) },
      yaxis: { labels: { formatter: (value: number) => formatAmount(value, false) } },
      tooltip: { shared: true, intersect: false, y: { formatter: (value: number) => formatIsk(value) } },
      dataLabels: { enabled: false },
      legend: { position: "top", horizontalAlign: "right" },
      theme: { mode: "dark" },
    }),
    [periods, i18n.language, t],
  );

  const series = useMemo(
    () => [
      { name: t("Income"), type: "bar", data: periods.map((p) => p.income) },
      { name: t("Costs"), type: "bar", data: periods.map((p) => p.costs) },
      { name: t("Net"), type: "line", data: periods.map((p) => p.net) },
    ],
    [periods, t],
  );

  return <Chart options={options} series={series} type="line" height={380} />;
}

export default FinanceChart;
