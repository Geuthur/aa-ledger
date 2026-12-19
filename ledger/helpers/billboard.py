# Standard Library
from collections import defaultdict
from dataclasses import asdict, dataclass
from decimal import Decimal
from typing import Any

# Django
from django.db.models import TextChoices
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _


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

        BOUNTY_CHART = "Bounty Chart", _("Bounty")
        ESS_CHART = "ESS Chart", _("ESS")
        MINING_CHART = "Mining Chart", _("Mining")
        MISCELLANEOUS_CHART = "Miscellaneous Chart", _("Miscellaneous")
        COSTS_CHART = "Costs Chart", _("Costs")

    # pylint: disable=too-many-branches,no-member
    def create_chord_billboard(self, ledger_list) -> BillboardData | None:
        """
        Create chord billboard data from a list of ledger schemas.

        Args:
            ledger_list (list): List of ledger schemas (Character, Entity, Alliance).
        Returns:
            BillboardData | None: The generated chord billboard data or None if no data.
        """
        billboard = BillboardData(
            categories=[],
            series=[],
        )

        if len(ledger_list) == 0:
            return None

        for ledger in ledger_list:
            # Determine ledger type by presence of identifying attributes
            if hasattr(ledger, "character"):
                name = ledger.character.character_name
            elif hasattr(ledger, "entity"):
                name = ledger.entity.entity_name
            elif hasattr(ledger, "corporation"):
                name = ledger.corporation.entity_name
            else:
                name = "Unknown"

            bounty = ledger.ledger.bounty
            ess = ledger.ledger.ess
            miscellaneous = ledger.ledger.miscellaneous
            costs = ledger.ledger.costs

            # Only character ledgers have mining values
            if hasattr(ledger, "character") and hasattr(ledger, "ledger"):
                mining = getattr(ledger.ledger, "mining", 0)
                if mining != 0:
                    data = {
                        "from": name,
                        "to": self.Categories.MINING_CHART.label,
                        "value": abs(mining),
                        "kind": "income",
                    }

                    billboard.series.append(data)

            if bounty != 0:
                data = {
                    "from": name,
                    "to": self.Categories.BOUNTY_CHART.label,
                    "value": abs(bounty),
                    "kind": "income",
                }

                billboard.series.append(data)
            if ess != 0:
                data = {
                    "from": name,
                    "to": self.Categories.ESS_CHART.label,
                    "value": abs(ess),
                    "kind": "income",
                }

                billboard.series.append(data)
            if miscellaneous != 0:
                data = {
                    "from": name,
                    "to": self.Categories.MISCELLANEOUS_CHART.label,
                    "value": abs(miscellaneous),
                    "kind": "income",
                }

                billboard.series.append(data)
            if costs != 0:
                data = {
                    "from": name,
                    "to": self.Categories.COSTS_CHART.label,
                    "value": abs(costs),
                    "kind": "costs",
                }

                billboard.series.append(data)

        # Handle overflow
        if len(billboard.series) > 25:
            self.chord_handle_overflow(billboard)
        return billboard

    def chord_handle_overflow(self, chord_billboard: BillboardData):
        """
        Handle overflow in the chord billboard data by grouping lesser entries into 'Others'.

        Args:
            chord_billboard (BillboardData): The chord billboard data to be processed.

        Returns:
            BillboardData: The updated chord billboard data with overflow handled.
        """
        if chord_billboard is None:
            return chord_billboard

        # Group by 'to' category
        grouped = defaultdict(list)
        for entry in chord_billboard.series:
            grouped[entry["to"]].append(entry)

        new_series = []
        for to_category, entries in grouped.items():
            # Sort each group by value descending
            sorted_entries = sorted(entries, key=lambda x: x["value"], reverse=True)
            if len(sorted_entries) > 25:
                # Keep top 30, sum the rest as 'Others'
                top_entries = sorted_entries[:25]
                others_value = sum(e["value"] for e in sorted_entries[25:])
                top_entries.append(
                    {
                        "from": "Others",
                        "to": to_category,
                        "value": others_value,
                        "kind": sorted_entries[0]["kind"],
                    }
                )
                new_series.extend(top_entries)
            else:
                new_series.extend(sorted_entries)

        # Sort the final series by value descending for display
        chord_billboard.series = sorted(
            new_series, key=lambda x: x["value"], reverse=True
        )
        return chord_billboard

    def create_billboards(self, ledger_list: list) -> dict | None:
        """
        Build the chord billboard from the ledger rows.

        Args:
            ledger_list (list): The ledger schemas used for the chord billboard.

        Returns:
            dict | None: The chord billboard, or None if there is no data.
        """
        chord_billboard = self.create_chord_billboard(ledger_list)
        if not chord_billboard or not chord_billboard.series:
            return None
        return chord_billboard.asdict()
