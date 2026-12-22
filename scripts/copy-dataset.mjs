// Copies the dataset exported by `python -m infovis.dataset` to where the web app loads it from.
import { copyFileSync, existsSync, mkdirSync, statSync } from 'node:fs'
import { dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const source = fileURLToPath(new URL('../data/processed/food_gdp_income.csv', import.meta.url))
const target = fileURLToPath(new URL('../public/data/food_gdp_income.csv', import.meta.url))

if (!existsSync(source)) {
  console.error(`Missing ${source}\nCreate it first with: python -m infovis.dataset`)
  process.exit(1)
}

mkdirSync(dirname(target), { recursive: true })
copyFileSync(source, target)
console.log(`Copied ${(statSync(target).size / 1e6).toFixed(1)} MB to ${target}`)
