# Standard Library
from http import HTTPStatus

# Django
from django.urls import reverse
from django.utils import timezone

# AA Ledger
from ledger.tests import AuthTestCase
from ledger.tests.testdata.factory import (
    CharacterJournalFactory,
    CharacterOwnerFactory,
    CorporationJournalFactory,
    CorporationOwnerFactory,
    DivisionFactory,
    UserMainFactory,
)
from ledger.tests.testdata.users import create_manage_user

DATE = {"year": 2016, "month": 10, "day": 29, "hour": 0, "minute": 0, "second": 0}


class TestCharacterLedgerApi(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user2 = UserMainFactory()
        cls.owner = CharacterOwnerFactory(user=cls.user)
        CharacterJournalFactory(
            character=cls.owner,
            amount=1000,
            date=timezone.now().replace(microsecond=0, **DATE),
            ref_type="bounty_prizes",
        )
        cls.url = (
            f"{reverse('ledger:index')}api/character/"
            f"{cls.owner.eve_character.character_id}/ledger/?year=2016&month=10&day=29"
        )

    def test_get_ledger_should_aggregate_directly_from_journal(self):
        # Test Data
        self.client.force_login(self.user)

        # Test Action
        response = self.client.get(self.url)

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.OK)
        data = response.json()
        self.assertEqual(len(data["characters"]), 1)
        self.assertEqual(data["characters"][0]["ledger"]["bounty"], 1000)

    def test_get_ledger_should_split_the_chart_by_category(self):
        # Test Data
        for ref_type, amount in (
            ("market_transaction", 500),
            ("market_transaction", -200),
            ("contract_price", 300),
            ("brokers_fee", -50),
        ):
            CharacterJournalFactory(
                character=self.owner,
                amount=amount,
                date=timezone.now().replace(microsecond=0, **DATE),
                ref_type=ref_type,
            )
        self.client.force_login(self.user)

        # Test Action
        data = self.client.get(self.url).json()

        # Expected Result
        rows = {
            (row["kind"], row["to"]): row["value"]
            for row in data["billboard"]["chord_chart"]["series"]
        }
        self.assertEqual(
            rows,
            {
                ("income", "Bounty"): 1000,
                ("income", "Market"): 500,
                ("income", "Contract"): 300,
                ("costs", "Market"): 250,
            },
        )
        ledger = data["characters"][0]["ledger"]
        self.assertEqual(ledger["miscellaneous"], 800)
        self.assertEqual(ledger["costs"], -250)

    def test_get_ledger_should_return_403_for_foreign_user(self):
        # Test Data
        self.client.force_login(self.user2)

        # Test Action
        response = self.client.get(self.url)

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.FORBIDDEN)

    def test_get_ledger_should_report_has_errors_when_update_status_failed(self):
        # Test Data
        self.client.force_login(self.user)
        # AA Ledger
        from ledger.tests.testdata.factory import CharacterUpdateStatusFactory

        CharacterUpdateStatusFactory(
            owner=self.owner,
            is_success=False,
            section="wallet_journal",
        )

        # Test Action
        response = self.client.get(self.url)

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.OK)
        data = response.json()
        self.assertTrue(data["has_errors"])
        self.assertIn(self.owner.eve_character.character_name, data["issues"])


class TestAllianceLedgerApi(AuthTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manage_user = create_manage_user()
        cls.audit = CorporationOwnerFactory(user=cls.manage_user)
        cls.division = DivisionFactory(corporation=cls.audit, balance=1000000)
        CorporationJournalFactory(
            division=cls.division,
            amount=1000,
            date=timezone.now().replace(microsecond=0, **DATE),
            ref_type="bounty_prizes",
        )
        cls.url = (
            f"{reverse('ledger:index')}api/alliance/"
            f"{cls.audit.eve_corporation.alliance.alliance_id}/ledger/?year=2016&month=10&day=29"
        )

    def test_get_ledger_should_aggregate_directly_from_journal(self):
        # Test Data
        self.client.force_login(self.manage_user)

        # Test Action
        response = self.client.get(self.url)

        # Expected Result
        self.assertEqual(response.status_code, HTTPStatus.OK)
        data = response.json()
        self.assertEqual(len(data["corporations"]), 1)
        self.assertEqual(data["corporations"][0]["ledger"]["bounty"], 1000)

    def test_get_ledger_should_split_the_chart_by_category(self):
        # Test Data
        for ref_type, amount in (
            ("market_transaction", 500),
            ("market_transaction", -200),
            ("contract_price", 300),
            ("brokers_fee", -50),
        ):
            CorporationJournalFactory(
                division=self.division,
                amount=amount,
                date=timezone.now().replace(microsecond=0, **DATE),
                ref_type=ref_type,
            )
        self.client.force_login(self.manage_user)

        # Test Action
        data = self.client.get(self.url).json()

        # Expected Result
        rows = {
            (row["kind"], row["to"]): row["value"]
            for row in data["billboard"]["chord_chart"]["series"]
        }
        self.assertEqual(
            rows,
            {
                ("income", "Bounty"): 1000,
                ("income", "Market"): 500,
                ("income", "Contract"): 300,
                ("costs", "Market"): 250,
            },
        )
        ledger = data["corporations"][0]["ledger"]
        self.assertEqual(ledger["miscellaneous"], 800)
        self.assertEqual(ledger["costs"], -250)
