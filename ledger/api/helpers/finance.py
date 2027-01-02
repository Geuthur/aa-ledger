"""Finance data of a ledger from its wallet journal."""

# Standard Library
import calendar
from collections.abc import Iterable

# Django
from django.db.models import Q, QuerySet, Sum
from django.db.models.functions import TruncDay, TruncHour, TruncMonth
from django.utils import timezone
from django.utils.translation import gettext as _

# AA Ledger
from ledger.api.schema import (
    DateFilter,
    FinanceCategorySchema,
    FinanceDivisionSchema,
    FinancePeriodSchema,
    FinanceSchema,
)
from ledger.helpers.billboard import Breakdown, build_breakdown
from ledger.helpers.ref_type import RefTypeManager


def get_periods(filters: DateFilter) -> tuple[list[str], type, str]:
    """Return the period keys of the date range, the trunc function and the key format.

    A year is split into months, a month into days and a day into hours.
    """
    if filters.day is not None:
        prefix = f"{filters.year}-{filters.month:02d}-{filters.day:02d}"
        keys = [f"{prefix} {hour:02d}:00" for hour in range(24)]
        return keys, TruncHour, "%Y-%m-%d %H:00"
    if filters.month is not None:
        days = calendar.monthrange(filters.year, filters.month)[1]
        prefix = f"{filters.year}-{filters.month:02d}"
        keys = [f"{prefix}-{day:02d}" for day in range(1, days + 1)]
        return keys, TruncDay, "%Y-%m-%d"
    keys = [f"{filters.year}-{month:02d}" for month in range(1, 13)]
    return keys, TruncMonth, "%Y-%m"


def _income_and_costs() -> dict:
    return {
        "income": Sum("amount", filter=Q(amount__gt=0)),
        "costs": Sum("amount", filter=Q(amount__lt=0)),
    }


def get_journal_breakdown(journal: QuerySet) -> Breakdown:
    """Miscellaneous income and costs of a journal by ref type category."""
    rows = journal.order_by().values("ref_type").annotate(**_income_and_costs())
    return build_breakdown(
        (row["ref_type"], row[kind] or 0)
        for row in rows
        for kind in ("income", "costs")
    )


def get_finance_periods(
    journal: QuerySet, filters: DateFilter
) -> list[FinancePeriodSchema]:
    """Income, costs and result per month, day or hour of the date range."""
    keys, trunc, key_format = get_periods(filters)
    rows = {
        timezone.localtime(row["period"]).strftime(key_format): row
        for row in journal.order_by()
        .annotate(period=trunc("date"))
        .values("period")
        .annotate(**_income_and_costs())
    }
    result = []
    for key in keys:
        row = rows.get(key, {})
        income = float(row.get("income") or 0)
        costs = abs(float(row.get("costs") or 0))
        result.append(
            FinancePeriodSchema(
                period=key, income=income, costs=costs, net=income - costs
            )
        )
    return result


def get_finance_categories(journal: QuerySet) -> list[FinanceCategorySchema]:
    """Income and costs per ref type category, in the order of the categories."""
    category_of = {
        ref_type: category
        for category, ref_types in RefTypeManager.get_all_categories().items()
        for ref_type in ref_types
    }
    undefined = str(RefTypeManager.CategoryChoice.UNDEFINED)
    totals: dict[str, dict[str, float]] = {}
    for row in journal.order_by().values("ref_type").annotate(**_income_and_costs()):
        category = category_of.get(row["ref_type"], undefined)
        total = totals.setdefault(category, {"income": 0.0, "costs": 0.0})
        total["income"] += float(row["income"] or 0)
        total["costs"] += abs(float(row["costs"] or 0))

    return [
        FinanceCategorySchema(
            category=choice.value, label=str(choice.label), **totals[choice.value]
        )
        for choice in RefTypeManager.CategoryChoice
        if choice.value in totals
    ]


def get_finance_divisions(
    divisions: Iterable, journal: QuerySet
) -> list[FinanceDivisionSchema]:
    """Balance of each wallet division and its result in the journal."""
    net = {
        row["division"]: float(row["net"] or 0)
        for row in journal.order_by().values("division").annotate(net=Sum("amount"))
    }
    return [
        FinanceDivisionSchema(
            division_id=division.division_id,
            name=division.name or f"{division.division_id}. {_('Division')}",
            balance=float(division.balance),
            net=net.get(division.pk, 0.0),
        )
        for division in divisions
    ]


def build_finance(
    journal: QuerySet,
    filters: DateFilter,
    balance: float | None = None,
    divisions: list[FinanceDivisionSchema] | None = None,
) -> FinanceSchema:
    """Build the finance data of a ledger from its filtered wallet journal.

    The journal must already leave out internal transfers (between alts or
    between the divisions of a corporation), they would count the same ISK
    as income and as costs.
    """
    periods = get_finance_periods(journal, filters)
    income = sum(period.income for period in periods)
    costs = sum(period.costs for period in periods)
    return FinanceSchema(
        income=income,
        costs=costs,
        net=income - costs,
        balance=balance,
        periods=periods,
        categories=get_finance_categories(journal),
        divisions=divisions or [],
    )
