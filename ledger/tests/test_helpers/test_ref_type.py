# Standard Library
import json

# Django
from django.test import SimpleTestCase

# AA Ledger
from ledger.helpers.ref_type import JournalRefType, RefTypeManager
from ledger.providers import spec_file

JOURNAL_SCHEMAS = (
    "CharactersCharacterIdWalletJournalGet",
    "CorporationsCorporationIdWalletsDivisionJournalGet",
)


def _esi_ref_types(schema_name: str) -> set[str]:
    """Return the `ref_type` enum of a wallet journal schema of the ESI spec."""
    with open(spec_file, encoding="utf-8") as file:
        spec = json.load(file)
    schema = spec["components"]["schemas"][schema_name]
    return set(schema["items"]["properties"]["ref_type"]["enum"])


class TestJournalRefType(SimpleTestCase):
    def test_should_know_every_ref_type_of_the_esi_spec(self):
        """Every ref type of both wallet journals in the ESI spec is in JournalRefType."""
        known = {ref_type.name.lower() for ref_type in JournalRefType}

        for schema_name in JOURNAL_SCHEMAS:
            with self.subTest(schema=schema_name):
                self.assertEqual(_esi_ref_types(schema_name) - known, set())

    def test_should_only_contain_ref_types_of_the_esi_spec(self):
        """JournalRefType holds no ref type that ESI does not send."""
        known = {ref_type.name.lower() for ref_type in JournalRefType}

        for schema_name in JOURNAL_SCHEMAS:
            with self.subTest(schema=schema_name):
                self.assertEqual(known - _esi_ref_types(schema_name), set())


class TestRefTypeManager(SimpleTestCase):
    def test_every_ref_type_should_have_exactly_one_category(self):
        """No ref type is left undefined or counted in two categories."""
        categories = RefTypeManager.get_all_categories()
        assigned = [
            ref_type for ref_types in categories.values() for ref_type in ref_types
        ]

        self.assertNotIn(RefTypeManager.CategoryChoice.UNDEFINED.value, categories)
        self.assertEqual(len(assigned), len(set(assigned)))
        self.assertEqual(
            set(assigned), {ref_type.name.lower() for ref_type in JournalRefType}
        )

    def test_every_category_choice_should_have_ref_types(self):
        """Each category of the choices, except UNDEFINED, holds ref types."""
        categories = RefTypeManager.get_all_categories()

        for category in RefTypeManager.CategoryChoice:
            if category == RefTypeManager.CategoryChoice.UNDEFINED:
                continue
            with self.subTest(category=category.value):
                self.assertTrue(categories.get(category.value))

    def test_ledger_ref_types_should_exclude_bounty_and_ess(self):
        """Bounty and ESS are summed on their own, not in costs or miscellaneous."""
        ledger_ref_types = RefTypeManager.ledger_ref_types()

        for ref_type in RefTypeManager.BOUNTY_PRIZES + RefTypeManager.ESS_TRANSFER:
            with self.subTest(ref_type=ref_type):
                self.assertNotIn(ref_type, ledger_ref_types)
        self.assertIn("player_trading", ledger_ref_types)
