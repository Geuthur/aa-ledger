# Standard Library
from decimal import Decimal

# Django
from django.utils import timezone

# AA Ledger
from ledger.api.corporation import LedgerEntitySchema
from ledger.api.schema import DateFilter, EntitySchema, LedgerSchema
from ledger.helpers.billboard import BillboardSystem, build_breakdown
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
        cls.breakdowns = {
            12345: build_breakdown(
                [
                    ("bounty_prizes", Decimal(1000)),
                    ("ess_escrow_transfer", Decimal(500)),
                    ("market_transaction", Decimal(200)),
                    ("market_transaction", Decimal(-250)),
                    ("brokers_fee", Decimal(-50)),
                ]
            )
        }

    def test_create_billboards_should_return_chord_chart(self):
        # Test Action
        chord_chart = BillboardSystem().create_billboards(
            self.ledger_list, self.breakdowns
        )

        # Expected Result
        self.assertTrue(chord_chart["series"])

    def test_create_billboards_should_return_none_without_ledger_data(self):
        # Test Action
        chord_chart = BillboardSystem().create_billboards([], {})

        # Expected Result
        self.assertIsNone(chord_chart)

    def test_create_chord_billboard_should_split_income_and_costs_by_category(self):
        # Test Action
        chord = BillboardSystem().create_chord_billboard(
            self.ledger_list, self.breakdowns
        )

        # Expected Result
        rows = [(row["kind"], str(row["to"]), row["value"]) for row in chord.series]
        self.assertEqual(
            rows,
            [
                ("income", "Bounty", 1000),
                ("income", "ESS", 500),
                ("income", "Market", 200),
                ("costs", "Market", 300),
            ],
        )
