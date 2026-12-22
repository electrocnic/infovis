import { csvParse } from 'd3'

const DATASET_URL = `${import.meta.env.BASE_URL}data/food_gdp_income.csv`

// Empty cells mean "not reported" and stay null, because 0 is a real measured value (ADR D9).
const toNumber = (value) => (value === '' ? null : Number(value))
const toText = (value) => (value === '' ? null : value)

// Columns as written by merge_data() in infovis/dataset.py: one row per country, year and food item.
export function parseRow(row) {
  return {
    country: row.country,
    iso3_code: toText(row.iso3_code),
    region: toText(row.region),
    income_group: toText(row.income_group), // L | LM | UM | H
    year: Number(row.year),
    food_item: row.food_item,
    food_group: toText(row.food_group),
    origin: toText(row.origin), // Animal-based | Plant-based
    food_supply_kg_per_capita_year: toNumber(row.food_supply_kg_per_capita_year),
    food_supply_kcal_per_capita_day: toNumber(row.food_supply_kcal_per_capita_day),
    protein_supply_g_per_capita_day: toNumber(row.protein_supply_g_per_capita_day),
    fat_supply_g_per_capita_day: toNumber(row.fat_supply_g_per_capita_day),
    population: toNumber(row.population),
    gdp_per_capita_ppp: toNumber(row.gdp_per_capita_ppp),
  }
}

export async function loadDataset({ signal } = {}) {
  const response = await fetch(DATASET_URL, { signal })
  // The Vite dev server answers unknown paths with index.html and status 200.
  const isHtml = response.headers.get('content-type')?.includes('text/html')
  if (!response.ok || isHtml) {
    throw new Error('Dataset not found. Run "python -m infovis.dataset" and then "pnpm data".')
  }
  return csvParse(await response.text(), parseRow)
}
