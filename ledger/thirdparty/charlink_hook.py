# Third Party
from charlink.app_imports.utils import AppImport, LoginImport

# Django
from django.db.models import Exists, OuterRef
from django.utils.translation import gettext_lazy as _

# Alliance Auth
from allianceauth.authentication.models import Permission, User
from allianceauth.eveonline.models import EveCharacter, EveCorporationInfo

# AA Ledger
from ledger.app_settings import LEDGER_APP_NAME
from ledger.models import CharacterOwner, CorporationOwner, General
from ledger.tasks import update_character, update_corporation

# The corporation import needs all of these permissions, like the view `add_corp`.
# Basic access is only granted by `basic_access`; `manage_access` does not include it.
_corp_perms = [
    "ledger.basic_access",
    "ledger.manage_access",
]


# pylint: disable=unused-argument, duplicate-code
def _add_character_charaudit(request, token):
    character = CharacterOwner.objects.update_or_create(
        eve_character=EveCharacter.objects.get_character_by_id(token.character_id),
        defaults={
            "character_name": token.character_name,
        },
    )[0]
    update_character.apply_async(
        args=[character.eve_id], kwargs={"force_refresh": True}, priority=6
    )


# pylint: disable=unused-argument, duplicate-code
def _add_character_corp(request, token):
    char = EveCharacter.objects.get_character_by_id(token.character_id)
    eve_corp, _ = EveCorporationInfo.objects.get_or_create(
        corporation_id=char.corporation_id,
        defaults={
            "member_count": 0,
            "corporation_ticker": char.corporation_ticker,
            "corporation_name": char.corporation_name,
        },
    )
    corp = CorporationOwner.objects.update_or_create(
        eve_corporation=eve_corp,
        defaults={
            "corporation_name": eve_corp.corporation_name,
        },
    )[0]
    update_corporation.apply_async(
        args=[corp.eve_id], kwargs={"force_refresh": True}, priority=6
    )


def _check_perms_corp(user: User):
    return all(user.has_perm(perm) for perm in _corp_perms)


def _is_character_added_charaudit(character: EveCharacter):
    return CharacterOwner.objects.filter(eve_character=character).exists()


def _is_character_added_corp(character: EveCharacter):
    return CorporationOwner.objects.filter(
        eve_corporation__corporation_id=character.corporation_id
    ).exists()


def _users_with_perms_charaudit():
    permission = Permission.objects.get(
        content_type__app_label="ledger",
        codename="basic_access",
    )
    # Use Alliance Auth's User model to get users with the permission, including those in groups and superusers (Fix Issue with Proxy Model)
    user_model = permission.user_set.model

    users_qs = (
        permission.user_set.all()
        | user_model.objects.filter(
            groups__in=list(permission.group_set.values_list("pk", flat=True))
        )
        | user_model.objects.select_related("profile").filter(
            profile__state__in=list(permission.state_set.values_list("pk", flat=True))
        )
        | user_model.objects.filter(is_superuser=True)
    )
    return users_qs.distinct()


def _users_with_perms_corp():
    permission = Permission.objects.get(
        content_type__app_label=_corp_perms[0].split(".", maxsplit=1)[0],
        codename=_corp_perms[0].split(".", maxsplit=1)[1],
    )
    # Use Alliance Auth's User model to get users with the permission, including those in groups and superusers (Fix Issue with Proxy Model)
    user_model = permission.user_set.model

    users_qs = (
        permission.user_set.all()
        | user_model.objects.filter(
            groups__in=list(permission.group_set.values_list("pk", flat=True))
        )
        | user_model.objects.select_related("profile").filter(
            profile__state__in=list(permission.state_set.values_list("pk", flat=True))
        )
        | user_model.objects.filter(is_superuser=True)
    )
    users = users_qs.distinct()

    for perm_str in _corp_perms[1:]:
        permission = Permission.objects.get(
            content_type__app_label=perm_str.split(".", maxsplit=1)[0],
            codename=perm_str.split(".", maxsplit=1)[1],
        )
        user_model = permission.user_set.model

        users_qs = (
            permission.user_set.all()
            | user_model.objects.filter(
                groups__in=list(permission.group_set.values_list("pk", flat=True))
            )
            | user_model.objects.select_related("profile").filter(
                profile__state__in=list(
                    permission.state_set.values_list("pk", flat=True)
                )
            )
            | user_model.objects.filter(is_superuser=True)
        )
        users = users.filter(pk__in=users_qs.values("pk"))
    return users


app_import = AppImport(
    "ledger",
    [
        LoginImport(
            app_label="ledger",
            unique_id="default",
            field_label=_("Character") + " " + LEDGER_APP_NAME,
            add_character=_add_character_charaudit,
            scopes=CharacterOwner.get_esi_scopes(),
            check_permissions=General.objects.has_basic_access,
            is_character_added=_is_character_added_charaudit,
            is_character_added_annotation=Exists(
                CharacterOwner.objects.filter(eve_character_id=OuterRef("pk"))
            ),
            get_users_with_perms=_users_with_perms_charaudit,
        ),
        LoginImport(
            app_label="ledger",
            unique_id="corpaudit",
            field_label=_("Corporation") + " " + LEDGER_APP_NAME,
            add_character=_add_character_corp,
            scopes=CorporationOwner.get_esi_scopes(),
            check_permissions=_check_perms_corp,
            is_character_added=_is_character_added_corp,
            is_character_added_annotation=Exists(
                CorporationOwner.objects.filter(
                    eve_corporation__corporation_id=OuterRef("corporation_id")
                )
            ),
            get_users_with_perms=_users_with_perms_corp,
            default_initial_selection=False,
        ),
    ],
)
