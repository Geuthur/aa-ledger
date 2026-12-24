"""Initialize the app"""

__version__ = "5.3.2"
__title__ = "Ledger"

__package_name__ = "aa-ledger"
__app_name__ = "ledger"
__esi_compatibility_date__ = "2026-11-19"
__app_name_useragent__ = "AA-Ledger"

__github_url__ = f"https://github.com/Geuthur/{__package_name__}"

__operations__ = [
    "GetCharactersCharacterIdWallet",
    "GetCharactersCharacterIdWalletJournal",
    "GetCharactersCharacterIdRoles",
    "GetCharactersCharacterIdPlanets",
    "GetCharactersCharacterIdPlanetsPlanetId",
    "GetCharactersCharacterIdMining",
    # Market
    "GetMarketsPrices",
    # Corporation
    "GetCorporationsCorporationIdWallets",
    "GetCorporationsCorporationIdWalletsDivisionJournal",
    "GetCorporationsCorporationIdDivisions",
    # Universe
    "PostUniverseNames",
]
