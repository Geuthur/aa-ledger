"""
Seed and verify Ledger data across the Alliance Auth 5 -> 6 database upgrade.

Usage (from the repository root, DJANGO_SETTINGS_MODULE must be set):
    python .github/scripts/aa6_migration_check.py seed <snapshot.json>
    python .github/scripts/aa6_migration_check.py verify <snapshot.json>

``seed`` runs under Alliance Auth 5 after ``migrate``: it creates test data and
writes a snapshot of it. ``verify`` runs under Alliance Auth 6 after ``migrate``
and compares the data in the database against that snapshot. Records are keyed
by EVE IDs, not by database IDs, because Alliance Auth 6 switches the primary
key of EveCharacter, EveCorporationInfo and EveAllianceInfo to the EVE ID.

Seeded: CharacterOwner (OneToOne EveCharacter) with its wallet journal, mining
ledger, planets, planet details and update status, and CorporationOwner
(OneToOne EveCorporationInfo) with its wallet division, journal and update
status, plus the EveEntity parties of the journals.
Not seeded: EveMarketPrice (only references the SDE ItemType), UserSettings
(references User) and General (unmanaged).
"""

# Standard Library
import json
import os
import sys
from datetime import datetime, timezone
from decimal import Decimal

# The repository root holds the testauth settings package
sys.path.insert(0, os.getcwd())

# Django
import django  # noqa: E402

django.setup()

# AA Ledger
from ledger.models.characteraudit import (  # noqa: E402
    CharacterMiningLedger,
    CharacterOwner,
    CharacterUpdateStatus,
    CharacterWalletJournalEntry,
)
from ledger.models.corporationaudit import (  # noqa: E402
    CorporationOwner,
    CorporationUpdateStatus,
    CorporationWalletDivision,
    CorporationWalletJournalEntry,
)
from ledger.models.general import EveEntity  # noqa: E402
from ledger.models.planetary import (  # noqa: E402
    CharacterPlanet,
    CharacterPlanetDetails,
)

CHARACTERS = [
    # (character_id, character_name)
    (90000001, "Migration Pilot One"),
    (90000002, "Migration Pilot Two"),
]
CORPORATIONS = [
    # (corporation_id, corporation_name, alliance_id)
    (98000001, "Migration Corp One", 99000001),
    (98000002, "Migration Corp Two", 99000002),
]
DATE = datetime(2026, 1, 15, 12, 30, tzinfo=timezone.utc)


def _journal(entry) -> dict:
    return {
        "entry_id": entry.entry_id,
        "amount": str(entry.amount),
        "balance": str(entry.balance),
        "ref_type": entry.ref_type,
        "date": entry.date.isoformat(),
        "description": entry.description,
        "first_party": entry.first_party.eve_id,
        "second_party": entry.second_party.eve_id,
    }


def snapshot() -> dict:
    """Return the app data in the database, keyed by EVE IDs."""
    characters = []
    for owner in CharacterOwner.objects.select_related("eve_character").order_by(
        "eve_character__character_id"
    ):
        characters.append(
            {
                "character_id": owner.eve_character.character_id,
                "character_name": owner.eve_character.character_name,
                "owner_name": owner.character_name,
                "active": owner.active,
                "balance": str(owner.balance),
                "update_status": sorted(
                    owner.ledger_update_status.values_list("section", "is_success")
                ),
                "journal": [
                    _journal(entry)
                    for entry in CharacterWalletJournalEntry.objects.filter(
                        character=owner
                    )
                    .select_related("first_party", "second_party")
                    .order_by("entry_id")
                ],
                "mining": [
                    (entry.id, entry.type_id, entry.system_id, entry.quantity)
                    + (str(entry.price_per_unit), entry.date.isoformat())
                    for entry in CharacterMiningLedger.objects.filter(
                        character=owner
                    ).order_by("id")
                ],
                "planets": [
                    (
                        planet.name,
                        planet.eve_planet_id,
                        planet.upgrade_level,
                        planet.num_pins,
                    )
                    for planet in CharacterPlanet.objects.filter(
                        character=owner
                    ).order_by("eve_planet_id")
                ],
                "planet_details": [
                    (
                        detail.planet.eve_planet_id,
                        detail.links,
                        detail.pins,
                        detail.notification,
                    )
                    for detail in CharacterPlanetDetails.objects.filter(character=owner)
                    .select_related("planet")
                    .order_by("planet__eve_planet_id")
                ],
            }
        )

    corporations = []
    for owner in CorporationOwner.objects.select_related("eve_corporation").order_by(
        "eve_corporation__corporation_id"
    ):
        corporations.append(
            {
                "corporation_id": owner.eve_corporation.corporation_id,
                "corporation_name": owner.eve_corporation.corporation_name,
                "alliance_id": (
                    owner.eve_corporation.alliance.alliance_id
                    if owner.eve_corporation.alliance
                    else None
                ),
                "owner_name": owner.corporation_name,
                "active": owner.active,
                "update_status": sorted(
                    owner.ledger_corporation_update_status.values_list(
                        "section", "is_success"
                    )
                ),
                "divisions": [
                    {
                        "division_id": division.division_id,
                        "name": division.name,
                        "balance": str(division.balance),
                        "journal": [
                            _journal(entry)
                            for entry in CorporationWalletJournalEntry.objects.filter(
                                division=division
                            )
                            .select_related("first_party", "second_party")
                            .order_by("entry_id")
                        ],
                    }
                    for division in CorporationWalletDivision.objects.filter(
                        corporation=owner
                    ).order_by("division_id")
                ],
            }
        )

    entities = [
        (entity.eve_id, entity.category, entity.name)
        for entity in EveEntity.objects.order_by("eve_id")
    ]
    # JSON round trip, so tuples and lists compare equal
    return json.loads(
        json.dumps(
            {
                "characters": characters,
                "corporations": corporations,
                "entities": entities,
            }
        )
    )


def seed(path: str) -> None:
    """Create test data under Alliance Auth 5 and write the snapshot."""
    # Alliance Auth (External Libs)
    from evesde_factory.allianceauth import (
        EveAllianceInfoFactory,
        EveCharacterFactory,
        EveCorporationInfoFactory,
    )
    from evesde_factory.eve_sde import (
        ItemTypeFactory,
        PlanetFactory,
        SolarSystemFactory,
    )

    ore = ItemTypeFactory(id=1230, name="Migration Veldspar")
    system = SolarSystemFactory(id=30000142, name="Migration System")
    planet = PlanetFactory(
        id=40009077, name="Migration Planet", solar_system=system, item_type=ore
    )

    parties = [
        EveEntity.objects.create(eve_id=91000001, category="character", name="Payer"),
        EveEntity.objects.create(eve_id=91000002, category="corporation", name="Payee"),
    ]

    for index, (corporation_id, corporation_name, alliance_id) in enumerate(
        CORPORATIONS
    ):
        alliance = EveAllianceInfoFactory(
            alliance_id=alliance_id,
            alliance_name=f"Migration Alliance {index}",
            executor_corp_id=corporation_id,
        )
        corporation = EveCorporationInfoFactory(
            corporation_id=corporation_id,
            corporation_name=corporation_name,
            alliance=alliance,
        )
        owner = CorporationOwner.objects.create(
            eve_corporation=corporation,
            corporation_name=corporation_name,
            active=not index,
        )
        CorporationUpdateStatus.objects.create(
            owner=owner, section="wallet_division", is_success=True, error_message=""
        )
        division = CorporationWalletDivision.objects.create(
            corporation=owner,
            name=f"Division {index}",
            balance=Decimal("5000000.75"),
            division_id=index + 1,
        )
        CorporationWalletJournalEntry.objects.create(
            division=division,
            entry_id=7000 + index,
            amount=Decimal("-100000.00"),
            balance=Decimal("5000000.75"),
            ref_type="corporation_account_withdrawal",
            date=DATE,
            description=f"Withdrawal {index}",
            first_party=parties[1],
            second_party=parties[0],
        )

    for index, (character_id, character_name) in enumerate(CHARACTERS):
        character = EveCharacterFactory(
            character_id=character_id, character_name=character_name
        )
        owner = CharacterOwner.objects.create(
            eve_character=character,
            character_name=character_name,
            active=not index,
            balance=Decimal("1000000.50") + index,
        )
        CharacterUpdateStatus.objects.create(
            owner=owner, section="wallet_journal", is_success=True, error_message=""
        )
        CharacterWalletJournalEntry.objects.create(
            character=owner,
            entry_id=5000 + index,
            amount=Decimal("250000.25"),
            balance=Decimal("1000000.50") + index,
            ref_type="player_donation",
            date=DATE,
            description=f"Donation {index}",
            first_party=parties[0],
            second_party=parties[1],
        )
        CharacterMiningLedger.objects.create(
            id=f"{character_id}-{index}",
            character=owner,
            date=DATE,
            type=ore,
            system=system,
            quantity=1000 + index,
            price_per_unit=Decimal("12.34"),
        )
        char_planet = CharacterPlanet.objects.create(
            name=f"Planet {index}",
            eve_planet=planet,
            character=owner,
            upgrade_level=index + 1,
            num_pins=index + 5,
        )
        CharacterPlanetDetails.objects.create(
            planet=char_planet,
            character=owner,
            links=[{"source": 1, "destination": 2}],
            pins=[{"pin_id": index}],
            notification=bool(index),
        )

    data = snapshot()
    if len(data["characters"]) != len(CHARACTERS) or len(data["corporations"]) != len(
        CORPORATIONS
    ):
        sys.exit(f"Seed failed, unexpected snapshot: {data}")
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
    print(
        f"Seeded {len(CHARACTERS)} characters and {len(CORPORATIONS)} corporations, "
        f"snapshot written to {path}"
    )


def verify(path: str) -> None:
    """Compare the data under Alliance Auth 6 with the snapshot."""
    with open(path, encoding="utf-8") as file:
        expected = json.load(file)
    actual = snapshot()
    if actual != expected:
        print("Expected:", json.dumps(expected, indent=2))
        print("Actual:", json.dumps(actual, indent=2))
        sys.exit("Data changed during the Alliance Auth 6 migration")

    # Alliance Auth 6 uses the EVE ID as primary key of the eveonline models
    for character_id, _ in CHARACTERS:
        owner = CharacterOwner.objects.get(eve_character__character_id=character_id)
        if owner.eve_character.pk != character_id:
            sys.exit(
                f"EveCharacter {character_id} has pk {owner.eve_character.pk}, "
                "expected the EVE character ID"
            )
    for corporation_id, _, alliance_id in CORPORATIONS:
        owner = CorporationOwner.objects.get(
            eve_corporation__corporation_id=corporation_id
        )
        if owner.eve_corporation.pk != corporation_id:
            sys.exit(
                f"EveCorporationInfo {corporation_id} has pk "
                f"{owner.eve_corporation.pk}, expected the EVE corporation ID"
            )
        if owner.eve_corporation.alliance.pk != alliance_id:
            sys.exit(
                f"EveAllianceInfo {alliance_id} has pk "
                f"{owner.eve_corporation.alliance.pk}, expected the EVE alliance ID"
            )
    print(
        f"Verified {len(actual['characters'])} characters and "
        f"{len(actual['corporations'])} corporations, all data preserved"
    )


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("seed", "verify"):
        sys.exit(__doc__)
    {"seed": seed, "verify": verify}[sys.argv[1]](sys.argv[2])
