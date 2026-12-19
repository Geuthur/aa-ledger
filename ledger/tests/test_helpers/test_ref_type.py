# Standard Library
import json

# Django
from django.test import SimpleTestCase

# AA Ledger
from ledger.helpers.ref_type import JournalRefType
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
