# Standard Library
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from decimal import Decimal
from typing import Any

# Django
from django.db.models import TextChoices
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _

# AA Ledger
from ledger.helpers.ref_type import RefTypeManager

# Income (positive) and costs (negative) per ref type category.
Breakdown = dict[str, dict[str, Decimal]]


@dataclass
class BillboardData:
    categories: list[dict]
    series: list[dict[str, Any]]

    def serialize_decimals(self, obj):
        if isinstance(obj, dict):  # Recursively serialize dicts
            return {k: self.serialize_decimals(v) for k, v in obj.items()}
        if isinstance(obj, list):  # Serialize lists of dicts
            return [self.serialize_decimals(i) for i in obj]
        if isinstance(obj, Decimal):  # Convert Decimal to float for JSON serialization
            return float(obj)
        if isinstance(obj, Promise):  # Handle lazy translation objects
            return str(obj)
        return obj

    def asdict(self) -> dict:
        """Return this object as dict."""
        serialized_data = self.serialize_decimals(asdict(self))
        return serialized_data


def build_breakdown(amounts: Iterable[tuple[str, Decimal]]) -> Breakdown:
    """
    Split miscellaneous income and costs by ref type category.

    Bounty and ESS are left out, they have their own totals in the ledger.

    Args:
        amounts (Iterable[tuple[str, Decimal]]): Ref type and amount of the journal entries.
    Returns:
        Breakdown: Sums per `RefTypeManager.CategoryChoice` value for `income` and `costs`.
    """
    category_of = {
        ref_type: category
        for category, ref_types in RefTypeManager.get_all_categories().items()
        for ref_type in ref_types
    }
    breakdown: Breakdown = {"income": {}, "costs": {}}
    for ref_type, amount in amounts:
        category = category_of.get(ref_type)
        if not amount or category in (None, "BOUNTY", "ESS"):
            continue
        sums = breakdown["income" if amount > 0 else "costs"]
        sums[category] = sums.get(category, Decimal(0)) + amount
    return breakdown


class BillboardSystem:
    """BillboardSystem class to process billboard data."""

    class Categories(TextChoices):
        """Translation Helper"""

        BOUNTY = "Bounty", _("Bounty")
        ESS = "ESS", _("ESS")
        MINING = "Mining", _("Mining")
        MISCELLANEOUS = "Miscellaneous", _("Miscellaneous")
        COSTS = "Costs", _("Costs")
        UNKNOWN = "Unknown", _("Unknown")

    def create_chord_billboard(
        self, ledger_list: list, breakdowns: Mapping[int, Breakdown]
    ) -> BillboardData:
        """
        Create chord billboard data from a list of ledger schemas.

        Args:
            ledger_list (list): List of ledger schemas (Character, Entity, Alliance).
            breakdowns (Mapping[int, Breakdown]): Miscellaneous income and costs by
                category, keyed by the ID of the character, entity or corporation.
        Returns:
            BillboardData: One row per source and category with an amount.
        """
        billboard = BillboardData(categories=[], series=[])

        for row in ledger_list:
            # Determine ledger type by presence of identifying attributes
            if hasattr(row, "character"):
                source_id, name = (
                    row.character.character_id,
                    row.character.character_name,
                )
            elif hasattr(row, "entity"):
                source_id, name = row.entity.entity_id, row.entity.entity_name
            else:
                source_id = row.corporation.entity_id
                name = row.corporation.entity_name

            breakdown = breakdowns.get(source_id, {"income": {}, "costs": {}})
            flows = [
                # Only character ledgers have mining values
                ("income", self.Categories.MINING, getattr(row.ledger, "mining", 0)),
                ("income", self.Categories.BOUNTY, row.ledger.bounty),
                ("income", self.Categories.ESS, row.ledger.ess),
                *(
                    (kind, RefTypeManager.CategoryChoice(category), amount)
                    for kind in ("income", "costs")
                    for category, amount in breakdown[kind].items()
                ),
            ]
            billboard.series.extend(
                {
                    "from": name,
                    "to": category.label,
                    "value": abs(amount),
                    "kind": kind,
                }
                for kind, category, amount in flows
                if amount
            )

        return billboard

    def create_billboards(
        self, ledger_list: list, breakdowns: Mapping[int, Breakdown]
    ) -> dict | None:
        """
        Build the chord billboard from the ledger rows.

        Args:
            ledger_list (list): The ledger schemas used for the chord billboard.
            breakdowns (Mapping[int, Breakdown]): See `create_chord_billboard`.

        Returns:
            dict | None: The chord billboard, or None if there is no data.
        """
        chord_billboard = self.create_chord_billboard(ledger_list, breakdowns)
        if not chord_billboard.series:
            return None
        return chord_billboard.asdict()
