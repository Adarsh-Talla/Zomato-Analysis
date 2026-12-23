"""Reproducible data-cleaning pipeline for the Zomato Analysis project.

Merges the 6 regional Excel files, Fact Table.xlsx, and Country-Code.xlsx
from data/raw/ into clean, analysis-ready CSVs in data/processed/.

Uses only Python's standard library + pandas so it runs cleanly without
requiring openpyxl.
"""

from __future__ import annotations

import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = REPO_ROOT / "data" / "raw"
PROCESSED_DIR = REPO_ROOT / "data" / "processed"

CONTINENT_FILES = {
    "Africa.xlsx": "Africa",
    "Asia.xlsx": "Asia",
    "Europe.xlsx": "Europe",
    "NAM.xlsx": "North America",
    "Oceania.xlsx": "Oceania",
    "SAM.xlsx": "South America",
}

# Approximate USD conversion rates (1 local unit -> USD) for fair
# cross-country cost comparison. Documented in README.md.
CURRENCY_TO_USD = {
    "Indian Rupees(Rs.)": 0.012,
    "Dollar($)": 1.0,
    "Pounds(£)": 1.27,
    "Rand(R)": 0.055,
    "Emirati Diram(AED)": 0.272,
    "Brazilian Real(R$)": 0.19,
    "NewZealand($)": 0.61,
    "Turkish Lira(TL)": 0.031,
    "Botswana Pula(P)": 0.074,
    "Indonesian Rupiah(IDR)": 0.000063,
    "Qatari Rial(QR)": 0.275,
    "Sri Lankan Rupee(LKR)": 0.0033,
}

# Known mojibake / typo fixes discovered during data audit.
CITY_FIXES = {
    "Brasí_lia": "Brasília",
    "Sí£o Paulo": "São Paulo",
    "ÛÁstanbul": "İstanbul",
}

COUNTRY_FIXES = {
    "Phillipines": "Philippines",
}

CURRENCY_FIXES = {
    "Pounds(Œ£)": "Pounds(£)",
    "Emirati Diram(AED)": "Emirati Dirham(AED)",
}

RATING_COLORS = {
    "Excellent": "#1B7A43",
    "Very Good": "#4CAF50",
    "Good": "#8BC34A",
    "Average": "#F59E0B",
    "Poor": "#EF4444",
    "Not rated": "#9CA3AF",
}

PRICE_TIER_LABELS = {
    1: "Budget ($)",
    2: "Moderate ($$)",
    3: "Upscale ($$$)",
    4: "Fine Dining ($$$$)",
}

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_xlsx_as_dataframe(path: Path) -> pd.DataFrame:
    """Read the first worksheet of an .xlsx file into a pandas DataFrame."""
    with zipfile.ZipFile(path) as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall("m:si", NS):
                shared_strings.append(
                    "".join(t.text or "" for t in si.findall(".//m:t", NS))
                )

        sheet_files = sorted(
            name
            for name in zf.namelist()
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
        )
        root = ET.fromstring(zf.read(sheet_files[0]))

        raw_rows: list[dict[str, str]] = []
        all_cols: list[str] = []
        seen_cols: set[str] = set()

        for row_el in root.findall(".//m:sheetData/m:row", NS):
            row_vals: dict[str, str] = {}
            for cell in row_el.findall("m:c", NS):
                ref = cell.attrib.get("r", "")
                col = "".join(ch for ch in ref if ch.isalpha())
                if col and col not in seen_cols:
                    seen_cols.add(col)
                    all_cols.append(col)
                ctype = cell.attrib.get("t")
                val_el = cell.find("m:v", NS)
                if val_el is not None and val_el.text is not None:
                    row_vals[col] = (
                        shared_strings[int(val_el.text)]
                        if ctype == "s"
                        else val_el.text
                    )
                else:
                    inline_el = cell.find("m:is/m:t", NS)
                    row_vals[col] = inline_el.text if inline_el is not None else ""
            raw_rows.append(row_vals)

    if not raw_rows:
        return pd.DataFrame()

    header_map = raw_rows[0]
    ordered_cols = sorted(all_cols, key=lambda c: (len(c), c))
    col_names = [header_map.get(c, c).strip() for c in ordered_cols]

    records = [
        {name: row.get(col, "") for col, name in zip(ordered_cols, col_names)}
        for row in raw_rows[1:]
    ]
    df = pd.DataFrame(records)
    # Drop completely empty trailing rows (e.g., blank rows in Country-Code.xlsx).
    df = df.replace(r"^\s*$", np.nan, regex=True).dropna(how="all")
    return df


def split_name_and_address(value: str) -> tuple[str, str]:
    """Split combined 'Restaurant Name,Address' field on the first comma."""
    if not isinstance(value, str) or not value.strip():
        return ("Unknown", "")
    parts = value.split(",", 1)
    name = parts[0].strip()
    address = parts[1].strip() if len(parts) > 1 else ""
    return (name, address)


def fix_text_encoding(series: pd.Series, replacements: dict[str, str]) -> pd.Series:
    cleaned = series.astype(str).str.strip()
    return cleaned.replace(replacements)


def build_clean_datasets() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    # 1. Load & combine continent dimension tables
    continent_frames = []
    for filename, continent_name in CONTINENT_FILES.items():
        path = RAW_DIR / filename
        df_c = read_xlsx_as_dataframe(path)
        df_c["Continent"] = continent_name
        continent_frames.append(df_c)

    restaurants = pd.concat(continent_frames, ignore_index=True)

    # 2. Load fact table & country master
    facts = read_xlsx_as_dataframe(RAW_DIR / "Fact Table.xlsx")
    countries = read_xlsx_as_dataframe(RAW_DIR / "Country-Code.xlsx")

    # Normalize join keys
    restaurants["Restaurant ID"] = pd.to_numeric(
        restaurants["Restaurant ID"], errors="coerce"
    ).astype("Int64")
    restaurants["Country Code"] = pd.to_numeric(
        restaurants["Country Code"], errors="coerce"
    ).astype("Int64")
    facts["Restaurant ID"] = pd.to_numeric(
        facts["Restaurant ID"], errors="coerce"
    ).astype("Int64")
    countries["Country Code"] = pd.to_numeric(
        countries["Country Code"], errors="coerce"
    ).astype("Int64")

    # Deduplicate just in case
    restaurants = restaurants.drop_duplicates(subset=["Restaurant ID"])
    facts = facts.drop_duplicates(subset=["Restaurant ID"])
    countries = countries.drop_duplicates(subset=["Country Code"])

    # 3. Merge into one unified dataset
    df = restaurants.merge(facts, on="Restaurant ID", how="inner").merge(
        countries, on="Country Code", how="left"
    )

    # 4. Split Restaurant Name and Address
    split_cols = df["Restaurant Name,Address"].apply(split_name_and_address)
    df["Restaurant Name"] = split_cols.apply(lambda x: x[0])
    df["Address"] = split_cols.apply(lambda x: x[1])
    df = df.drop(columns=["Restaurant Name,Address"])

    # 5. Fix known encoding/mojibake and country spelling issues
    df["City"] = fix_text_encoding(df["City"], CITY_FIXES)
    df["Locality"] = df["Locality"].fillna("").astype(str).str.strip()
    df["Locality Verbose"] = df["Locality Verbose"].fillna("").astype(str).str.strip()
    for bad, good in CITY_FIXES.items():
        df["Locality"] = df["Locality"].str.replace(bad, good, regex=False)
        df["Locality Verbose"] = df["Locality Verbose"].str.replace(bad, good, regex=False)
        df["Address"] = df["Address"].str.replace(bad, good, regex=False)

    df["Country"] = fix_text_encoding(df["Country"], COUNTRY_FIXES)
    raw_currency = df["Currency"].astype(str).str.strip()
    # Map USD using pre-typo string keys (after fixing mojibake £)
    currency_for_fx = raw_currency.replace({"Pounds(Œ£)": "Pounds(£)"})
    df["Currency"] = currency_for_fx.replace(CURRENCY_FIXES)

    # 6. Numeric conversions
    for col in ["Longitude", "Latitude", "Average Cost for two", "Aggregate rating"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["Price range", "Votes"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)

    # 7. Normalize currency to USD for fair cross-country comparisons
    df["Cost_USD"] = (
        df["Average Cost for two"] * currency_for_fx.map(CURRENCY_TO_USD)
    ).round(2)

    # 8. Clean cuisines & compute cuisine count
    df["Cuisines"] = df["Cuisines"].fillna("Unknown").astype(str).str.strip()
    df.loc[df["Cuisines"] == "", "Cuisines"] = "Unknown"
    df["Cuisine_Count"] = df["Cuisines"].apply(
        lambda s: 0 if s == "Unknown" else len([c for c in s.split(",") if c.strip()])
    )

    # 9. Clean boolean/service columns and add helpful flags
    df["Has Table booking"] = df["Has Table booking"].fillna("No").astype(str).str.strip()
    df["Has Online delivery"] = df["Has Online delivery"].fillna("No").astype(str).str.strip()
    df["Rating text"] = df["Rating text"].fillna("Not rated").astype(str).str.strip()
    df["Rating_Color_Hex"] = df["Rating text"].map(RATING_COLORS).fillna("#9CA3AF")
    df["Price_Tier"] = df["Price range"].map(PRICE_TIER_LABELS).fillna("Unknown")

    df["Is_India"] = df["Country"] == "India"
    df["Is_Rated"] = df["Aggregate rating"] > 0
    df["Has_Valid_Coords"] = (
        df["Latitude"].notna()
        & df["Longitude"].notna()
        & (df["Latitude"] != 0)
        & (df["Longitude"] != 0)
        & (df["Latitude"].between(-90, 90))
        & (df["Longitude"].between(-180, 180))
    )
    df["Has_Valid_Cost"] = df["Average Cost for two"].fillna(0) > 0

    # 10. Order columns cleanly
    ordered_columns = [
        "Restaurant ID",
        "Restaurant Name",
        "Continent",
        "Country Code",
        "Country",
        "City",
        "Locality",
        "Locality Verbose",
        "Address",
        "Latitude",
        "Longitude",
        "Has_Valid_Coords",
        "Cuisines",
        "Cuisine_Count",
        "Average Cost for two",
        "Currency",
        "Cost_USD",
        "Has_Valid_Cost",
        "Price range",
        "Price_Tier",
        "Has Table booking",
        "Has Online delivery",
        "Aggregate rating",
        "Rating text",
        "Rating_Color_Hex",
        "Is_Rated",
        "Votes",
        "Is_India",
    ]
    df = df[ordered_columns].sort_values(
        by=["Country", "City", "Restaurant Name"], kind="mergesort"
    )

    # 11. Build exploded cuisines table for accurate cuisine analytics
    cuisine_rows = df[
        [
            "Restaurant ID",
            "Restaurant Name",
            "Continent",
            "Country",
            "City",
            "Cuisines",
            "Cost_USD",
            "Has_Valid_Cost",
            "Aggregate rating",
            "Is_Rated",
            "Votes",
            "Price range",
            "Price_Tier",
            "Has Online delivery",
            "Has Table booking",
            "Rating text",
            "Is_India",
        ]
    ].copy()
    cuisine_rows["Cuisine"] = cuisine_rows["Cuisines"].str.split(",")
    cuisine_exploded = cuisine_rows.explode("Cuisine").drop(columns=["Cuisines"])
    cuisine_exploded["Cuisine"] = cuisine_exploded["Cuisine"].str.strip()
    cuisine_exploded = cuisine_exploded[
        cuisine_exploded["Cuisine"].notna() & (cuisine_exploded["Cuisine"] != "")
    ]

    # 12. Summary stats JSON
    rated = df[df["Is_Rated"]]
    summary = {
        "total_restaurants": int(len(df)),
        "total_countries": int(df["Country"].nunique()),
        "total_cities": int(df["City"].nunique()),
        "total_continents": int(df["Continent"].nunique()),
        "total_unique_cuisines": int(
            cuisine_exploded.loc[cuisine_exploded["Cuisine"] != "Unknown", "Cuisine"].nunique()
        ),
        "india_restaurants": int(df["Is_India"].sum()),
        "india_share_pct": round(float(df["Is_India"].mean() * 100), 1),
        "rest_of_world_restaurants": int((~df["Is_India"]).sum()),
        "rated_restaurants": int(df["Is_Rated"].sum()),
        "unrated_restaurants": int((~df["Is_Rated"]).sum()),
        "avg_rating_rated_only": round(float(rated["Aggregate rating"].mean()), 2),
        "valid_coords_count": int(df["Has_Valid_Coords"].sum()),
        "missing_or_zero_coords_count": int((~df["Has_Valid_Coords"]).sum()),
        "missing_or_zero_cost_count": int((~df["Has_Valid_Cost"]).sum()),
        "unknown_cuisine_count": int((df["Cuisines"] == "Unknown").sum()),
        "online_delivery_pct": round(float((df["Has Online delivery"] == "Yes").mean() * 100), 1),
        "table_booking_pct": round(float((df["Has Table booking"] == "Yes").mean() * 100), 1),
    }

    return df, cuisine_exploded, summary


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df, cuisine_exploded, summary = build_clean_datasets()

    clean_path = PROCESSED_DIR / "zomato_clean.csv"
    cuisines_path = PROCESSED_DIR / "zomato_cuisines.csv"
    summary_path = PROCESSED_DIR / "data_summary.json"

    df.to_csv(clean_path, index=False, encoding="utf-8")
    cuisine_exploded.to_csv(cuisines_path, index=False, encoding="utf-8")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Saved {len(df):,} rows -> {clean_path}")
    print(f"Saved {len(cuisine_exploded):,} exploded cuisine rows -> {cuisines_path}")
    print(f"Saved summary -> {summary_path}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
