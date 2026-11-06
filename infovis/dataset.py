from zipfile import ZipFile

import pandas as pd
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
FAO_ITEM_CODES = "FoodBalanceSheets_E_ItemCodes.csv"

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
app = typer.Typer()


def load_fao() -> tuple[pd.DataFrame, pd.DataFrame]:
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

                # keep only the years used by the project.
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

                # save the selected rows from this chunk.
                population_parts.append(population_rows)
                food_parts.append(food_rows)

        # combine the selected rows
        food = pd.concat(food_parts, ignore_index=True)
        population = pd.concat(population_parts, ignore_index=True)

        # the raw population value is in thousands
        # convert it to the number of people
        population["Value"] = population["Value"] * 1000

        # rename the population columns
        population = population[
            [
                "Area Code (M49)",
                "Area",
                "Year",
                "Value",
            ]
        ].rename(
            columns={
                "Area Code (M49)": "m49_code",
                "Area": "country",
                "Year": "year",
                "Value": "population",
            }
        )

        # these columns identify one food observation.
        food_identifier = [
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

        logger.info(f"Created {len(food):,} food-item rows")
        logger.info(f"Created {len(population):,} country-year rows")

    return food, population


def load_gdp() -> tuple[pd.DataFrame, pd.DataFrame]:
    raise NotImplementedError


def load_income_groups() -> pd.DataFrame:
    raise NotImplementedError


def add_food_categories(df: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError


def add_country_codes(data: pd.DataFrame, countries: pd.DataFrame) -> pd.DataFrame:
    raise NotImplementedError


def merge_data(
    food: pd.DataFrame,
    population: pd.DataFrame,
    gdp: pd.DataFrame,
    income: pd.DataFrame,
) -> pd.DataFrame:
    raise NotImplementedError


@app.command()
def main():
    logger.info("Loading faostat")
    food, population = load_fao()

    # debug
    print(food.head())
    print(food.shape)
    print(population.head())
    print(population.shape)

    logger.success("FAOSTAT loading test completed")
    return

    logger.info("Adding food categories")
    food = add_food_categories(food)

    logger.info("Loading world bank gdp dataset")
    gdp, countries = load_gdp()
    return

    logger.info("Adding ISO3 country codes")
    food = add_country_codes(food, countries)
    population = add_country_codes(population, countries)

    logger.info("Loading World Bank income groups")
    income = load_income_groups()

    logger.info("joining three datasets")
    final = merge_data(
        food,
        population,
        gdp,
        income,
    )

    logger.info(f"Writing output to {OUTPUT_PATH}")
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    final.to_csv(OUTPUT_PATH, index=False)

    logger.success(
        f"Created {OUTPUT_PATH} with "
        f"{len(final):,} rows and {len(final.columns)} columns"
    )


if __name__ == "__main__":
    app()
