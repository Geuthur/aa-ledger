# Django
from django.utils import timezone

# AA Ledger
from ledger.api.corporation import LedgerEntitySchema
from ledger.api.schema import DateFilter, EntitySchema, LedgerSchema
from ledger.helpers.billboard import BillboardSystem
from ledger.models import CorporationWalletJournalEntry
from ledger.tests import AuthTestCase
from ledger.tests.testdata.factory import (
    CorporationJournalFactory,
    CorporationOwnerFactory,
    DivisionFactory,
)


class TestBillboardSystemCreateBillboards(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.audit = CorporationOwnerFactory(user=cls.user)
        cls.division = DivisionFactory(
            corporation=cls.audit,
            division_id=1,
            balance=1000000,
        )
        CorporationJournalFactory(
            division=cls.division,
            amount=1000,
            date=timezone.now().replace(
                year=2016, month=10, day=29, hour=0, minute=0, second=0, microsecond=0
            ),
            ref_type="player_donation",
        )
        cls.ledger_list = [
            LedgerEntitySchema(
                entity=EntitySchema(entity_id=12345, entity_name="Test Entity"),
                ledger=LedgerSchema(
                    bounty=1000, ess=500, miscellaneous=200, costs=300, total=1700
                ),
            )
        ]

    def test_create_billboards_should_return_xy_and_chord_charts(self):
        # Test Data
        filters = DateFilter(year=2016, month=10, day=29)
        journal = CorporationWalletJournalEntry.objects.filter(division=self.division)

        # Test Action
        xy_chart, chord_chart = BillboardSystem().create_billboards(
            filters=filters,
            wallet_journal=journal,
            ledger_list=self.ledger_list,
        )

        # Expected Result
        self.assertIsNotNone(xy_chart)
        self.assertIsNotNone(chord_chart)
        self.assertTrue(xy_chart["series"])
        self.assertTrue(chord_chart["series"])

    def test_create_billboards_should_return_none_without_ledger_data(self):
        # Test Data
        filters = DateFilter(year=2016, month=10, day=29)
        journal = CorporationWalletJournalEntry.objects.filter(division=self.division)

        # Test Action
        xy_chart, chord_chart = BillboardSystem().create_billboards(
            filters=filters,
            wallet_journal=journal,
            ledger_list=[],
        )

        # Expected Result
        self.assertIsNone(xy_chart)
        self.assertIsNone(chord_chart)

    def test_create_chord_billboard_should_mark_income_and_costs(self):
        # Test Action
        chord = BillboardSystem().create_chord_billboard(self.ledger_list)

        # Expected Result
        kinds = {str(row["to"]): row["kind"] for row in chord.series}
        self.assertEqual(
            kinds,
            {
                str(BillboardSystem.Categories.BOUNTY_CHART.label): "income",
                str(BillboardSystem.Categories.ESS_CHART.label): "income",
                str(BillboardSystem.Categories.MISCELLANEOUS_CHART.label): "income",
                str(BillboardSystem.Categories.COSTS_CHART.label): "costs",
            },
        )

    def test_chord_handle_overflow_should_keep_kind_for_others(self):
        # Test Data
        chord = BillboardSystem().create_chord_billboard(self.ledger_list)
        chord.series = [
            {"from": f"Pilot {i}", "to": "Costs", "value": i, "kind": "costs"}
            for i in range(30)
        ]

        # Test Action
        BillboardSystem().chord_handle_overflow(chord)

        # Expected Result
        others = [row for row in chord.series if row["from"] == "Others"]
        self.assertEqual(len(others), 1)
        self.assertEqual(others[0]["kind"], "costs")
