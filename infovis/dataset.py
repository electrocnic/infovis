from zipfile import ZipFile

import pandas as pd
import pycountry
from loguru import logger
from tqdm import tqdm
import typer

from infovis.config import PROCESSED_DATA_DIR, RAW_DATA_DIR

FAO_PATH = RAW_DATA_DIR / "FoodBalanceSheets_E_All_Data_Normalized.zip"
FAO_INTERNAL_CSV = "FoodBalanceSheets_E_All_Data_(Normalized).csv"
GDP_PATH = RAW_DATA_DIR / "world_bank_gdp_ppp.zip"
INCOME_PATH = RAW_DATA_DIR / "OGHIST.xlsx"

FAO_ELEMENTS = "FoodBalanceSheets_E_Elements.csv"
FAO_FLAGS = "FoodBalanceSheets_E_Flags.csv"
FAO_AREA_CODES = "FoodBalanceSheets_E_AreaCodes.csv"
# FAO_ITEM_CODES = "FoodBalanceSheets_E_ItemCodes.csv" - this one is empty, the README explains that we can download a separate item codes table from fao.
FAO_ITEM_CODES = "FAOSTAT_data_item_group_11-6-2026.csv"  # not included in the zip.
FAO_COUNTRY_REGION_MAPPING = "FAOSTAT_data_country_region_11-6-2026.csv"  # not included in the zip. also we installed pycountry which does the same thing."

GDP_INTERNAL_CSV = "API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1629.csv"
GDP_COUNTRY_CODES = "Metadata_Country_API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1629.csv"
GDP_INDICATOR = "Metadata_Indicator_API_NY.GDP.PCAP.PP.KD_DS2_en_csv_v2_1629.csv"

FOOD_ELEMENTS = {
    "Food supply quantity (kg/capita/yr)":
        "food_supply_kg_per_capita_year",
    "Food supply (kcal/capita/day)":
        "food_supply_kcal_per_capita_day",
    "Protein supply quantity (g/capita/day)":
        "protein_supply_g_per_capita_day",
    "Fat supply quantity (g/capita/day)":
        "fat_supply_g_per_capita_day",
}

OUTPUT_PATH = PROCESSED_DATA_DIR / "food_gdp_income.csv"

YEAR_COLUMNS = [str(y) for y in
                range(2010, 2024)]  # as of our ADR D2 2013-2023 (range in python excludes the last number)
YEAR_COLUMNS_INT = list(range(2010, 2024))

app = typer.Typer()


def load_fao() -> pd.DataFrame:
    # we collect smaller pieces, because faostat is large
    food_parts = []
    population_parts = []

    with ZipFile(FAO_PATH) as zip_file:
        with zip_file.open(FAO_INTERNAL_CSV) as csv_file:
            chunks = pd.read_csv(
                csv_file,
                chunksize=250_000,
                usecols=[
                    "Area Code (M49)",
                    "Area Code",
                    "Area",
                    "Item Code",
                    "Item",
                    "Element",
                    "Year",
                    "Value",
                ],
                dtype={
                    "Area Code (M49)": "string",
                    "Area": "string",
                    "Item": "string",
                    "Element": "string",
                },
            )

            for chunk in tqdm(chunks):
                chunk["Year"] = pd.to_numeric(
                    chunk["Year"],
                    errors="coerce",
                )

                chunk["Value"] = pd.to_numeric(
                    chunk["Value"],
                    errors="coerce",
                )

                # keep only the years used in the project
                chunk = chunk[chunk["Year"].between(2010, 2023)]

                population_rows = chunk[
                    (chunk["Item"] == "Population")
                    & (
                            chunk["Element"]
                            == "Total Population - Both sexes"
                    )
                    ].copy()

                food_rows = chunk[
                    chunk["Element"].isin(FOOD_ELEMENTS)
                    & (chunk["Item"] != "Population")
                    ].copy()

                population_parts.append(population_rows)
                food_parts.append(food_rows)

        food = pd.concat(food_parts, ignore_index=True)
        population = pd.concat(population_parts, ignore_index=True)

        # the raw population value is in thousands
        # convert it to the number of people
        population["Value"] = population["Value"] * 1000

        # rename the population columns
        population = population[
            [
                "Area Code (M49)",
                "Area Code",
                "Area",
                "Year",
                "Value",
            ]
        ].rename(
            columns={
                "Area Code (M49)": "m49_code",
                "Area Code": "fao_country_code",
                "Area": "country",
                "Year": "year",
                "Value": "population",
            }
        )

        # these columns identify one food observation
        food_identifier = [
            "Area Code",
            "Area Code (M49)",
            "Area",
            "Item Code",
            "Item",
            "Year",
        ]

        # change the four Element values from rows into columns
        food = food.pivot(
            index=food_identifier,
            columns="Element",
            values="Value",
        ).reset_index()

        food.columns.name = None

        # rename columns to the names used in the final dataset
        food = food.rename(
            columns={
                "Area Code": "fao_country_code",
                "Area Code (M49)": "m49_code",
                "Area": "country",
                "Item Code": "item_code",
                "Item": "food_item",
                "Year": "year",
                **FOOD_ELEMENTS,
            }
        )

        # remove the apostrophe from codes
        food["m49_code"] = (
            food["m49_code"]
            .str.replace("'", "", regex=False)
            .str.zfill(3)
        )

        population["m49_code"] = (
            population["m49_code"]
            .str.replace("'", "", regex=False)
            .str.zfill(3)
        )

        countries = load_fao_country_mapping()
        country_codes = countries[
            [
                "fao_country_code",
                "m49_code",
                "iso3_code",
            ]
        ]

        # remove aggregates from food and population
        food = food.merge(
            country_codes,
            on=["fao_country_code", "m49_code"],
            how="inner",
        )

        population = population.merge(
            country_codes,
            on=["fao_country_code", "m49_code"],
            how="inner",
        )

        food = food.merge(
            population[
                [
                    "iso3_code",
                    "year",
                    "population"
                ]
            ],
            on=["iso3_code", "year"],
            how="left"
        )
        logger.info(f"Created {len(food):,} food-item rows")

    return food


# get iso codes to fao codes mapping
def load_fao_country_mapping() -> pd.DataFrame:
    with ZipFile(FAO_PATH) as zip_file:
        with zip_file.open(FAO_AREA_CODES) as csv_file:
            areas = pd.read_csv(csv_file)

    areas.columns = areas.columns.str.strip()
    areas = areas.rename(
        columns={
            "Area Code": "fao_country_code",
            "M49 Code": "m49_code",
            "Area": "country_name",
        }
    )

    areas = areas.drop_duplicates()

    areas["m49_code"] = areas["m49_code"].astype("string")
    areas["m49_code"] = areas["m49_code"].str.replace(
        "'",
        "",
        regex=False,
    )

    iso_rows = []
    for country in pycountry.countries:
        row = {
            "m49_code": country.numeric,
            "iso3_code": country.alpha_3,
        }
        iso_rows.append(row)

    # convert to pd to join iso codes with fao
    iso_rows_pd = pd.DataFrame(iso_rows)

    mapping = areas.merge(iso_rows_pd, on="m49_code", how="left")

    # drop general naming like World, Europe, Africa and keep only countries with iso codes
    mapping = mapping[mapping["iso3_code"].notna()]

    mapping = mapping[
        [
            "fao_country_code",
            "m49_code",
            "iso3_code",
            "country_name",
        ]
    ]

    mapping = mapping.reset_index(drop=True)

    return mapping


def load_gdp() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    # first load the raw files
    with ZipFile(GDP_PATH) as zip_file:
        with zip_file.open(GDP_COUNTRY_CODES) as csv_file:
            raw_country_codes_meta = pd.read_csv(csv_file).dropna(axis=1,
                                                                  how="all")  # drop all columns that have only empty rows
            logger.info(f"GDP Country Codes Meta Rows and Cols: {raw_country_codes_meta.shape}")
        with zip_file.open(GDP_INDICATOR) as csv_file:
            raw_indicator_meta = pd.read_csv(csv_file).dropna(axis=1,
                                                              how="all")  # drop all columns that have only empty rows
            logger.info(f"GDP Indicator Meta Rows and Cols: {raw_indicator_meta.shape}")
        with zip_file.open(GDP_INTERNAL_CSV) as csv_file:
            raw = pd.read_csv(csv_file, skiprows=4).dropna(axis=1,
                                                           how="all")  # drop all columns that have only empty rows (in this case 1960 to 1989)
            logger.info(f"GDP Main data Rows and Cols: {raw.shape}")

    # now we have the raw files and need to convert their wide shape into FAO's long shape (ours is one row per country and one col per year, FAO's is 
    # one row per country and year)
    gdp = raw.melt(id_vars=["Country Code"], value_vars=YEAR_COLUMNS, var_name="year", value_name="gdp_per_capita_ppp")
    gdp["year"] = gdp["year"].astype(int)  # match FAO's type for years
    gdp = gdp.rename(columns={"Country Code": "iso3_code"})  # match FAO's key for countries

    return gdp, raw_indicator_meta, raw_country_codes_meta


def load_income_groups() -> pd.DataFrame:
    country_income_per_year = "Country Analytical History"
    raw = pd.read_excel(INCOME_PATH, sheet_name=country_income_per_year, header=5, nrows=218,
                        usecols="A:AO")  # load until Zimbabwe (the last one before old former countries and a footnote appear, so we pass nrows=218)
    raw = raw.rename(columns={raw.columns[0]: "iso3_code",
                              raw.columns[1]: "Country"})  # same as for gdp so we have equal country header names
    income = raw.melt(id_vars=["iso3_code"], value_vars=YEAR_COLUMNS_INT, var_name="year",
                      value_name="income_group")  # same as for gdp: conversion from wide to long
    income["income_group"] = income["income_group"].replace("..",
                                                            pd.NA)  # as stated in 01-aw-all-raw.ipynb: "Observation: Some cells contain only '..' which means 'not applicable' as is explained in the Thresholds Sheet prosa where they mentioned in footnote /7 (row 33) that the lending levels were renumbered at some point which is why some values became useless."
    income["income_group"] = pd.Categorical(income["income_group"], categories=["L", "LM", "UM", "H"], ordered=True)
    income["year"] = income["year"].astype(int)
    logger.info(f"Income types: {income.dtypes}")
    logger.info(f"Income Value counts: {income["income_group"].value_counts(dropna=False)}")
    assert not income.duplicated(["iso3_code", "year"]).any()

    return income[["iso3_code", "year", "income_group"]]


def add_food_categories(df: pd.DataFrame) -> pd.DataFrame:
    item_groups = pd.read_csv(
        RAW_DATA_DIR / FAO_ITEM_CODES,
        dtype={
            "Item Group Code": "string",
            "Item Code": "string",
        },
    )

    item_groups = item_groups[
        item_groups["Domain Code"] == "FBS"
        ].copy()

    # we need to exclude rows with extra general codes
    general_item_group_codes = [
        "2901",  # Grand Total
        "2903",  # Vegetal Products
        "2941",  # Animal Products
    ]

    is_general_item_group = item_groups["Item Group Code"].isin(
        general_item_group_codes
    )

    food_groups = item_groups[~is_general_item_group].copy()
    food_groups = food_groups[["Item Code", "Item Group"]
    ].rename(
        columns={
            "Item Code": "item_code",
            "Item Group": "food_group",
        })

    origins = item_groups[
        item_groups["Item Group Code"].isin(
            [
                "2903",
                "2941",
            ]
        )
    ][["Item Code", "Item Group"]
    ].rename(
        columns={
            "Item Code": "item_code",
            "Item Group": "origin",
        }
    )
    origins["origin"] = origins["origin"].replace(
        {
            "Vegetal Products": "Plant-based",
            "Animal Products": "Animal-based",
        }
    )

    categories = food_groups.merge(origins, on="item_code", how="inner", validate="one_to_one")

    df = df.copy()
    df["item_code"] = df["item_code"].astype("string")

    df = df.merge(
        categories,
        on="item_code",
        how="inner",
        validate="many_to_one",
    )

    return df


def merge_data(
        food: pd.DataFrame,
        gdp: pd.DataFrame,
        income: pd.DataFrame,
        countries: pd.DataFrame,
) -> pd.DataFrame:
    regions = countries[["Country Code", "Region"]].copy()
    regions = regions.rename(columns={"Country Code": "iso3_code", "Region": "region"})

    final_ds = food.merge(gdp, on=["iso3_code", "year"], how="left", validate="many_to_one")
    final_ds = final_ds.merge(income, on=["iso3_code", "year"], how="left", validate="many_to_one")
    final_ds = final_ds.merge(regions, on="iso3_code", how="left", validate="many_to_one")

    report_columns = [
        "country",
        "iso3_code",
        "region",
        "income_group",
        "year",
        "food_item",
        "food_group",
        "origin",
        "food_supply_kg_per_capita_year",
        "food_supply_kcal_per_capita_day",
        "protein_supply_g_per_capita_day",
        "fat_supply_g_per_capita_day",
        "population",
        "gdp_per_capita_ppp",
    ]

    final_ds = final_ds[report_columns]

    return final_ds


def load_merged_dataset() -> pd.DataFrame:
    logger.info("Loading faostat")
    food = load_fao()

    logger.info("Adding food categories")
    food = add_food_categories(food)

    # debug
    logger.info(food.head())
    logger.info(food.shape)

    logger.info("Loading world bank gdp dataset")
    gdp, _, countries = load_gdp()

    logger.info("Loading World Bank income groups")
    income = load_income_groups()

    logger.info("joining three datasets")
    final = merge_data(food, gdp, income, countries)
    return final



@app.command()
def main():
    final = load_merged_dataset()

    logger.info(f"Writing output to {OUTPUT_PATH}")
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    final.to_csv(OUTPUT_PATH, index=False)

    logger.success(
        f"Created {OUTPUT_PATH} with "
        f"{len(final):,} rows and {len(final.columns)} columns"
    )


if __name__ == "__main__":
    app()
