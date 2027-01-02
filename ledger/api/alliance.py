# Standard Library
from decimal import Decimal
from http import HTTPStatus

# Third Party
from ninja import NinjaAPI, Query, Schema

# Django
from django.core.handlers.wsgi import WSGIRequest
from django.db.models import Q, Sum
from django.utils.translation import gettext as _

# Alliance Auth
from allianceauth.authentication.models import CharacterOwnership
from allianceauth.eveonline.models import EveAllianceInfo

# AA Ledger
from ledger.api.character import create_ledger_details
from ledger.api.helpers.core import (
    get_alliance_or_none,
    get_available_years,
)
from ledger.api.helpers.finance import build_finance, get_journal_breakdown
from ledger.api.schema import (
    BillboardSchema,
    DateFilter,
    EntitySchema,
    ErrorSchema,
    LedgerDetailsResponse,
    LedgerResponse,
    LedgerSchema,
    OwnerSchema,
    Section,
    UpdateStatusSchema,
)
from ledger.helpers.billboard import BillboardSystem, Breakdown
from ledger.helpers.eveonline import get_alliance_logo_url, get_corporation_logo_url
from ledger.models.corporationaudit import (
    CorporationOwner,
    CorporationWalletDivision,
    CorporationWalletJournalEntry,
)


class LedgerAllianceSchema(Schema):
    corporation: EntitySchema
    ledger: LedgerSchema
    update_status: UpdateStatusSchema | None = None


class AllianceLedgerResponse(LedgerResponse):
    """
    Schema for Alliance Ledger API Response

    Attributes:
        corporations (list[LedgerAllianceSchema]): A list of ledger entities associated with the alliance.
    """

    corporations: list[LedgerAllianceSchema]


class ApiEndpoints:
    tags = ["Alliance"]

    def __init__(self, api: NinjaAPI):
        @api.get(
            "alliance/{alliance_id}/ledger/",
            response={
                HTTPStatus.OK: AllianceLedgerResponse,
                HTTPStatus.FORBIDDEN: ErrorSchema,
                HTTPStatus.NOT_FOUND: ErrorSchema,
            },
            tags=self.tags,
            summary="Get the ledger of an alliance and its corporations",
        )
        def get_alliance_ledger(
            request: WSGIRequest, alliance_id: int, filters: Query[DateFilter]
        ):
            perms, owner = get_alliance_or_none(
                request=request, alliance_id=alliance_id
            )

            if owner is None:
                return HTTPStatus.NOT_FOUND, {
                    "error": _("Alliance not found in Ledger.")
                }

            if perms is False:
                return HTTPStatus.FORBIDDEN, {
                    "error": _("You do not have permission to view this alliance.")
                }

            user_corp_ids: set[int] = set()
            if request.user.is_authenticated:
                user_corp_ids = set(
                    CharacterOwnership.objects.filter(user=request.user).values_list(
                        "character__corporation_id", flat=True
                    )
                )

            corporation_ledger_list, billboard = self.generate_corporation_data(
                owner=owner, filters=filters, user_corp_ids=user_corp_ids
            )

            alliance_corps = CorporationOwner.objects.filter(
                eve_corporation__alliance__alliance_id=owner.alliance_id
            ).select_related("eve_corporation")
            issues = [
                corp.eve_corporation.corporation_name
                for corp in alliance_corps
                if corp.ledger_corporation_update_status.filter(
                    is_success=False
                ).exists()
            ]

            return AllianceLedgerResponse(
                owner=OwnerSchema(
                    character_id=owner.alliance_id,
                    character_name=owner.alliance_name,
                    icon=get_alliance_logo_url(
                        alliance_id=owner.alliance_id,
                        alliance_name=owner.alliance_name,
                    ),
                ),
                corporations=corporation_ledger_list,
                billboard=billboard,
                years=get_available_years(
                    CorporationWalletJournalEntry.objects.filter(
                        division__corporation__eve_corporation__alliance__alliance_id=owner.alliance_id
                    )
                ),
                has_errors=len(issues) > 0,
                issues=issues,
            )

    # pylint: disable=too-many-locals
    def generate_corporation_data(
        self,
        owner: EveAllianceInfo,
        filters: DateFilter,
        user_corp_ids: set[int] | None = None,
    ) -> tuple[list[LedgerAllianceSchema], BillboardSchema]:
        """
        Generate the ledger and billboard data for all corporations of the alliance.

        Args:
            owner (EveAllianceInfo): The alliance owner object.
            filters (DateFilter): The requested date range.
            user_corp_ids (set[int] | None): Corporation IDs of the requesting user.
        Returns:
            tuple[list[LedgerAllianceSchema], BillboardSchema]: Ledger rows and chart data.
        """
        corporations = CorporationOwner.objects.filter(
            eve_corporation__alliance__alliance_id=owner.alliance_id
        )
        corporation_ids = [corp.eve_corporation.corporation_id for corp in corporations]

        corporations_journal = filters.filter(
            CorporationWalletJournalEntry.objects.filter(
                division__corporation__in=corporations
            )
            # Exclude Zero Amount Entries
            .exclude(amount=Decimal("0.00"))
            # Exclude Internal Transfers
            .exclude(
                Q(first_party_id__in=corporation_ids)
                & Q(second_party_id__in=corporation_ids)
            )
        )

        alliance_ledger_list: list[LedgerAllianceSchema] = []
        breakdowns: dict[int, Breakdown] = {}
        for corporation in corporations:
            corporation_id = corporation.eve_corporation.corporation_id
            wallet_journal = filters.filter(
                CorporationWalletJournalEntry.objects.filter(
                    division__corporation=corporation
                )
                # Exclude Zero Amount Entries
                .exclude(amount=Decimal("0.00"))
                # Exclude Internal Transfers
                .exclude(first_party_id=corporation_id, second_party_id=corporation_id)
            )

            if not wallet_journal.exists():
                continue

            bounty = wallet_journal.aggregate_bounty()
            ess = wallet_journal.aggregate_ess()
            miscellaneous = wallet_journal.aggregate_miscellaneous()
            costs = wallet_journal.aggregate_costs()

            breakdowns[corporation_id] = get_journal_breakdown(wallet_journal)
            is_member = bool(user_corp_ids and corporation_id in user_corp_ids)
            alliance_ledger_list.append(
                LedgerAllianceSchema(
                    corporation=EntitySchema(
                        entity_id=corporation_id,
                        entity_name=corporation.eve_corporation.corporation_name,
                        icon=get_corporation_logo_url(
                            corporation_id=corporation_id,
                            corporation_name=corporation.eve_corporation.corporation_name,
                        ),
                        is_member=is_member,
                    ),
                    ledger=LedgerSchema(
                        bounty=bounty,
                        ess=ess,
                        miscellaneous=miscellaneous,
                        costs=costs,
                        total=sum([bounty, ess, miscellaneous, costs]),
                    ),
                    update_status=UpdateStatusSchema(status=corporation.get_status),
                )
            )

        balance = CorporationWalletDivision.objects.filter(
            corporation__in=corporations
        ).aggregate(total=Sum("balance"))["total"]
        return alliance_ledger_list, BillboardSchema(
            chord_chart=BillboardSystem().create_billboards(
                alliance_ledger_list, breakdowns
            ),
            finance=build_finance(
                journal=corporations_journal,
                filters=filters,
                balance=float(balance or 0),
            ),
        )


class DetailsApiEndpoints:
    tags = ["Alliance Details"]

    def __init__(self, api: NinjaAPI):
        @api.get(
            "alliance/{alliance_id}/details/",
            response={
                HTTPStatus.OK: LedgerDetailsResponse,
                HTTPStatus.FORBIDDEN: ErrorSchema,
                HTTPStatus.NOT_FOUND: ErrorSchema,
            },
            tags=self.tags,
            summary="Get the income and cost breakdown of an alliance entity",
        )
        def get_alliance_ledger_details(
            request: WSGIRequest,
            alliance_id: int,
            entity_id: int,
            filters: Query[DateFilter],
            section: Section = "summary",
        ):
            perms, owner = get_alliance_or_none(
                request=request, alliance_id=alliance_id
            )

            if owner is None:
                return HTTPStatus.NOT_FOUND, {
                    "error": _("Alliance not found in Ledger.")
                }

            if perms is False:
                return HTTPStatus.FORBIDDEN, {
                    "error": _("You do not have permission to view this alliance.")
                }

            if owner.alliance_id == entity_id:
                corporation_ids = list(
                    CorporationOwner.objects.filter(
                        eve_corporation__alliance__alliance_id=owner.alliance_id
                    ).values_list("eve_corporation__corporation_id", flat=True)
                )
                division_query = Q(
                    division__corporation__eve_corporation__alliance__alliance_id=owner.alliance_id
                )
                exclude_query = None
                if corporation_ids:
                    exclude_query = Q(first_party_id__in=corporation_ids) & Q(
                        second_party_id__in=corporation_ids
                    )
            else:
                exclude_query = Q(first_party_id=entity_id, second_party_id=entity_id)
                division_query = Q(
                    division__corporation__eve_corporation__corporation_id=entity_id
                )

            wallet_journal = filters.filter(
                CorporationWalletJournalEntry.objects.filter(division_query)
                # Exclude Zero Amount Entries
                .exclude(amount=Decimal("0.00"))
            )

            if exclude_query is not None:
                wallet_journal = wallet_journal.exclude(exclude_query)

            return create_ledger_details(
                journal=wallet_journal, filters=filters, section=section
            )
