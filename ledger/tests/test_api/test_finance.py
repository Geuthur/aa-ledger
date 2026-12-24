# Standard Library
from datetime import datetime
from http import HTTPStatus

# Django
from django.urls import reverse
from django.utils import timezone

# AA Ledger
from ledger.api.helpers.finance import get_periods
from ledger.api.schema import DateFilter
from ledger.tests import AuthTestCase
from ledger.tests.testdata.factory import (
    CharacterJournalFactory,
    CharacterOwnerFactory,
    CorporationJournalFactory,
    CorporationOwnerFactory,
    DivisionFactory,
    EveEntityFactory,
)
from ledger.tests.testdata.users import create_manage_user

DATE = timezone.make_aware(datetime(2026, 2, 15, 12, 30))


class TestGetPeriods(AuthTestCase):
    def test_should_split_a_year_into_months(self):
        # Test Action
        keys, _trunc, _format = get_periods(DateFilter(year=2026))

        # Expected Result
        self.assertEqual(len(keys), 12)
        self.assertEqual((keys[0], keys[-1]), ("2026-01", "2026-12"))

    def test_should_split_a_month_into_its_days(self):
        # Test Action
        keys, _trunc, _format = get_periods(DateFilter(year=2024, month=2))

        # Expected Result
        self.assertEqual(len(keys), 29)
        self.assertEqual(keys[-1], "2024-02-29")

    def test_should_split_a_day_into_hours(self):
        # Test Action
        keys, _trunc, _format = get_periods(DateFilter(year=2026, month=2, day=15))

        # Expected Result
        self.assertEqual(len(keys), 24)
        self.assertEqual(keys[12], "2026-02-15 12:00")


class TestCorporationLedgerFinance(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manage_user = create_manage_user()
        cls.owner = CorporationOwnerFactory(user=cls.manage_user)
        corporation_id = cls.owner.eve_corporation.corporation_id
        cls.corporation = EveEntityFactory(
            eve_id=corporation_id, name="Test Corporation", category="corporation"
        )
        cls.master = DivisionFactory(
            corporation=cls.owner, division_id=1, name="Master Wallet", balance=5000
        )
        cls.industry = DivisionFactory(
            corporation=cls.owner, division_id=2, name="", balance=1000
        )
        for division, amount, ref_type in (
            (cls.master, 1000, "bounty_prizes"),
            (cls.master, 300, "ess_escrow_transfer"),
            (cls.industry, -200, "manufacturing"),
            (cls.master, -50, "brokers_fee"),
        ):
            CorporationJournalFactory(
                division=division, amount=amount, ref_type=ref_type, date=DATE
            )
        # Transfer between the own divisions, counted neither as income nor as costs
        for division, amount in ((cls.master, -400), (cls.industry, 400)):
            CorporationJournalFactory(
                division=division,
                amount=amount,
                ref_type="corporation_account_withdrawal",
                first_party=cls.corporation,
                second_party=cls.corporation,
                date=DATE,
            )
        cls.url = f"{reverse('ledger:index')}api/corporation/{corporation_id}/ledger/"

    def _finance(self, **params) -> dict:
        self.client.force_login(self.manage_user)
        response = self.client.get(self.url, params)
        self.assertEqual(response.status_code, HTTPStatus.OK)
        return response.json()["billboard"]["finance"]

    def test_year_should_return_months_with_income_costs_and_net(self):
        # Test Action
        finance = self._finance(year=2026)

        # Expected Result
        self.assertEqual(len(finance["periods"]), 12)
        self.assertEqual(
            finance["periods"][1],
            {"period": "2026-02", "income": 1300, "costs": 250, "net": 1050},
        )
        self.assertEqual(finance["periods"][0]["income"], 0)
        self.assertEqual(
            (finance["income"], finance["costs"], finance["net"]), (1300, 250, 1050)
        )

    def test_month_should_return_days(self):
        # Test Action
        finance = self._finance(year=2026, month=2)

        # Expected Result
        self.assertEqual(len(finance["periods"]), 28)
        self.assertEqual(finance["periods"][14]["period"], "2026-02-15")
        self.assertEqual(finance["periods"][14]["income"], 1300)

    def test_should_group_by_category_in_choice_order(self):
        # Test Action
        finance = self._finance(year=2026)

        # Expected Result
        self.assertEqual(
            [
                (row["category"], row["income"], row["costs"])
                for row in finance["categories"]
            ],
            [
                ("BOUNTY", 1000, 0),
                ("ESS", 300, 0),
                ("MARKET", 0, 50),
                ("PRODUCTION", 0, 200),
            ],
        )
        self.assertEqual(finance["categories"][0]["label"], "Bounty")

    def test_should_list_divisions_with_balance_and_result(self):
        # Test Action
        finance = self._finance(year=2026)

        # Expected Result
        self.assertEqual(finance["balance"], 6000)
        self.assertEqual(
            [(row["name"], row["balance"], row["net"]) for row in finance["divisions"]],
            [("Master Wallet", 5000, 1250), ("2. Division", 1000, -200)],
        )

    def test_division_filter_should_keep_all_divisions_in_the_table(self):
        # Test Action
        finance = self._finance(year=2026, division_id=2)

        # Expected Result
        self.assertEqual((finance["income"], finance["costs"]), (0, 200))
        self.assertEqual(len(finance["divisions"]), 2)


class TestCharacterLedgerFinance(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.owner = CharacterOwnerFactory(user=cls.user, balance=2500)
        CharacterJournalFactory(
            character=cls.owner, amount=800, ref_type="bounty_prizes", date=DATE
        )
        CharacterJournalFactory(
            character=cls.owner, amount=-300, ref_type="skill_purchase", date=DATE
        )
        cls.url = (
            f"{reverse('ledger:index')}api/character/"
            f"{cls.owner.eve_character.character_id}/ledger/"
        )

    def test_should_return_finance_with_wallet_balance(self):
        # Test Data
        self.client.force_login(self.user)

        # Test Action
        response = self.client.get(self.url, {"year": 2026})

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.OK)
        finance = response.json()["billboard"]["finance"]
        self.assertEqual(finance["balance"], 2500)
        self.assertEqual((finance["income"], finance["costs"]), (800, 300))
        self.assertEqual(
            [row["category"] for row in finance["categories"]], ["BOUNTY", "SKILL"]
        )
        self.assertEqual(finance["divisions"], [])

    def test_should_return_no_balance_before_the_first_fetch(self):
        # Test Data
        self.owner.balance = None
        self.owner.save()
        self.client.force_login(self.user)

        # Test Action
        response = self.client.get(self.url, {"year": 2026})

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIsNone(response.json()["billboard"]["finance"]["balance"])
