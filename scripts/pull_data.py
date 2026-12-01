"""Download our World Bank indicators and country list, and save them to data/raw/.

Run this script once, from the top folder of the repository:

    python scripts/pull_data.py

It writes these files into data/raw/:

  1. One raw .json file per indicator, exactly as the API sent it.
  2. countries_raw.json, the API's country list (region, income group).
  3. indicators.csv, a tidy long table: one row per country, indicator, year.
  4. countries.csv, a tidy table: one row per country with region and income.

Commit all of them. The report reads the saved copy, never the live API.
"""

import json
from pathlib import Path

import pandas as pd
import requests

# ---------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------

# Indicator codes and the short names we use for their raw files.
# Browse the codes at https://data.worldbank.org/indicator
INDICATORS = {
    "SL.TLF.CACT.FE.ZS": "female_lfp",  # Female labour force participation, % of women 15+ (modelled ILO estimate)
    "SP.DYN.TFRT.IN": "fertility",  # Fertility rate, births per woman
}

# "all" asks for every country. The API also sends regional aggregates
# (such as "World" or "Latin America & Caribbean"); we drop those below
# using the country list, so only real countries remain.
COUNTRIES = "all"

# The years to cover, written as "first:last".
YEARS = "2000:2023"

# ---------------------------------------------------------------------

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
BASE_URL = "https://api.worldbank.org/v2"


def get_json(url: str, params: dict) -> list:
    """Call the API and return the parsed two-item JSON response."""
    print(f"Requesting {url}")
    response = requests.get(url, params=params, timeout=120)
    response.raise_for_status()
    payload = response.json()

    # The World Bank wraps its answer in a two-item list: metadata, then data.
    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"Unexpected response from the API: {payload}")

    # per_page is large enough that everything comes back on one page.
    if payload[0].get("pages", 1) > 1:
        raise RuntimeError("The API split the answer into pages. Raise per_page.")

    return payload


def fetch_indicator(indicator: str) -> list:
    url = f"{BASE_URL}/country/{COUNTRIES}/indicator/{indicator}"
    return get_json(url, {"format": "json", "date": YEARS, "per_page": 20000})


def fetch_countries() -> list:
    return get_json(f"{BASE_URL}/country", {"format": "json", "per_page": 400})


def tidy_countries(payload: list) -> pd.DataFrame:
    """One row per real country, with its region and income group."""
    rows = [
        {
            "country_code": c["id"],
            "country": c["name"],
            "region": c["region"]["value"].strip(),
            "income_group": c["incomeLevel"]["value"].strip(),
        }
        for c in payload[1]
        # Aggregates such as "World" have the region "Aggregates".
        if c["region"]["value"] != "Aggregates"
    ]
    return pd.DataFrame(rows).sort_values("country_code").reset_index(drop=True)


def tidy_indicator(payload: list, keep: set) -> pd.DataFrame:
    """Flatten one indicator's response into country, indicator, year, value."""
    rows = [
        {
            "country_code": r["countryiso3code"],
            "indicator": r["indicator"]["id"],
            "year": int(r["date"]),
            "value": r["value"],
        }
        for r in payload[1]
        if r["countryiso3code"] in keep
    ]
    frame = pd.DataFrame(rows).dropna(subset=["value"])

    first, last = (int(y) for y in YEARS.split(":"))
    if frame["year"].min() < first or frame["year"].max() > last:
        raise RuntimeError(f"Asked for {YEARS}, got other years. Check YEARS.")

    return frame


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Fetch and check everything before writing anything, so a failed run
    # leaves the saved snapshot as it was.
    country_payload = fetch_countries()
    countries = tidy_countries(country_payload)
    keep = set(countries["country_code"])

    payloads = {code: fetch_indicator(code) for code in INDICATORS}
    indicators = pd.concat(
        [tidy_indicator(p, keep) for p in payloads.values()], ignore_index=True
    ).sort_values(["country_code", "indicator", "year"])

    # Save the untouched responses, then the tidy tables.
    (RAW_DIR / "countries_raw.json").write_text(
        json.dumps(country_payload, indent=2), encoding="utf-8"
    )
    for code, name in INDICATORS.items():
        (RAW_DIR / f"{name}_raw.json").write_text(
            json.dumps(payloads[code], indent=2), encoding="utf-8"
        )
    countries.to_csv(RAW_DIR / "countries.csv", index=False)
    indicators.to_csv(RAW_DIR / "indicators.csv", index=False)

    print(f"\nSaved {len(countries)} countries and {len(indicators)} indicator values.")
    print(indicators.groupby("indicator")["country_code"].nunique().rename("countries"))
    print("\nNow commit everything in data/raw/.")


if __name__ == "__main__":
    main()