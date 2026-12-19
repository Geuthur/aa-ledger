<div align="center">

# 📒 AA Ledger

**Character, Corporation, Alliance and Planetary PvE statistics for [Alliance Auth](https://gitlab.com/allianceauth/allianceauth).**
See where your ISK comes from and where it goes: Ratting, ESS, Mining, Trading, Taxes and Costs, per day, month or year.

[![Release](https://img.shields.io/pypi/v/aa-ledger?label=release)](https://pypi.org/project/aa-ledger/)
[![Python](https://img.shields.io/pypi/pyversions/aa-ledger)](https://pypi.org/project/aa-ledger/)
[![Django](https://img.shields.io/pypi/frameworkversions/django/aa-ledger.svg?label=django)](https://pypi.org/project/aa-ledger/)
[![License](https://img.shields.io/github/license/geuthur/aa-ledger)](LICENSE)
<br>
[![Checks](https://github.com/Geuthur/aa-ledger/actions/workflows/autotester.yml/badge.svg)](https://github.com/Geuthur/aa-ledger/actions/workflows/autotester.yml)
[![codecov](https://codecov.io/gh/Geuthur/aa-ledger/graph/badge.svg?token=5CWREOQKGZ)](https://codecov.io/gh/Geuthur/aa-ledger)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/Geuthur/aa-ledger/master.svg)](https://results.pre-commit.ci/latest/github/Geuthur/aa-ledger/master)
[![Translation status](https://weblate.geuthur.de/widget/allianceauth/aa-ledger/svg-badge.svg)](https://weblate.geuthur.de/engage/allianceauth/)

[Features](#-features) · [Screenshots](#-screenshots) · [Installation](#-installation) · [Permissions](#-permissions) · [Settings](#%EF%B8%8F-settings) · [Updating](#-updating) · [Translations](#-translations)

![Character Ledger](https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/character.png)

</div>

______________________________________________________________________

## ✨ Features

|     | Ledger          | What you get                                                                                                                                     |
| :-: | :-------------- | :----------------------------------------------------------------------------------------------------------------------------------------------- |
| 👤  | **Character**   | Bounty, ESS payouts, Mining, Trading, Miscellaneous income and Costs for each character, with charts and a distribution chord (income vs. costs) |
| 🏢  | **Corporation** | Ratting, ESS and Industry taxes per member, wallet divisions, corporation costs                                                                  |
| 🛡️  | **Alliance**    | Ratting and ESS taxes per corporation of your alliance                                                                                           |
| 🪐  | **Planetary**   | All planets with extractors and products, notification before an extractor expires (switchable per planet)                                       |

**Everywhere**

- 💰 Finance report: income vs costs over time, income and costs by category, wallet balance and divisions
- 📊 Yearly, monthly, daily and hourly statistics, including the current day
- 🔄 Update status for every section, manual refresh from the frontend
- 🧭 Administration: registered and missing characters, corporations and alliances
- 🔕 Per-user setting to disable all notifications
- 🌍 Translated into several languages via Weblate

## 📸 Screenshots

![Finance Report](https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/finance.png)

<table>
  <tr>
    <td align="center"><img src="https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/corporation.png" alt="Corporation Ledger" width="400"><br><b>Corporation Ledger</b></td>
    <td align="center"><img src="https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/corporation-details.png" alt="Corporation Details" width="400"><br><b>Member details</b></td>
  </tr>
  <tr>
    <td align="center"><img src="https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/planetary.png" alt="Planetary Ledger" width="400"><br><b>Planetary Ledger</b></td>
    <td align="center"><img src="https://raw.githubusercontent.com/geuthur/aa-ledger/master/docs/images/planetary-details.png" alt="Planetary Details" width="400"><br><b>Planet details</b></td>
  </tr>
</table>

## 📦 Installation

> [!IMPORTANT]
> **Requirements:** Alliance Auth **5.5** or newer, Python 3.12 to 3.14.
> AA Ledger uses [django-eveonline-sde](https://pypi.org/project/django-eveonline-sde/) for EVE static data; it is installed automatically.

### 1. Install the package

Activate the virtual environment of your Alliance Auth, then:

```shell
pip install aa-ledger
```

### 2. Add the apps to `local.py`

```python
INSTALLED_APPS += [
    "eve_sde",  # skip if already installed
    "ledger",
]

# Required by eve_sde, skip if already present
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

### 3. Add the scheduled tasks to `local.py`

```python
if "ledger" in INSTALLED_APPS:
    CELERYBEAT_SCHEDULE["AA Ledger :: Update Subset Characters"] = {
        "task": "ledger.tasks.update_subset_characters",
        "schedule": 1800,  # every 30 minutes
    }
    CELERYBEAT_SCHEDULE["AA Ledger :: Update Subset Corporations"] = {
        "task": "ledger.tasks.update_subset_corporations",
        "schedule": 1800,  # every 30 minutes
    }
    CELERYBEAT_SCHEDULE["AA Ledger :: Check Planetary Notification"] = {
        "task": "ledger.tasks.check_planetary_alarms",
        "schedule": 10800,  # every 3 hours
    }

# Skip if you already have it
if "eve_sde" in INSTALLED_APPS:
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="0", hour="12"),  # daily 12:00 UTC
    }
```

### 4. Migrate, load the SDE and collect static files

```shell
python manage.py migrate eve_sde   # skip if already migrated
python manage.py migrate ledger
python manage.py esde_load_sde   # once, skip if already loaded
python manage.py collectstatic --noinput
```

### 5. Restart Alliance Auth

Restart your supervisor services (or containers) so the workers pick up the new tasks.

### 6. Give permissions and add characters

Give your members `ledger.basic_access` (see [Permissions](#-permissions)), then each user adds their characters under **Ledger → Add Character**. Corporations and alliances are added by a director with `manage_access`.

<details>
<summary><b>Optional: own log file</b></summary>

Make sure Alliance Auth can write to the `log` folder.

```python
LOGGING["handlers"]["ledger_file"] = {
    "level": "INFO",
    "class": "logging.handlers.RotatingFileHandler",
    "filename": os.path.join(BASE_DIR, "log/ledger.log"),
    "formatter": "verbose",
    "maxBytes": 1024 * 1024 * 5,
    "backupCount": 5,
}
LOGGING["loggers"]["extensions.ledger"] = {
    "handlers": ["ledger_file"],
    "level": "DEBUG",
}
```

</details>

## 🔐 Permissions

> [!NOTE]
> Every ledger only shows data the user has access to.

| Permission                 | Who should get it        | Grants                                                            |
| :------------------------- | :----------------------- | :---------------------------------------------------------------- |
| `basic_access`             | All members              | Use the app and see their own characters                          |
| `advanced_access`          | Corp/alliance leadership | See the Corporation and Alliance Ledger of their own corporations |
| `manage_access`            | Directors                | Add and manage corporations and alliances                         |
| `char_audit_manager`       | Corp auditors            | See all characters of their own corporation                       |
| `char_audit_admin_manager` | Admins                   | See all characters                                                |
| `corp_audit_manager`       | Corp auditors            | See their own corporations                                        |
| `corp_audit_admin_manager` | Admins                   | See all corporations                                              |

## ⚙️ Settings

All settings are optional and go into `local.py`.

| Setting                         | Default    | Description                                                                   |
| :------------------------------ | :--------- | :---------------------------------------------------------------------------- |
| `LEDGER_APP_NAME`               | `"Ledger"` | Name of the app in the menu                                                   |
| `LEDGER_TASKS_TIME_LIMIT`       | `600`      | Time in seconds after which a task times out                                  |
| `LEDGER_USE_COMPRESSED`         | `True`     | Mining ledger uses compressed ore prices instead of raw                       |
| `LEDGER_PRICE_PERCENTAGE`       | `0.9`      | Price multiplier for mining values                                            |
| `LEDGER_BULK_BATCH_SIZE`        | `500`      | Database rows per batch. Lower it (e.g. `250`) on `max_allowed_packet` errors |
| `LEDGER_MANUAL_UPDATE_COOLDOWN` | `300`      | Seconds between manual updates from the frontend                              |

<details>
<summary><b>Advanced: stale time per section</b></summary>

Minutes after which a section counts as outdated and is fetched again:

```python
LEDGER_STALE_TYPES = {
    "wallet_journal": 60,
    "wallet_division_names": 60,
    "wallet_division": 60,
    "mining_ledger": 10,
    "planets": 10,
    "planets_details": 10,
}
```

</details>

## 🔄 Updating

```shell
pip install -U aa-ledger
python manage.py migrate ledger
python manage.py collectstatic --noinput
```

Then restart Alliance Auth. Check the [CHANGELOG](CHANGELOG.md) for breaking changes first.

## 🌍 Translations

[![Translations](https://weblate.geuthur.de/widget/allianceauth/aa-ledger/multi-auto.svg)](https://weblate.geuthur.de/engage/allianceauth/)

Help translate AA Ledger into your language on [Weblate](https://weblate.geuthur.de/engage/allianceauth/).

## 🤝 Contributing

Bug reports and ideas are welcome in the [issues](https://github.com/Geuthur/aa-ledger/issues). Before a pull request, please read the [contribution guidelines](CONTRIBUTING.md).

If you like the app, you can support it here:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/W7W810Q5J4)
