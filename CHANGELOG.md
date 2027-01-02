# Changelog

## [In Development] - Unreleased

<!--
> [!NOTE]
>

> [!TIP]
>

> [!IMPORTANT]
>

> [!WARNING]
>

> [!CAUTION]
>

Section Order:

### Added
### Fixed
### Changed
### Removed
-->

<!-- Your changes go here -->

## [5.4.0] - 2027-01-02

### Fixed

- Development dependencies: `minimatch` 11.0.10 → 11.0.31 in both lockfiles (Dependabot alert GHSA-p9q2-3w37-w9wr, CPU DoS) and `js-yaml` 4.3.2 → 4.3.3; the app itself is not affected

### Changed

- Distribution chart shows the single categories (Market, Industry, Incursion, ...) instead of "Miscellaneous" and "Costs", with readable labels; small categories and sources are summed up as "Other"

## [5.3.3] - 2026-12-27

### Changed

- The translation scanner strips TypeScript with Vite; the unmaintained `i18next-scanner-typescript` is removed

## [5.3.2] - 2026-12-24

### Fixed

- Character Ledger: the wallet balance was always 0 ISK; it is now fetched from ESI with the wallet journal and left out until the first fetch
- Finance report: shares below 1 % are shown with decimals instead of 0 %

### Changed

- Finance report: the PvE share also counts incursions and missions
- [CHANGE] CI: pull requests test the required combinations and Python 3.14 (6 jobs instead of 17); all combinations, Alliance Auth 6 and the migration check run weekly, by hand and in release pull requests
- [CHANGE] Ruff replaces flake8, isort, black, pyupgrade, yesqa, black-disable-checker, pygrep-hooks and the pre-commit hooks `check-ast`, `debug-statements` and `check-builtin-literals`; `.flake8` and `.isort.cfg` move to `.ruff.toml`; pylint runs on all CPU cores (`--jobs=0`)

## [5.3.1] - 2026-12-20

### Changed

- Frontend: aa-geuthur-react 2.1.0, more contrast for small texts, tables can be sorted with the keyboard, button styles come from the package

## [5.3.0] - 2026-12-20

### Changed

- Frontend: aa-geuthur-react 2.0.1, the language files are revalidated on every page load, so new translations show up without a hard reload

## [5.2.0] - 2026-12-19

### Added

- Finance report in the Character, Corporation and Alliance Ledger: income vs costs per month, day or hour, income and costs by category, wallet balance and divisions

### Fixed

- Milestone and Project Discovery rewards and `contract_brokers_fee_corp` were listed as Undefined
- Weblate project slug in `.make/config.ini` is `allianceauth` (was `alliance-auth`), so `Report-Msgid-Bugs-To` in the translation files points to the right Weblate page

### Changed

- ESI compatibility date to `2026-11-19` and ref types updated to ESI (security taxes, achievement milestone and campaign objective rewards), wallet journals with `campaign_objective_isk_reward_tax` no longer fail validation
- Ref type categories: every ref type has a category, new categories Player Trading, Project Discovery, War, CONCORD & Fines, HyperNet & Duels, Store & Cosmetics

### Removed

- Chart "Income over time", replaced by the finance report

## [5.1.2] - 2026-12-13

### Fixed

- Charlink: adding a corporation or checking an added character failed with `FieldError` (wrong model field names)

## [5.1.1] - 2026-12-13

### Fixed

- Menu: users with access but without a main character no longer get an error page (500) on every page

## [5.1.0] - 2026-12-09

### Added

- CI: non-blocking job "AA Migration" upgrades a MariaDB database from Alliance Auth 5 to Alliance Auth 6 and checks that the data is kept (`.github/scripts/aa6-migration-check.sh`, app-specific `aa6_migration_check.py`)
- Test: the English translation template must not contain `_plural` keys or a plain key next to its `_one`/`_other` forms (Weblate reports them as duplicate strings)

### Fixed

- Security (dev only): `i18next-scanner` uses the app's i18next through `overrides` instead of its bundled i18next 23 (GHSA-6jcc-5g8w-32mx); new plural keys get `_one`/`_other` instead of `_plural`; minimatch 11.0.10 (GHSA-3924-r96c-gp9w)
- Log entries show the calling module again (e.g. `ledger.tasks`) instead of `ledger.providers` for every message: `AppLogger` names each entry after the module it comes from

### Changed

- `User` comes from Alliance Auth (`allianceauth.authentication.models`) instead of Django; migration `0012_usersettings_user_aa_proxy` points `UserSettings.user` to it (no database change)
- Requires Alliance Auth 5.5 or newer, django-eveonline-sde 2.0 or newer and Python 3.12 or newer
- README: new layout with feature table, screenshot grid, step-by-step installation, permission and settings tables and an update guide; `migrate` names the app (`migrate ledger`, `migrate eve_sde`); translation details moved to CONTRIBUTING.md
- Frontend: on screens from 1920px wide the page may use up to 1800px instead of 1280px, and the distribution chart may grow taller
- Distribution chart: income (Bounty, ESS, Mining, Miscellaneous) flows to the character and is green, costs flow away and are red; brackets, grouped legend and totals with net; the 🏦 symbol is removed from the category names
- Frontend: aa-geuthur-react 2.0.0
- CI: checks run only on pull requests and pushes to `master`, the PyPI build test workflow is removed; Python tests run on 3.12 to 3.14 and also against MySQL 9.7
- pre-commit and `tox.ini` target Python 3.12

## [5.0.0] - 2026-11-24

### Added

- Reusable frontend components `OwnerPortrait`, `HelpTooltip`, `FilterButtonGroup` and `LedgerNavButton`, replacing several inline copies.
- Frontend hooks per area (`Components/<Area>/Hooks`) that hold the queries and mutations of the Administration, Settings, Overview, Planetary and Ledger views, plus the shared hooks `useFeedback`, `useCooldown` and `useUserData`.
- Optional totals row in the ledger tables (character, corporation and alliance). It shows the same sums as the summary cards and is switched on with "Show totals row" above the table; the choice is stored in the browser. Off by default.
- Optional extra `tests-allianceauth-development` (test packages plus the Alliance Auth 6 pre-release) with separate test settings in `testauth/settings/development/` for the tox environment `allianceauth-development` and `make tox-tests-development`; a non-blocking CI job "AA Development" runs it on Python 3.13 and 3.14.
- Tests from the `aa-example` template: `TestIsRetryableEsiError` for `is_retryable_esi_error` and `ESI_RETRY_STATUS_CODES` in `ledger/tests/test_providers.py`, and `display_name` tests for the portrait and icon helpers in `ledger/tests/test_helpers/test_eveonline.py`.

### Fixed

- Settings showed every member the corporation (and its alliance) of their characters, including the update and delete buttons, issue count and "Update all". Only corporations the user added (token with corporation scopes) are shown now.
- ESI outages and limits did not retry the update tasks: `retry_task_on_esi_error` was missing and the `UpdateManager` turned every ESI error except `TokenError` into an update status. `ledger/providers.py` now has `retry_task_on_esi_error` and `is_retryable_esi_error()` (from the `aa-example` template), and `_handle_update_exception` raises the errors the tasks retry on (`ESIErrorLimitException`, `ESIBucketLimitException`, `HTTPServerError` 502/503/504, `RequestError`, `DownTimeError`). `execute_section` records them as a failed run of the section before raising, so the section shows the error and stays stale until the retry succeeds. `update_character`, `update_corporation` and the section tasks (`update_char_*`, `update_corp_*`) run inside `retry_task_on_esi_error`, as does the market price update in `update_all_characters` and `update_subset_characters` (both now `bind=True`). Other errors (e.g. HTTP 500 or 404) still end in the update status only.
- Security: `ledger/thirdparty/discord.py` follows the `aa-example` template again: a failed webhook notification no longer writes the webhook URL (which contains the token) to the log, also not through the exception texts of `requests` and Celery; after the last retry it ends with a warning instead of a failed task. A `ValueError` or `TypeError` of `dhooks_lite` (e.g. content over 2000 characters) is caught as well and not retried, because it is raised before any request is sent; `RequestException` and a rejected response are still retried. The webhook sender is still unused in this app.
- Tests no longer share the Redis cache with other processes: `testauth/settings/local.py` and `testauth/settings/development/local.py` give each test run its own random cache `KEY_PREFIX`, so ESI responses cached by a running testauth instance no longer replace the pook responses, and `TestGeneralApi` no longer calls `cache.clear()`, which ran `FLUSHDB` on the whole Redis database. Redis stays the cache backend because Alliance Auth needs `django_redis`.
- Planetary alarm notifications raised a `TypeError` on Django 6 because `check_planetary_alarms` called `format_html()` without arguments. The message holds only plain text (character and planet names), so it is now sent as is.
- The success messages of the force update actions in the admin (corporations and characters) were f-strings inside `_()` and could never be translated; they now use `_("… {count} …").format(count=count)`.
- React Query no longer retries 403, 404 and other 4xx answers three times, so the error shows at once instead of after about seven seconds: `Routing.tsx` uses `createQueryClient` of `aa-geuthur-react` (`^1.7.0`), which retries only network errors and 502/503/504.
- On phones narrower than 640 px the pages were wider than the screen because of the minimum width of the `aa-react container` of `aa-geuthur-react`. `Routing.tsx` sets `fluidOnSmallScreens` on `AuthBase` (`aa-geuthur-react` 1.2.0), so the container shrinks with the screen.
- Section header and owner type filter overflowing the container on small screens; the header now has a gap between its items and the filter buttons scroll horizontally.
- The pulsing menu and tab badges scaled up and down with their number. Only the glow around the badge pulses now.
- `make coverage` exited with 0 when tests failed. The reports are still created, and the target now exits with the status of the test run, or with the status of `coverage report` if the tests passed.
- Dev dependencies: `minimatch` raised to 11 (ReDoS, Dependabot) via `eslint` ^10.15.0 and `typescript-eslint` ^8.72.2 with an override for `@typescript-eslint/typescript-estree`; `zod` raised to 4.6.7 (GHSA-mrhx-c7xc-m3w5).

### Changed

> [!IMPORTANT]
>
> Basic access is only granted by `ledger.basic_access`; higher permissions (`advanced_access`, `manage_access`, the audit manager permissions) no longer include it. Users and groups that hold a higher permission without `basic_access` lose access to the API, to the pages for adding corporations and alliances and to the Charlink import for corporations. Give them `basic_access` before the update.

- Security: every URL of the API (all endpoints, root, schema and docs) answers 403 `{"error": "Permission Denied"}` without `basic_access`, through the `aa-example` building block `ledger/api/auth.py` (`basic_access_required`) around the API URLs in `urls.py`. Before, 18 of 28 endpoints (ledger, details, planets and overviews per character, corporation and alliance, `administration/owners/…`, `admin/update/`) only checked higher permissions or the visibility of the object. `add_corp` and `add_ally` need `basic_access` and `manage_access`, and all three registration views check the permissions before the SSO detour of `token_required`. The Charlink import for corporations needs both permissions as well (before: `manage_access` only). A new test walks all routes of the API. `GeneralManager.has_basic_access` is a static method now.
- Uniform error format of the API: every error response is `{"error": "<text>"}` and declared as `ErrorSchema`, and every endpoint lists the 403 of `basic_access_required` in its OpenAPI `response` (the four `…/overview/` endpoints were missing it). A new test checks all routes. The frontend shows the message of the API before its fixed text (`apiErrorMessage` of `aa-geuthur-react`, replacing the own `errorMessage` helper), so users see the reason for a failed request. The `basic_access` checks inside the endpoints are removed; they could no longer be reached since `basic_access_required` guards every URL.
- `General.Meta.permissions` is now the single place that defines the permissions (plain tuples with translatable texts instead of the `General.Permission` TextChoices). The `get_perm`, `has_perm` and `has_any_perm` wrappers are removed; permissions are checked directly with Django and the full string, e.g. `@permission_required("ledger.basic_access")` or `user.has_perm("ledger.basic_access")`. The permission checks of the API, the menu hook, the Charlink hook and the `visible_to` / `manage_to` querysets now go through `General.objects` (`GeneralManager`, no database query): `has_basic_access`, `has_advanced_access`, `has_manage_access`, `has_char_audit_access`, `has_char_audit_admin_access`, `has_corp_audit_access`, `has_corp_audit_admin_access`, plus `has_management_access`, `has_admin_management_access` and `has_delete_access` (moved from `General`). The querysets only filter rows. Django views keep `@permission_required("ledger.<codename>")`. The codenames are unchanged; the migration `0011_alter_general_permission_texts` only updates the model options. A new test compares every permission string used in the code and templates (`<app_label>.<codename>`) with `General.Meta.permissions`; no wrong app label or unknown codename was found.
- Compatibility with Alliance Auth 6 (works with Alliance Auth 5 as before): the migrations that depended on `eveonline` `0017_alliance_and_corp_names_are_not_unique` (removed in Alliance Auth 6) now depend on `eveonline` `0019_v5squash`, which exists in both versions and replaces `0001` to `0018`. The alts lookup in `get_alts_queryset` filters by the `EveCharacter` primary key instead of the `id` field, which no longer exists in Alliance Auth 6.
- Discord notifications moved from `ledger/helpers/discord.py` to `ledger/thirdparty/discord.py` and are now the building block of the `aa-example` template (embed colors in the module, webhook sender included but unused); behavior is unchanged. The Celery task name changes to `ledger.thirdparty.discord.send_user_notification`, so notification tasks still queued under the old name during the update are lost.
- The shared React base comes from the npm package [`aa-geuthur-react`](https://github.com/Geuthur/aa-geuthur-react), now `^1.8.0` (BaseTable stack, BaseModal, loaders, `BaseSectionHeader`, menu, `useMenu`, `useUserData`, `useCooldown`, `useFeedback`, `AuthBase`, `ErrorPage`, utils, `createApiClient`, `queryKeys`, styles, ESLint rule `import-headings`, and the owner settings building blocks `BaseOwnerSettingsSection`, `BaseOwnerCard`, `MissingOwnerCard`, `OwnerFilterBar`, `UnregisteredModal`, `OwnerPortrait`, `FilterButtonGroup` and `useUserSettings`). `Routing.tsx` wraps the app in `AaReactProvider`, `Main.tsx` initializes i18next with `initI18n`, `Styles/index.css` imports `aa-geuthur-react/styles.css` first and the design variables that match the package are removed. Visible changes on the settings page: the badge "Disabled" is readable in dark themes, owner cards with an error or token error pulse, and the cards of missing owners are darker. Menu links keep the query string of the current page when navigating.
- The `user/` endpoint follows the `UserData` type of `aa-geuthur-react`: `is_superuser` is now `is_admin` (still the superuser flag, which unlocks the global update tasks and the force refresh of the Administration); the unused fields `can_manage` and `has_advanced_access` are gone; the Administration hook and props are named `useIsAdmin` and `isAdmin` accordingly.
- Translations: the package `aa-geuthur-react` bundles its own translations and registers them through `AaReactProvider`, so `Main.tsx` lists only the namespace `translation` and the copies under `ledger/static/ledger/i18n/<lng>/aa-geuthur-react.json` are removed. Language files other than `en` hold only real translations as Weblate writes them; missing keys fall back to English, and `i18next-scanner` maintains only `frontend/i18n/en/translation.json`. Real translations from the unmerged Weblate branch `weblate-translation` were taken over, and `frontend/i18n/cs` and `frontend/i18n/sk` are new. Translate on Weblate as before.
- `i18next` 27 and `react-i18next` 18. If a plural form is missing or empty in a language file (Weblate writes empty forms for pl, ru, uk), `t()` now uses the `_other` form of the same language before falling back to English. In this app no text changes, because no language has a plural form that is missing or empty for an integer count.
- Node 26 (LTS) in the CI workflow and the pre-commit config, and updated npm packages (minor/patch, `jsdom` 31, `@testing-library/jest-dom` 8); `typescript` stays on its current major version.
- The stylelint pre-commit hook now checks the source CSS in `frontend/src/` (built bundles stay excluded); its findings are fixed without visual change (hex colors as equivalent `rgb()`, camelCase module classes renamed to kebab-case). `stylelint` 18 and `stylelint-config-standard` 41; the hook passes its own `NODE_PATH` as `--config-basedir`, because stylelint 18 no longer loads the config from global `node_modules`.
- Administration owner actions (inspect, update, delete) are now one icon-only `ButtonGroup` with tooltips per table row.
- The admin portraits of corporations and characters use the public `corporation_logo_url` and `character_portrait_url` of Alliance Auth instead of the private `_eve_entity_image_url`; the output is unchanged.
- `ledger/helpers/eveonline.py` follows the `aa-example` template: all five helpers take the new optional parameter `display_name` (default `False`, existing calls are unchanged) that renders the name next to the image when `as_html` is set. New tests cover the helpers.
- `ledger/models/helpers/update_manager.py` follows the `aa-example` template: `UpdateSectionResult`, `_NeedsUpdate` and `UpdateStatusBaseModel` moved there from `ledger/models/general.py`, and `CharacterUpdateSection` and `CorporationUpdateSection` now inherit the shared `UpdateSection` base class. `CharacterUpdateStatus` uses the `__str__` of `UpdateStatusBaseModel`. `get_status` stays on `CharacterOwner` and `CorporationOwner`, because the status annotation lives on the owner managers. No migration; the only visible change is the token error log line of `need_update`, which now names the owner instead of the status row.
- The `AppLogger` is created only once in `ledger/providers.py`. The 14 modules that log import it with `from ledger.providers import logger` instead of building their own; 12 modules that created a logger without using it no longer create one. Log records now carry the logger name `ledger.providers` instead of the module name; the `[Ledger]` prefix is unchanged.
- `ledger/managers/general_manager.py` renamed to `ledger/managers/general.py` (and its test module to `test_general.py`) to match the other apps; imports adjusted. No behavior change.
- ESLint enforces the import order React, third party, `@/`, styles (`// AA Ledger` group in `frontend/eslint.config.js`); `Main.tsx` keeps the global stylesheets first.
- Internal: The frontend API calls are split by area into `Api/calls/{overview,ledger,planetary,administration,settings}.ts`, each with its own query keys, replacing `Api/ApiCalls.ts` and `Api/query.ts`.
- Frontend inline styles and hard-coded colors replaced by Bootstrap 5 classes and CSS classes; relative imports replaced by `@/` imports and missing `index.ts` files added.
- The owner type filters of the Overview, Administration and Settings now share one component and show their counters as badges.
- Both menus now share the same query options (5 minutes stale time, one retry, no refetch on window focus).
- The portrait in the alts modal of the Administration is now 32 px instead of 28 px.
- Layout-only CSS of the tables, settings page, owner cards, loaders and chord chart replaced by Bootstrap 5 utility classes; the table footer is now stacked on wide screens as well.
- The clear buttons of the table filters share one `ClearButton` component.
- The `!important` flags of the button hover overrides were dropped.
- Test `UserMainFactory` now follows the `aa-evesde-factory` pattern: it sets `scopes__` and reads `obj._main_character_scopes`; pass `scopes=[...]` instead of `main_character__scopes=[...]`.
- Test base class `LedgerTestCase` replaced by `AuthTestCase` with the same layout as the other AA apps (request factory, `user`, `superuser`). Additional users and the view helpers moved into the test classes and `tests/testdata/`.

### Removed

- The unused API endpoints `character/overview/`, `planetary/overview/`, `corporation/overview/`, `alliance/overview/` and `administration/owners/{owner_type}/{owner_id}/inspect/` with their schemas and frontend calls; the overview page uses `overview/`.
- The legacy redirects of the routes `superuser/` and `admin/` to `administration/`; the menu and all links use `administration/`.
- The unused HTML helpers `bootstrap_icon`, `bootstrap_text_style_class` and `description` of `UpdateStatus`; the frontend renders the update status from the API itself.
- The copies of the shared modules of `aa-geuthur-react` and their tests: `Components/Base/{BaseTable,BaseModal,Loader,BaseHeader}`, `Menu/`, `Hooks/{useCooldown,useFeedback,useUserData}`, `Utils/{bootsTrap,eveOnline,format,general}`, `Pages/Base.tsx`, `Pages/404.tsx`, `Styles/table.css`, the CSS modules of the BaseTable, loaders and tooltips, `eslint-rules/` and the rules of `Styles/index.css` the package ships; `loadMenu` and `loadUserData` (now in the package); the dev dependency `openapi-typescript-helpers`.
- Active/Inactive status badge from the owner cards on the `OverviewPage`.
- Unused CSS classes, theme variables and keyframes (status indicator, link, `aa-bg-*` and others) and the unused `BaseModalQuery` component.
- The empty stub module `ledger/hooks.py` (only a docstring; the hooks live in `ledger/auth_hooks.py`).
- Unused German keys ("Fehler beim Laden", "Lädt…", "Fehler", "Kein Fetch") from the English translation file.

## [4.1.0] - 2026-10-25

### Added

- Standardized `AdministrationPage` (`/administration/`) with KPI metrics, sync issue indicators, collapsible task administration panel, and owner audit inspection.
- Alt management modal (`AdministrationAltsModal`) with bulk refresh action and corporation tickers.
- Card-based `OverviewPage` with entity search, type filtering, and direct navigation links.
- Unified `SettingsPage` components (`BaseUserSettingsCard`, `BaseOwnerSettingsSection`) for managing registered characters, corporations, and alts.
- Backend API endpoints for settings owners (`settings/owners/`), administration owners (`administration/owners/`), and single-owner updates.
- Pulsing notification badge (`aa-menu-badge-pulse`) on navigation links indicating active sync or token errors.
- Unit test suite for `BaseTable` verifying rendering, sorting, filtering, and pagination.
- Type filter (All / Character / Corporation / Alliance) and name search for owners on the `SettingsPage` (`OwnerFilterBar`).
- "Unregistered" modal on `SettingsPage` corporation and alliance cards listing characters or corporations not registered in Ledger (`settings/owners/{owner_type}/{owner_id}/unregistered/`); alliance cards are now shown in settings owners.
- Alliance support in `AdministrationPage` (`AdministrationOwnersTable` & `AdministrationInspectionView`) with direct inspection into `AllianceLedger`, alliance filtering, and unregistered member corporations modal.
- Unregistered member trigger button (`{count} Unregistered`) on corporation and alliance owners in `AdministrationOwnersTable`.
- `CharacterOwner.objects.enable_characters_with_owner()` re-enables disabled characters that have an owner again and a valid token with all required scopes; it runs in `update_all_characters` and `update_subset_characters` right after `disable_characters_with_no_owner()`.
- Added optional `rowSelection`, `onRowSelectionChange`, `enableRowSelection`, `getRowId` and `onRowClick` props to `BaseTable` so all plugins can share one table implementation.

### Fixed

- [FIX] Unified the capitalization of UI strings: "Show All", "No owners found." and "Last sync".
- Fixed missing return statement and import grouping in `BaseTableToolbar`.
- [FIX] The issue badge on the `Settings` navigation item now also counts failed update sections (e.g. token errors) of corporations the user has added, not only of the user's own characters; the counting lives in `get_user_issue_count`.
- [FIX] Update sections with `has_token_error` set are now counted as failed even if `is_success` is still true, so the `Settings` badge matches the "Token Error" status shown in Settings.
- Fixed character update endpoint to respect `force_refresh=False`.
- Fixed the `import-headings` ESLint rule duplicating comments above the first import on every `--fix` pass, which could grow a file exponentially; added a unit test (`eslint-rules/import-headings.test.mjs`).

### Changed

- [CHANGE] Use the typographic ellipsis (`…`) instead of three dots in loading texts and placeholders; the translation keys changed accordingly.
- [CHANGE] Removed the pulsing dot fallback from the `Settings` navigation item; only the issue count badge pulses (`aa-menu-badge-pulse`).
- [CHANGE] The `Settings` issue badge is red (`bg-danger`) instead of yellow, consistent with the other plugins.
- Centralized all application permissions and permission evaluation logic into `General` (`General.Permission(models.TextChoices)` and helper methods `has_perm`, `has_any_perm`, `has_management_access`, `has_admin_management_access`, `get_perm`).
- Modularized `ledger/api/administration.py` by extracting business logic and owner/inspection builders into `ledger/api/helpers/administration.py`, reducing controller size from >600 lines to under 190 lines and eliminating N+1 queries.
- Filtered `AdministrationPage` alliance owners (`administration/owners/`) to strictly include only alliances that have at least one corporation registered in audit.
- Isolated `SettingsPage` (`settings/owners/`) and its bulk update trigger to strictly include only the current user's own characters and personally added corporations, rather than permissions-based `manage_to` owners.
- Extended `settings/owners/{owner_type}/{owner_id}/unregistered/` to allow inspection by superusers and managers across all manageable corporations and alliances.
- Unified `BaseTable` into a single `aa-table` architecture with integrated `BaseTableHeader`, Lucide sort icons, and streamlined footer controls.
- Overhauled table column filters (`BaseTableFilter`) with compact dark-themed inputs and Lucide icons.
- Migrated frontend components and modals to native Bootstrap 5.3 utilities scoped to `.aa-react`.
- Moved the owner error message in `AdministrationOwnersTable` out of the status column: the status badge is now clickable (keyboard accessible) when an error or `token_error` exists and opens the new `AdministrationErrorModal` with the full message.
- Consolidated navigation structure to Overview, My Characters, Settings, and Administration (`ShieldAlert`).
- Enabled management access in Administration API and navigation menu using `manage_to` for granular character and corporation access control.
- Renamed the "Superuser" area to "Administration": menu entry, page (`/administration/`, old `/superuser/` route redirects), API endpoints (`administration/owners/...`), schemas (`AdministrationOwnerSchema`, `AdministrationOwnerUpdateRequest`), components, query keys and translations. `UserData.is_admin` is now `is_superuser`.
- Replaced the remaining `is_superuser` checks in `General.has_delete_access` and the character/corporation audit managers with the permission system (`General.has_perm`); superusers keep full access.
- Restricted cache bypass (`force_refresh`) for single-owner updates in the Administration view to superusers. Other managers receive `403 Forbidden`; the force refresh option is hidden for them in the UI. Global updates stay superuser-only.
- Consolidated the frontend formatting helpers in `Utils/format.ts` (`formatNumber`, `formatCompactNumber`, `formatIsk`, `formatDate`, `formatRelativeTime`, `formatEta`) with a single `en` locale fallback; `renderTooltip` now lives only in `Utils/bootsTrap.tsx` and `renderHtml` in `Utils/general.tsx`.
- Replaced `pook` with `pookx` in the test dependencies and removed the custom `httpx2` pook interceptor, which `pookx` now provides.

### Removed

- Removed legacy `AdministrationView` and redundant table-based overview routes.
- Deprecated custom CSS panel, card, and layout utility classes in favor of Bootstrap 5.3.

## [4.0.3] - 2026-10-18

### Changed

- **Alliance Auth Flatly & Darkly Theme Compatibility**: Updated CSS design tokens and theme-specific overrides (`html[data-theme="flatly"]`, `html[data-theme="darkly"]`) in `index.css` and `ledger.css` for full theme compatibility with light and dark themes. Modernized inputs, dropdowns, table shells, and status indicators.
- **Card-Based UI Architecture**: Replaced all `<main>` and `<section>` HTML elements across headers, overview, ledger view, administration, planetary, 404, admin update forms, and settings with `react-bootstrap` `Card` and `Card.Body` components.
- **Administration Card Styling & Update Sections**: Modernized the character, corporation, and alliance administration cards with a responsive grid layout (`auto-fill`), circular portrait headers, dedicated error banners, detailed listing of individual update sections (e.g. Wallet Journal, Mining Ledger, Planets) with color-coded status dots (`OK`, `Failed`, `Token Error`, `Pending`), structured status badge rows with pulsing indicators for errors/issues, last synchronization timestamp, and aligned action buttons.

## [4.0.2] - 2026-10-11

## [4.0.1] - 2026-10-11

### Added

- **`UpdateManagerMixin`**: Added `UpdateManagerMixin` to streamline model-level update management for `CharacterOwner` and `CorporationOwner` with standardized `owner` status models.
- **User-Grouped Character Updates**: `update_subset_characters` and new `update_user_characters` task now group active characters by user, updating mains and alts together in the same run to ensure cross-character data consistency.
- **Alt Character Cascading**: Adding or forcing an update on a character cascades to other active characters belonging to the same user (`update_alts=True`).
- **Character Administration Last Sync & Manual Update**: Added last synchronization display (formatted date and relative time) on the account overview and individual registered character cards. Added a manual update trigger button in the character administration header with a configurable cooldown (`LEDGER_MANUAL_UPDATE_COOLDOWN`, default: 300 seconds) and a live countdown timer.
- **Pulsating Administration Button & Error Highlighting**: Added animated glowing pulse and status ping indicators to the "Administration" button across Character, Corporation, and Alliance ledgers when ESI or update errors are detected (`has_errors` / `issues`). In the administration view, registered character and corporation cards with errors or token errors now feature animated glowing borders (`lg-entry-error`, `lg-entry-warning`) and status badges with pulsing pinging indicators.

### Changed

- **Modular Update Manager**: Encapsulated section discovery (`get_sections_to_update`) and execution (`execute_section`) inside `UpdateManager` with standardized `owner` queries, removing boilerplate orchestration and dynamic reflection methods (`_get_owner_field_name`, `_owner_filter`).
- **Update Manager & Direct Execution**: Replaced Celery subtask chaining and retry context managers with direct, sequential section updates in `update_character` and `update_corporation`.
- **Cache Stale Thresholds**: Updated `LEDGER_STALE_TYPES` to align with CCP ESI cache policies (Wallet Journal: 60 minutes, Mining: 10 minutes, Planets: 10 minutes).
- **Update Freshness Tracking**: Freshness checks in `need_update()` now evaluate `last_run_finished_at` rather than `last_update_finished_at`, preventing redundant polling when ESI returns HTTP 304 (Not Modified).
- **Token Error Classification**: Token error status (`has_token_error=True`) is now strictly reserved for genuine authentication and permission issues (HTTP 401, 403, 404, or `TokenError`), preventing server errors (5xx) or HTTP 304 from setting a token error.
- **Reduced Log Verbosity for Transient ESI Errors**: ESI server errors (e.g. HTTP 504 Gateway Timeout, 502, 503) and network request timeouts (`RequestError`) during downtime or Tranquility cluster hiccups are now logged at `DEBUG` level instead of `WARNING` or `ERROR`.

### Fixed

- **Admin & Charlink Parameter Handling**: Fixed bug in `admin.py` and `charlink_hook.py` where database primary keys were passed to update tasks instead of EVE IDs.
- **Unintended token error**: Fixed an issue where Client errors (e.g. 404 Not Found) were incorrectly flagged as token errors.

## [4.0.0] - 2026-10-06

> [!IMPORTANT]
> This release requires at least Alliance Auth v5.2.

### Added

- **React Single-Page Application**: Complete user interface overhaul for character, corporation, and alliance ledgers, planetary interaction, and administration pages.
- **Shareable URLs**: Selected year, month, day, wallet division, details modals, and planetary views are synchronized with the URL for easy bookmarking and sharing.
- **Interactive Chord Diagram**: Visual cash flow distribution chart with an interactive legend to isolate specific categories and inspect percentage shares.
- **Category Details & Search**: Detailed reference type modal with live search, reference type badges, and dynamic matching totals.
- **Character Breakdown Modals**: Detailed character contribution modals in corporation and alliance ledgers displaying contributing characters, portraits, ISK amounts, and percentage shares.
- **Member Contribution Overview**: Corporation ledger modal displaying member characters and their net contributions.
- **Planetary Ledger Enhancements**: Animated extractor progress bars and consolidated planetary colony overviews.
- **Notification Settings**: User settings page to easily manage personal notification preferences.
- **Visual Status & Highlighting**:
  - Visual green highlighting for corporation members in Corporation Ledger and member corporations in Alliance Ledger.
  - Informative tooltips clarifying that Mining values are informational and excluded from tax and financial calculations.
  - Overview cards and status indicators for characters not yet registered in Ledger within Corporation Administration.
  - Themed icons for dashboard summary and statistics cards (e.g. Bounty, ESS, Mining).
  - High-contrast modal table styling (`aa-table-light`) for clean readability inside panel containers.

### Changed

- **Responsive Charts**: Statistics charts now adapt cleanly side-by-side on desktop while expanding to full width when a single chart is active.
- **Real-Time Data**: Ledger data and charts are now calculated directly in real time from journals, eliminating stale cached entries.
- **Dynamic Filter Selectors**: Available years and corporation wallet divisions automatically adjust based on existing data.
- **Streamlined Administration**: Consolidated toolbar actions and simplified character and corporation management.

### Fixed

- Resolved permission handling and proxy model compatibility issues with Alliance Auth v5.2.

### Removed

- Removed legacy server-rendered Django templates in favor of the React single-page application.

## [3.0.2] - 14.07.2026

### Added

- Added new properties in CharacterOwner and CorporationOwner models to access recent ledger and billboard entries.

### Fixed

- MultipleObjects in Market Price

### Changed

- Moved Eve Market Price Update to Character Task
- Introduced new models: CharacterLedgerEntry, CorporationLedgerEntry, CharacterBillboardEntry, CorporationBillboardEntry, and AllianceLedgerEntry.
- Updated CorporationApiEndpoints to utilize new ledger models for processing and storing ledger data.
- Enhanced request info schema to include is_final_data property for determining finality of data.
- Refactored billboard data generation logic to streamline the process and improve performance.
- Updated migrations to create new ledger and billboard entry models in the database.
- `DownTimeError` Will no longer send out warning logs

### Removed

- Removed CacheManager and BillboardSystem from CorporationApiEndpoints.
- Removed deprecated cache handling code and replaced it with direct database interactions for ledger entries.

## [3.0.1] - 28.05.2026

### Fixed

- Import Error for Exception

## [3.0.0] - 08.05.2026

> [!IMPORTANT]
>
> This Release needs at least Alliance Auth v5
> Please make sure to update your Alliance Auth before you install this APP

### Added

- Python 3.13 Support
- Downtime Checker for ESI Tasks
- Compatibility to Alliance Auth v5

### Fixed

- Handle missing token in corporation tasks
- Exclude 'Batch Compressed' types when retrieving market price in CharacterMiningLedger
- update tasks to use 'eve_id'
- handle multiple objects returned in CharacterMiningLedger price calculation
- wrong arguments
- Default to current year if no entries exist in dropdown forms

## [2.1.1] - 02.03.2026

### Fixed

- Bulk_Update Error, Optimize market price updates by reusing existing objects and reducing timezone calls

## [2.1.0] - 27.02.2026

> [!IMPORTANT]
>
> Please note that this release involves structural dependency changes.
> To avoid any service disruptions, it is essential to read the update manual prior to performing the upgrade.

### Update Instructions

After isntalling this version, you need to modify `INSTALLED_APPS` in your `local.py`

```python
INSTALLED_APPS = [
    # other apps
    "eve_sde",  # only if it not already existing
    "ledger",
    # other apps?
]

# This line is right below the `INSTALLED_APPS` list, if not already exist!
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

Add the following new task to ensure the SDE data is kept up to date.

```python
if "eve_sde" in INSTALLED_APPS:
    # Run at 12:00 UTC each day
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="0", hour="12"),
    }
```

After running migrations, make sure to run the following commands to import the SDE data into your database.

```shell
python manage.py migrate eve_sde
python manage.py esde_load_sde
```

Migrate the app and collect static.

```shell
python manage.py migrate ledger
python manage.py collectstatic --noinput
```

Restart your Auth via `supervisor` after running these commands

### Added

- `django-eveonline-sde` as new static data provider
- `EveMarketPrice` Model for pricing

### Fixed

- Add Char, Corp, Ally redirect issue

### Removed

- `django-eveuniverse` dependency

## [2.0.0] - 06.02.2026

### Added

- CSS & JS App bundle
- UpdateManager
- AppLogger
- Retry Manager
  - Retry on Error for CharacterOwner, CorporationOwner Tasks
- `is_orphan` property in CharacterOwner Model
- Character Ledger Api Endpoint
- EVE Online Portrait Generation
- MonthChoice and DayChoice enums to `constants.py` for better date handling
- `get_portrait` method to EveEntity for dynamic portrait URL retrieval
- cached properties for corporation member IDs and user profiles; implement get_portrait method for dynamic logo retrieval
- `auth_accounts` property in CorporationOwner Model
- Create `libs` folder and save `amCharts` local

### Fixed

- LEDGER_CACHE_ENABLED consider settings

### Changed

- pin `allianceauth` to `>=4.12<5`
- Disable Python 3.13 support until AA supports it
- Optimized Translation in some cases
- Data Export will now handled by JS
- Renamed `charlink` label
- Refactor Billboard Class
- `max-positional-args` increased from `5` to `6` in pylintrc
- Switched from `DataTableV1` to `DataTableV2`
- Refactor Alliance Ledger, Corporation Ledger, Character Ledger
  - moved Backend from `views` to `api`
  - All Icons & Buttons now been created in Backend in Python instead of JS/Template
  - Optimized Date Selector Dropdown Menu
- Cache System
  - Optimized Ledger Data Caching
  - Performance Optimitation with Caching
- Update ESI compatibility date to 2025-12-16
- dependency `django-eveuniverse` set to `>=1.6,<2`
- dependency `django-ninja` set to `>=1.5,<2`
- Refactor Test Enviroment
  - Optimized Tests
  - Added docstrings
  - Added OpenAPI ESI Stub
- Refactor CharacterAudit
  - renamed `CharacterAudit` to `CharacterOwner`
  - moved all Update related stuff to `UpdateManager`
  - added index for `Character` in `CharacterWalletJournalEntry` Model Class
- Refactor CorporationAudit
  - renamed `CorporationAudit` to `CorporationOwner`
  - moved all Update related stuff to `UpdateManager`
- Optimzed API Structure
  - Optimized Pylance
  - Optimized Structure
- Refactor Planetary
  - Icon Generation Backend
  - Optimized Functions regarding to Planets
  - renamed `planet` to `eve_planet` in `CharacterPlanet` for better clarification
  - renamed `planet_name` to `name` in `CharacterPlanet`
  - renamed `facilitys` to `factories` in `CharacterPlanetDetails`
  - Optimized Pylance for Planetary Manager
  - Optimized CSS, Template
- Refactor CorporationOwner
  - renamed `corporation` to `eve_corporation` for better clarification
- Optimized CSS, JS, Template for Ledger
  - Optimized Path Structure
  - Optimized JS Structure
  - Optimized CSS Structure

### Removed

- unused constants and cleaning up the code
- unused annoations in Manager Class
- `allianceauth-app-utils` dependency
- single view for Character Ledger
- `add_info_to_context` function
- `core` Class
- `Character Data` Class
- `Corporation Data` Class
- `Alliance Data` Class
- `Data Exporter` Class

## [1.0.4] - 2025-12-03

### Changed

- Bump actions/checkout from 5 to 6
- Updated npm dependencies
- pre-commit autoupdate

### Added

- Batch Size for DJANGO bulk tasks

### Fixed

- User Notification in Data Exporter
- django.db.utils.OperationalError: (1153, "Got a packet bigger than 'max_allowed_packet' bytes")

## [1.0.3] - 2025-11-16

### Changed

- Downgrade `allianceauth-app-utils` to `>=1.30`

## [1.0.2] - 2025-11-13

### Removed

- csrf arg from `django-ninja`
- `django-ninja` dependency pin `<1.5`
- allow-direct-references

## [1.0.1] - 2025-11-13

### Added

- Temporary pin `django-ninja` to `django-ninja<=1.5`
  - https://github.com/vitalik/django-ninja/pull/1524

## [1.0.0] - 2025-11-12

### Added

- Data Exporter (CSV compatible) can be called via Administration in each Corporation
- Change View for Billboard
- `Section` Arg for Ledger Details
- Ledger Class Standard queryset
- HTTPClientError Handler for Sections

### Changed

- Dependency `django-eveuniverse` set to `1.6`
- Switch to OPENAPI3 ESI Client
  - Dependency `django-esi` set to `>=8,<9`
  - Dependency `allianceauth-app-utils` set to `2b1`
  - Use new ETag System from `django-esi`
- Refactored Ledger Class
- Information Modal has now 2 Sections (Single, Summary)
- Billboard Class has now a Standard View (month)
- Optimize Initalization for Ledger
- Optimize Cache Handling for Corporation/Alliance Ledger
- Optimize `create_url` function
- moved Information Modal function to `core` Class

### Fixed

- XY Bar not sorted by date, should now resolved
- Alliance Ledger Information Modal not shown correct values on Single Section

### Removed

- `setup_ledger` function
- unnecessary complicated codes for url creation
- `_build_context` function
- `Request` Arg from Ledger Class
- Own ETag System

## [1.0.0-beta.2] - 2025-11-03

### Added

- OpenAPI `esi_stub`

## [1.0.0-beta.1] - 2025-11-03

> [!CAUTION]
>
> This is a BETA version, not intended for production use!
> Please test it in a test environment first and [report any issues].

### Added

- Data Exporter (CSV compatible) can be called via Administration in each Corporation
- Change View for Billboard
- `Section` Arg for Ledger Details
- Ledger Class Standard queryset

### Changed

- Switch to OPENAPI3 ESI Client
- Refactored Ledger Class
- Use new ETag System from `django-esi`
- Information Modal has now 2 Sections (Single, Summary)
- Billboard Class has now a Standard View (month)
- Optimize Initalization for Ledger
- Optimize Cache Handling for Corporation/Alliance Ledger
- Optimize `create_url` function
- moved Information Modal function to `core` Class

### Fixed

- XY Bar not sorted by date, should now resolved
- Alliance Ledger Information Modal not shown correct values on Single Section

### Removed

- `setup_ledger` function
- unnecessary complicated codes for url creation
- `_build_context` function
- `Request` Arg from Ledger Class

## [0.9.9.3] - 2025-10-21

### Changed

- Update Contributing
- Update Makefile System
- Update README

## [0.9.9.2] - 2025-10-14

### Changed

- Optimized `ESI STATUS`

### Fixed

- Translation Issues

## [0.9.9.1] - 2025-10-06

### Added

- Makefile System
- Division Dropdown

### Changed

- Abnormal usage of /status route [#181](https://github.com/Geuthur/aa-ledger/issues/181)
- Updated `pre-commit`
- Updated `npm`
- Improve Testing Speed

> [!NOTE]
> With the change in how mining prices are calculated, all mining amounts will be displayed as 0 until they are updated. This will happen after each character's mining ledger is updated.

## [0.9.9] - 2025-08-28

### Fixed

- Mining Price use every Date the actual Price instead of the Days Price ([#163](https://github.com/Geuthur/aa-ledger/issues/163))
- Mining Field in Corporation/Alliance Ledger
- Cached Translation
- Mining Amount is for Information only ([#164](https://github.com/Geuthur/aa-ledger/issues/164))

### Changed

- Smoother View Loading ([#160](https://github.com/Geuthur/aa-ledger/issues/160))
- Refactor Categories System
- Renamed Ratting to Bounty
- Task Limit to 10min from 2 hours
- Update Translation

### Added

- Alliance Card
- Mining to Billboard Rattingbar
- Compressed Mining Price Calculation

## [0.9.8] - 2025-08-25

### Added

- Ref Types Popover to Information Modal

### Changed

- Update Translation

### Fixed

- Tooltip not disappear on Information Modal

### Removed

- Information Text

## [0.9.7] - 2025-08-24

> [!NOTE]
> Since 21.06.2025, CCP has integrated all ref types into the Character Journal Endpoint. This means it is now possible to correctly calculate the Encounter Surveillance System (ESS) and other related data.
> There is a compatibility function for 2025, which means all ESS amounts before the change will still use the old calculation. This also applies to the 2025 view.

### Added

- Cache System for Corporation, Alliance Ledgerr to support larger Corporation/Alliance.

### Changed

- Update Translation
- Implemented all Ref Types that not have a Category
- Full Name for ESS in Information Modal
- New ESS Calculation for Character Ledger

## [0.9.6] - 2025-08-23

### Changed

- Optimize Alliance & Corporation Ledger

## [0.9.5] - 2025-08-21

### Fixed

- [#146 \[BUG\]: Only one Corp showing in the alliance overview](https://github.com/Geuthur/aa-ledger/issues/146)
- Total sorting not working for Corporation & Alliance Ledger
- [#145 \[BUG\]: Click on Corporation in Backend gives error](https://github.com/Geuthur/aa-ledger/issues/145)

## [0.9.4] - 2025-08-20

### Changed

- Task Schedule to avoid request spikes

### Fixed

- [#142 \[BUG\]: CharLink Integration not working](https://github.com/Geuthur/aa-ledger/issues/142)

## [0.9.3.1] - 2025-08-05

### Fixed

- KeyError in Corporation, Alliance Ledger

## [0.9.3] - 2025-08-04

### Changed

- Added localisation for `moment.js`

### Fixed

- Mining Amounts Total, Details

## [0.9.2] - 2025-07-31

### Changed

- renamed `RefTypeCategories` to `RefTypeManager`
- make all in one function for ref types
- moved `_create_corporation_details` to core.py
- Special cases handled by RefTypeManager

### Fixed

- Some Characters not shown in Character Ledger

## [0.9.1] - 2025-07-30

### Added

- Corporation, Alliance Details Button
- Translation for Chord Categories

### Fixed

- Own Corporation not shown in Corporation Ledger
- Corporation Details in Alliance Ledger always show all

### Changed

- Cleanup Stuff
- Updated German Translation
- Updated Showcase images
- Chord Sorted by `from` to `to`

## [0.9.0] - 2025-07-29

### Fixed

- Corporation Overview not show all corps from own Characters
- Planetary Switch Alarm path error
- Total Mining Amount only count 1 Character
- Update Status Stale Error
- Corporation Wallet Journal not Updating until ETag expire

### Added

- Update Information in Character View
- `corp_audit_manager` permission
- `character_mining_manager` added EveSolarSystem if not exist

### Changed

- Ref Type System

  - Create all in one Ref Type Manager

- Refactor Character Ledger

  - Character View Paths
    - Date Path instead of API
  - CharacterAudit
    - `character` changed to `eve_character`
  - Removed API

- Refactor Corporation Ledger

  - Alliance View Paths
    - Date Path instead of API
  - Removed API

- Refactor Alliance Ledger

  - Alliance View Paths
    - Date Path instead of API
  - Removed API

- Tasks

  - `update_subset_characters` updated
    - max run limit increased from `200` to `500`
    - min run limit increased from `10` to `50`
  - `update_subset_corporations` updated
    - min run limit increased from `10` to `20`

- Billboard Overflow System limited from `10` to `25`

- Billboard Chord added Miscellaneous. Data

- Renamed `admin_access` to `manage_access`

- Optimized Corporation Administration CSS

- Optimized Single View CSS

- Optimized Table CSS

- Optimized Billboard Visual Optic

- Optimized Details Template System

### Removed

- `character.js`, `corporation.js`, `alliance.js`, `ledger-common.js`
- `Aggregator System`
- `ìnformation_helper`
- Character, Corporation, Alliance Ledger API Endpoint
- Details API Endpoint

## [0.8.5] - 2025-07-22

> [!NOTE]
> For Managing Stuff you need to add the new `manage_access` permission
> `corp_audit_manager` Permission will show own corporations in Administration instead of `manage_access` (old `admin_access`)

### Fixed

- Corporation Overview not show all corps from own Characters
- missing Migration hint [#129](https://github.com/Geuthur/aa-ledger/issues/129)

### Added

- `corp_audit_manager` permission

### Changed

- Renamed `admin_access` to `manage_access`
- Permissions & Section

## [0.8.4] - 2025-07-19

### Removed

- 0011 Migration (created now by `calc_update_needed`)

### Fixed

- New Sections not included to Updates
- Wallet Balance not updating correctly

### Added

- Force Update Option for Django Administration

# [0.8.3] - 2025-07-15

### Added

- Character ESS Calculation to Billboard

# [0.8.2] - 2025-07-14

### Added

- Estimated ESS Payout for Characters

### Changed

- Updated amCharts5 to v5.13.3
- Optimized templates

### Removed

- amChart5 local static files
- Character ESS Calculation
- Old ESS Stolen Calculation
- Event System
- Daily Calculation for Character (Will be added again later)

# [0.8.1] - 2025-07-11

## Added

- `django-esi` dependency

## Changed

- Use `django-esi` new User Agent Guidelines

## Removed

- Unused templatetags

# [0.8.0] - 2025-07-05

## Added

- Update Section System - Inspired by @\[[Eric Kalkoken](https://gitlab.com/ErikKalkoken/)\]
  - TokenError Handler
  - HTTPInternalServerError, HTTPGatewayTimeoutError Handler
  - Update Section retrieves information between Etag System (Not Updating if NotModified)
  - Disable Update on Token Error
  - Update Information
  - Update Issues Badge
- Admin Menu (superuser only)
- Subset Task for Corporations
- Delete Option in Administration
- Add Corporation Actions for Corporation Ledger to Administration
- Disable Characters with no Owner

## Fixed

- CSS Issue with Modals
- ETag System Error Catch (HTTPGatewayTimeout, NotModifiedError)

## Changed

- Task System
  - Use Django Manager for Updates
  - Refactor `update_character` Task
- Use one navigation menu for Ledger
- Use app_utils `LoggerAddTag` Logger System
- Make `README` logger settings optional
- Optimized Url Paths
- AA min. requirements from 4.6.0 to 4.8.0

## Removed

- Cache Busting by [@ppfeufer](https://github.com/ppfeufer)
- `calculate_ess_stolen`, `calculate_ess_stolen_amount` function
- `_storage_key`, `get_cache_stale`, `set_cache`, `delete_cache` function

## [0.7.6] - 2025-05-02

### Added

- dependbot
- Discord Notification System

### Changed

- Update Pre-Commit
- Fix Pre-Commit Issues

### Fixed

- Tox Issue

## [0.7.5] - 2025-04-16

### Added

- Costs to Corporation/Alliance Ledger

### Changed

- General
  - Refactor Ledger, Information System
  - Refactor JS
  - Optimized CSS
  - Moved Common Ledger Scripts to `ledger-common.js`
- Planetary Ledger
  - Moved Progressbar Process from Java to Python
  - Planetary Notification All from `Switch All` to `Turn On/Off All Notification`
  - Notification Switch now reload interactive instead of reloading page
  - Optimized Planetary Confirm Modal

### Fixed

- Planetary Notification Issue [#94](https://github.com/Geuthur/aa-ledger/issues/94)
- Planeteray Progress Bar Widght [#95](https://github.com/Geuthur/aa-ledger/issues/95)

### Removed

- Donut Chart
- Workflow Chart
- ESS Stolen Calculation makes the code too heavy and confusing

## [0.7.4.3] - 2025-03-31

### Fixed

- Fix Planetary Update Issue [#90](https://github.com/Geuthur/aa-ledger/issues/90)

### Changed

- Optimized Error Handler & Removed Disabling the Overview Button

## [0.7.4.2] - 2025-03-28

### Fixed

- Alliance Ledger has Multiple Objects error

### Changed

- Update ETag System

## [0.7.4.1] - 2025-03-26

### Fixed

- Planetary Ledger Permission Issue
- Corporation View No Data Error

## [0.7.4] - 2025-03-26

### Added

- Application Tests
- Task Subset for Character Updates
- Character Administration
- Corporation Administration
- Alliance Administration

### Changed

- AA min. requirements from 4.0.0 to 4.6.0
- Refactor Corpjournal Manager
- Refactor Template System
- Refactor Django Templates
- Refactor Tests
- Alliance Ledger show Corporations instead of Characters
- Renamed template to information
- Logger System
- ETAG System use log timing instead of own timing log
- cards css
- renamed `custom.css` to `ledger.css`

### Removed

- Unnecessary Code
- Multicorp view

## [0.7.3] - 2025-02-27

### Added

- `event_admin_access` permission for Events
- Code of Conduct
- Contributing
- Bug Report Template
- Suggestion Template

### Removed

- Info Logger in Billboard Helper

## [0.7.2] - 2025-02-26

### Added

- RefType
  - `contract_collateral_refund`
  - `contract_deposit_refund`
  - `contract_sales_tax`
  - `contract_brokers_fee`
- INCOME & COST Translation

### Changed

- Chart System
  - renamed INCOME & COST to (income) & (cost) and added to django translation system

### Fixed

- In some cases the Contracts shown wrong
- In some cases Donations not shown correctly and missing
- Events can be views without `supersuser` [#56](https://github.com/Geuthur/aa-ledger/issues/56)
- Charts not disposing if data is empty [#55](https://github.com/Geuthur/aa-ledger/issues/55)

## [0.7.1] - 2025-02-04

### Added

- Planetary Manager
- Planetary Facility Overview
- Corporation Ledger
  - Industry Taxes
- `daily_goal_reward` Ref-Type to Char Ledger
- `annotate_billboard` for Corporation Ledger
- Python 3.13 Support
- SRI integrity
- Cache Busting by [@ppfeufer](https://github.com/ppfeufer)
- AmChart5 JS
  - Corporation Ledger show now Activitys to each Corporation
  - Ratting Chart can now be zoom'd
  - Daily Chart

### Removed

- MemberAudit Support - `Char Link` is the new Linking System
- Billboard JS

### Changed

- Optimized API Endpoints
- Renamed CharLink Hook Names
- Moved Corp Project Ref Type to Milestone Reward cause it not seems to be Corp Projects
- Create Missing Character changed to Create Missing Entity
- JS Portrait Handler
- JS Optimation Ledger
- Renamed `annotate_ledger` to `generate_ledger`
- Refactor `generate_ledger` queryfilter
- Refactor `generate_template` queryfilter
- Refactor Character Helper
- Corporation Billboard now use `annotate_billboard` from Corp Journal
- Template Helper use Standardized `generate_ledger` Queryset
- Standardized Ledger Backend Process
- All Amounts are Decimal now
- Dependencies updated
  - AA 4.6.1
- Minimum Requirments
  - AA 4.6.0
- Use `django-sri` for sri hash
- Refactor Chart System
- API Endpoint addressing
- MiningMiningLedger - `DateField` to `DateTimeField`
- Refactor Planetary Interaction System
- Refactor Modal System

### Fixed

- A Case that a Character become Income if he accept a Contract with Corp
- Long loading times on Corporation Ledger & Character Ledger
- Billboard doesn't work in different languages
- Float Error instead of Decimal in Ledger
- Corp Tax Event Filter filtered all instead of ESS only
- Billboard member to member contracts transactions are calculated wrong
- Corp Ledger Unknown entities are not displayed
- No decimal Rounding in Ledger View
- Modal Loading Animation
- Modal Error Handler

## [0.6.6] - 2024-11-16

### Added

- Char Link integration

## [0.6.5] - 2024-10-18

### Added

- Corporation Projects Filter to Ledger
- Corporation Template Filter System
- Ref Type Worktree
- `corporate_reward_payout` Ref-Type to Char & Corp Ledger named `Incursion`
- `daily_goal_reward` Ref-Type to Corp Ledger
- `milestone_reward_payment` Ref-Type to Character Ledger

### Changed

- Added `jump_clone_installation_fee` Ref-Type to Travling Filter
- Added `contract_reward_refund` Ref-Type to Contract Trade Filter

### Fixed

- Market Escrow missing on Market Trade Filter
- Character not Displayed if only Costs are displaying on Corp Intern Trades
- Contracts from Member to Member not working correctly
- Character Information Sheet show empty Template when Main is not in Corporation on Single Corporation Lookup
- Characters not included in some cases in Corp Ledger
- Bounty double taxing
- Current Day show on different months

### Update

- Translation

## [0.6.4] - 2024-10-04

### Update

- Translation for Planetary Interaction
- Character Ratting Amount now calculate with tax
- Planetary JS

### Added

- Planetary Interaction Image on Single Lookup
- Planetary Interaction ressource levels

### Fixed

- Current Day amount show on Year Infomation Sheet
- Tooltip not shown on Single Lookup

## [0.6.3] - 2024-10-03

### Added

- More strings translatable
- BS5 Tooltip to Corp & Ally Ledger
- Generating Information Sheet and Billboard handled now by QuerySet Manager
- Global Filtering for easier modifying^
- Translations System

### Changed

- JS Ledger
- Use Bootstrap Class for color changes

### Remove

- Unnecessary JS Variable
- Memberaudit dependencies (Memberaudit Task Adaption still works)
- Corp UTils dependencies (optional Corp Stats Two dependencies)
- Filters from Core Manager now handled by QuerySet Manager

### Fixed

- BS5 Tooltip & Popover not disappear
- Wrong naming in Overviews
- CSS Design Settings

## [0.6.2] - 2024-09-04

### Changed

- Character Ledger
  - CSS Update
- Corporation Ledger
  - CSS Update
- Planetary Ledger
  - CSS Update
- Character Information
  - CSS Update

### Fixed

- Character Information
  - Current Day - ESS Amount
- Month Table Footer display data on year change if empty

## [0.6.1] - 2024-09-04

### Changed

- Character Ledger
  - Javascript Optimation
- Corporation Ledger
  - Javascript Optimation
- Planetary Ledger
  - Javascript Optimation
- Permission System
  - Added advanced_access
    - Access to Corporation Ledger & Alliance Ledger
- Ledger Guide
  - More Information how it works
- `basic_access` has no longer access to Corporation & Alliance Ledger

### Added

> [!NOTE]
> Only Show Corporations that added in Ledger System

- Alliance System
  - Alliance Overview
  - Alliance Ledger
  - Alliance Billboard
- `advanced_access` can access Corporation & Alliance Ledger
  - Gives permission to see Corporations they are in

### Moved

- Overview Link to each Ledger

### Removed

- All Overview Links from Menu
- Add Char / Corporation on Ledger View
- `char_audit_manager` Permission now handled by `advanced_access`

### Fixed

- Permission Denied if no Data exists
- Loading Animation url wrong app name
- Table show on Loading Animation

## [0.6.0.1] - 2024-09-04 - Hotfix

### Fixed

- Character Information:
  - On Administration Overview Overall Information not work for Character

## [0.6.0] - 2024-09-04

### Added

- Planetary Interaction System

  - Planetary Admin Overview
    - List only show Mains with all their Alts Planets
  - Planets API
  - Planets Details API
  - Planets Overview
  - Alarm System for Expired Heads
    - Alarm Notification for each Planet
    - Switchable Notification
  - Graphical Details
    - Progress Bar
    - Item Type
    - Planets
    - Status
  - Progression Display
  - Extractor Information Modal

- Character Audit Model

  - last_update_planetary field

- app settings LEDGER_UPDATE_INTERVAL

### Moved

- get_token function to core_helpers

### Changed

- Character Audit
  - Added Planetary ESI Scope
- Tasks
  - Added Planetary Update Task to Character Update Task
- Character Overview
  - List now only show Mains and combine calculation with optional single lookup

### Fixed

- Unknown Character not working on Corporation Ledger
- Included Characters not shown on Corporation Ledger

### Removed

- Add Member Audit Chars Button (Handled by Task)

## [0.5.9] - 2024-08-29

> [!WARNING]
> Member Audit support has been dropped, Please Read README

### Fixed

- Billboard Wallet Donut Calculation

### Added

- Corporation Manager
- Character Manager
- Billboard API
- Character Journal Manager
- Corporation Journal Manager

### Changed

- Moved Billboard System from Ledger to own function
- Reduced loading times significant from Database Querys, Calculation
- log_timing decorator
- Core Manager

### Removed

- Ledger Manager
- Member Audit integration

## [0.5.8] - 2024-08-22

### Fixed

- Character/Corporation Ledger: Tick Amount not showing correct

### Added

- Character/Corporation Ledger: Current Day Tick
- Character/Corporation Ledger: Current Day Summary

### Changed

- Menu System
- Character Update Time from 2 hours to 1
- Character/Corporation Ledger: Daily, Hourly Summary renamed to Avg. Summary

## [0.5.7.1] - 2024-08-13

### Fixed

- Character Information: Insurance Current Day Calculation
- Character Ledger: ESS Stolen

## [0.5.7] - 2024-08-13

### Added

- Corporation Ledger: Portrait mouseover now displays included alts
- Character/Corporation Ledger: Stolen ESS (Amount that stolen from you)
- Information Template: Yellow Coloring for Info amounts only
- Day HTML template for Current Day Statistics

### Changed

- PyPi Description
- Corporation Ledger: Changed Naming 'Ratting' to 'TAX'
- Update README
- Update Ledger FAQ
- Optimized Character Information Template
- Optimized Corporation Information Template
- Information Template: Formatting
- Information Template: Moved Current Day to Top in Daily Tab
- Calculate ESS Stolen function

## [0.5.6] - 2024-08-07

### Added

- RefType:

  - researching_time_productivity,
  - researching_material_productivity,
  - copying,
  - contract_reward_deposited,
  - contract_collateral,
  - structure_gate_jump
  - asset_safety_recovery_tax
  - planetary_import_tax
  - planetary_export_tax
  - planetary_construction
  - insurance
  - skill_purchase
  - reaction
  - reprocessing_tax
  - jump_clone_activation_fee

- New Statistics to Information Template

  - Contract Cost
  - Asset Safety Cost
  - Traveling Cost
  - Skillbook Purchase Cost
  - Insurance Cost
  - Planetary Cost
  - Insurance

- Single Costs for each Character now displaying in Character Ledger

### Fixed

- Character Information: Current Day was Static and not updated on next day.

### Changed

- Optimized Information Template
- Refactor Template,Ledger Manager

## [0.5.5] - 2024-08-02

### Fixed

- Billboard: On Single Lookup Bounty calculated as in char ledger

### Removed

- 3.8, 3.9 Python Support

## [0.5.4] - 2024-07-23

### Added

- Billboard: Dark Theme & Flatly Theme
- Billboard: Tick Value [#26](https://github.com/Geuthur/aa-ledger/issues/26)
- Billboard: Hourly Statistics [#26](https://github.com/Geuthur/aa-ledger/issues/26)
- Billboard: RattingBar Size Handler
- add_info_to_context: Theme Check cause NIGHT_MODE won't work with AA v4
- Create Missing Char Task for alts and mains function
- Character Ledger: Create Graphical Overview for Single Lookup
- Character Ledger: Look Up button for each Character

### Changed

- Refactor Billboard Manager
- Billboard: Bar Overlapping disabled
- Billboard: Char Ledger Charts Legend disabled

### Fixed

- Character/Corp Ledger: Button Sorting
- Both Admin Overview: Sorting wrong Col
- Character/Corp Ledger: CSS Issues with Table
- Billboard: Padding Issue on Year Tab
- add_info_to_context didn't work on each temnplate
- Character Ledger: Wrong Donations Calculation on Single Lookup (Not Exclude Alts)
- etag_handler: Fix NotModified Error (Testing)
- Corporation Overview: No Data Error on DoesNotExist error
- Add Char Button shown if memberaudit is active
- Char/Corp Ledger Footer Amount changes wrong if sorting.
- Billboard: Calculation Issue
- Character Information: Summary not show red if negative

## [0.5.3] - 2024-07-13

### Added

- Added Mission Rewards to Calculation [#26](https://github.com/Geuthur/aa-ledger/issues/26) - Point 5 Suggestion Added
- Average Hourly Tick calculated with [#26](https://github.com/Geuthur/aa-ledger/issues/26) - Point 4 Suggestion Added
  - Example: 100000 ISK - July 16
  - 100000 / 16 / 24 / 3
  - This month you make avg 87 ISK per Tick
- Current Day Tick [#26](https://github.com/Geuthur/aa-ledger/issues/26) - Point 4 Suggestion Added
  - Example: 100000 ISK - July 16
  - 100000 / 3
  - You make 33333 ISK per Tick this Day
- Error Handler for Template Modal
- Loading Animation on Data Load
- Admin Overview for Corporation & Character Ledger [#26](https://github.com/Geuthur/aa-ledger/issues/26) - Point 3 Suggestion Added with Point 1 included except Daily Graph
- Create EveCharacter if Corp Member not exist

### Changed

- Permissions more information in README
- Character Ledger & Corporation Ledger Path
- Refactor Char, Corp JS
- Optimized get_all_mains_alts function
- Optimized Billboard Calculation (Performance)
- Optimized Template Calculation (Performance) on Corporation side
- Add Memberaudit Chars to CharacterAudit permission changed from

### Fixed

- In some cases the Billboard has Lazy Rendering
- Error on Template if no data found
- Wrong Calculations on Character Ledger 30 Days (ESS Payout)
- Characters not visible in Character Ledger
- Error from DataTable if No Data found (403 Error)

### Removed

- Caching after Performance Optimation not needed anymore

### Known Issues

- To fast Tab changing calls error on console

## [0.5.2a2] - 2024-06-19

### Added

- Costs to Character Ledger Table
- Many Tests
- Year Selection on Ledger
- Ledger Caching

### Fixed

- Market Cost not shown if Transaction is empty on Detailed. Information
- Market Escrow RefType wasn't shown on Detailed Information
- Billboard Limiter Sorted before enumerate
- Curent Day Row shown on different months,years.
- Date not shown correctly on Month Change
- Date Range Calculation on Billboard Manager

### Changed

- Corp & Character Ledger Template Update
- Corp, Char Ledger JS to Bootstrap Dropdown
- Caching Function

## [0.5.1] - 2024-06-14

### Added

- Create Tests
- Added Events System to Ledger
- New Permission `audit_manager` have access to own Corporation, Character Information (API)

### Removed

- Removed Corp Tax (Will be Released later)
- Removed Moderator Permission
- Removed Ledger from Auth Hook Naming now it only show the APP NAME

### Fixed

- Character Jorunal not working correctly

### Changed

- API Adressing from journal api and ledger api
- Corporation and Character Ledger access update

## [0.5.0] - 2024-06-01

### Added

- Create Function for ESS Payout Calculation on CharacterLedger
- Create Core Manager to Handling Ledger Stuff
- Create FilterClass for all Filters and removed old ones
- Create Tests for different Szenarios more come later

### Fixed

- Summary on Character Ledger not include Mining Amount
- Donations on Memberside not added to Detailed Information
- Value Error on Billboard
- Mining Amount not display on Detailed Information

### Changed

- Moved Billboard Manager to own py

https://github.com/geuthur/aa-ledger/compare/v0.4.2...v0.5.0

## [0.5.0b1] - 2024-05-27

### Fixed

- Summary on Character Ledger not include Mining Amount
- Donations on Memberside not added to Detailed Information

## Full Changelog

https://github.com/geuthur/aa-ledger/compare/v0.5.0a1...v0.5.0b1

## [0.5.0a1] - 2024-05-25

### Added

- Create Function for ESS Payout Calculation on CharacterLedger
- Create Core Manager to Handling Ledger Stuff
- Create FilterClass for all Filters and removed old ones

### Fixed

- Mining Amount not display on Detailed Information

### Changed

- Moved Billboard Manager to own py

### Removed

- reset_values function in LedgerTotal class

## Full Changelog

https://github.com/geuthur/aa-ledger/compare/v0.4.2...v0.5.0a1

## [0.4.2] - 2024-05-23

### Fixed

- Memberaudit Table Join was wrong

## Full Changelog

https://github.com/geuthur/aa-ledger/compare/v0.4.1...v0.4.2

## [0.4.1] - 2024-05-23

### Fixed

- Current Day Display on Year Tab
- Detailed Informationen show Empty Fields
- LEDGER_MEMBER_AUDIT Error if not set in local.py
- ESS Payout not calcluate Tax on Character Ledger
- Wallet Charts not shown correctly
- Create Test View for Settings

## Full Changelog

https://github.com/geuthur/aa-ledger/compare/v0.4.0...v0.4.1

## [0.4.0] - 2024-05-22

### Added

- Import Error Checker on Memberaudit use
- Translation Addon for Month Selection (Maybe more Translation later?)
- Own ModelClass for LedgerProcess

### Changed

- Templatetags format values now use AA tags

### Fixed

- ESS Payout not shown on Character Ledger Billboard
- Missed Corp Tax Setting on Readme
- Add Char Button displayed when `LEDGER_MEMBERAUDIT_USE = True`
- Path for ledger/ledger

### Performance Fix

- Changed Data fetch function reduce loading time more then 1-2 sec on larger Data Fetch

### Removed

- Order By in Querys

## [0.3.8] - 2024-05-22

### Fixed Critical

- TemplateTag Missing

## [0.3.0-0.3.7] - 2024-05-20

### Added

- Initial public release

### Fixed

- Corporation Ledger JS not working correctly on Years Tab
- Fixed Permissions aren't create on migrate

<!-- Links -->

[1.0.0]: https://github.com/Geuthur/aa-ledger/compare/v0.9.9.3...v1.0.0 "1.0.0"
[1.0.0-beta.1]: https://github.com/Geuthur/aa-ledger/compare/v0.9.9.3...v1.0.0-beta.1 "1.0.0-beta.1"
[1.0.0-beta.2]: https://github.com/Geuthur/aa-ledger/compare/v1.0.0-beta-1...v1.0.0-beta.2 "1.0.0-beta.2"
[1.0.1]: https://github.com/Geuthur/aa-ledger/compare/v1.0.0...v1.0.1 "1.0.1"
[1.0.2]: https://github.com/Geuthur/aa-ledger/compare/v1.0.1...v1.0.2 "1.0.2"
[1.0.3]: https://github.com/Geuthur/aa-ledger/compare/v1.0.2...v1.0.3 "1.0.3"
[1.0.4]: https://github.com/Geuthur/aa-ledger/compare/v1.0.3...v1.0.4 "1.0.4"
[2.0.0]: https://github.com/Geuthur/aa-ledger/compare/v1.0.4...v2.0.0 "2.0.0"
[2.1.0]: https://github.com/Geuthur/aa-ledger/compare/v2.0.0...v2.1.0 "2.1.0"
[2.1.1]: https://github.com/Geuthur/aa-ledger/compare/v2.1.0...v2.1.1 "2.1.1"
[3.0.0]: https://github.com/Geuthur/aa-ledger/compare/v2.1.1...v3.0.0 "3.0.0"
[3.0.1]: https://github.com/Geuthur/aa-ledger/compare/v3.0.0...v3.0.1 "3.0.1"
[3.0.2]: https://github.com/Geuthur/aa-ledger/compare/v3.0.1...v3.0.2 "3.0.2"
[4.0.0]: https://github.com/Geuthur/aa-ledger/compare/v3.0.2...v4.0.0 "v4.0.0"
[4.0.1]: https://github.com/Geuthur/aa-ledger/compare/v4.0.0...v4.0.1 "v4.0.1"
[4.0.2]: https://github.com/Geuthur/aa-ledger/compare/v4.0.1...v4.0.2 "v4.0.2"
[4.0.3]: https://github.com/Geuthur/aa-ledger/compare/v4.0.2...v4.0.3 "v4.0.3"
[4.1.0]: https://github.com/Geuthur/aa-ledger/compare/v4.0.3...v4.1.0 "v4.1.0"
[5.0.0]: https://github.com/Geuthur/aa-ledger/compare/v4.1.0...v5.0.0 "v5.0.0"
[5.1.0]: https://github.com/Geuthur/aa-ledger/compare/v5.0.0...v5.1.0 "v5.1.0"
[5.1.1]: https://github.com/Geuthur/aa-ledger/compare/v5.1.0...v5.1.1 "v5.1.1"
[5.1.2]: https://github.com/Geuthur/aa-ledger/compare/v5.1.1...v5.1.2 "v5.1.2"
[5.2.0]: https://github.com/Geuthur/aa-ledger/compare/v5.1.2...v5.2.0 "v5.2.0"
[5.3.0]: https://github.com/Geuthur/aa-ledger/compare/v5.2.0...v5.3.0 "v5.3.0"
[5.3.1]: https://github.com/Geuthur/aa-ledger/compare/v5.3.0...v5.3.1 "v5.3.1"
[5.3.2]: https://github.com/Geuthur/aa-ledger/compare/v5.3.1...v5.3.2 "v5.3.2"
[5.3.3]: https://github.com/Geuthur/aa-ledger/compare/v5.3.2...v5.3.3 "v5.3.3"
[5.4.0]: https://github.com/Geuthur/aa-ledger/compare/v5.3.3...v5.4.0 "v5.4.0"
[in development]: https://github.com/Geuthur/aa-ledger/compare/v5.4.0...HEAD "In Development"
[report any issues]: https://github.com/Geuthur/aa-ledger/issues "report any issues"
