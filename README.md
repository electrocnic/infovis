Install these on your system:

https://www.python.org/downloads/
https://nodejs.org/en/download
https://pnpm.io/installation

Then, inside the infovis repo folder:

```bash
python -3.14 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
pnpm install
```

Do some things with datasets and experiment with your visualization code:

```bash
source .venv/Scripts/activate
# tbd add python startup commands
pnpm dev                                      # Web-App at http://localhost:5173
pnpm build                                    # static build output to dist/
```

choose `.venv` as interpreter/kernel in VS Code.

currently included as tools in our repo (each is optional to be used):
python: pandas, polars, duckdb, pyarrow, openpyxl, requests, matplotlib, seaborn, plotly, kaleido, altair, geopandas, jupyterlab
pnpm/react: d3, plotly.js, Vega-Lite, Observable Plot, ECharts

I initialized the vite/react parts with this template:
pnpm create vite . --template react && cd my-vis && pnpm install && pnpm add d3
It produced this Readme:

======

# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some Oxlint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the Oxlint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and Oxlint's TypeScript related rules in your project.

======

I initiated the python modules with the Cookie Data Science template (https://cookiecutter-data-science.drivendata.org/) with:

```bash
python -m venv .venv && source .venv/Scripts/activate && pip install jupyterlab matplotlib pandas seaborn cookiecutter-data-science && pip freeze > requirements.txt
```

and loaded it to create our python-facing folders with

```bash
ccds https://github.com/drivendataorg/cookiecutter-data-science --no-input -f -s -o .. project_name="$(basename "$PWD")" repo_name="$(basename "$PWD")"
pip freeze > requirements.txt
```

# Use the repo with real datasets

1. download the raw datasets and place them in `data/raw`
   Datasets to download are:
   - https://bulks-faostat.fao.org/production/FoodBalanceSheets_E_All_Data_(Normalized).zip (save it as `data/raw/FoodBalanceSheets_E_All_Data_Normalized.zip`)
   - https://ddh-openapi.worldbank.org/resources/DR0095334/download (save it as `data/raw/OGHIST.xlsx`)
   - https://api.worldbank.org/v2/en/indicator/NY.GDP.PCAP.PP.KD?downloadformat=csv (save it as `data/raw/world_bank_gdp_ppp.zip`)
2. run the dataset.py by `source .venv/Scripts/activate && python -m infovis.dataset`
   it should produce output like this:

```bash
$ source .venv/Scripts/activate && python -m infovis.dataset
2026-11-05 18:25:23.869 | INFO     | infovis.config:<module>:11 - PROJ_ROOT path is: C:\Users\awies\Documents\StudiumLocalTemp\infovis
2026-11-05 18:25:25.963 | INFO     | __main__:main:190 - Loading faostat
20it [00:03,  5.96it/s]
2026-11-05 18:25:29.714 | INFO     | __main__:load_fao:157 - Created 320,147 food-item rows
2026-11-05 18:25:29.714 | INFO     | __main__:load_fao:158 - Created 2,901 country-year rows
  m49_code country  item_code           food_item  year  fat_supply_g_per_capita_day  food_supply_kcal_per_capita_day  food_supply_kg_per_capita_year  protein_supply_g_per_capita_day
0      001   World       2511  Wheat and products  2010                         2.94                           526.51                           66.87                            17.04
1      001   World       2511  Wheat and products  2011                         2.94                           524.99                           66.67                            17.01
2      001   World       2511  Wheat and products  2012                         2.94                           525.46                           66.81                            16.99
3      001   World       2511  Wheat and products  2013                         2.94                           524.38                           66.66                            16.94
4      001   World       2511  Wheat and products  2014                         2.93                           523.55                           66.75                            16.90
(320147, 9)
  m49_code      country  year  population
0      004  Afghanistan  2010  28284090.0
1      008      Albania  2010   2928720.0
2      004  Afghanistan  2011  29347710.0
3      008      Albania  2011   2911500.0
4      004  Afghanistan  2012  30560030.0
(2901, 4)
2026-11-05 18:25:29.721 | SUCCESS  | __main__:main:199 - FAOSTAT loading test completed
(.venv)
```

Next, it is helpful to use a tool like ms-toolsai.datawrangler (https://marketplace.visualstudio.com/items?itemName=ms-toolsai.datawrangler) to analyze the raw datasets to get an overview of their shape, structure and size.
This can also be done by writing a simple jupyter notebook and using the dataset.py functions to load and display some partial tables.
For that we need to setup our own python repo as an installed module so jupyter can access and use it: `source .venv/Scripts/activate && pip install -e .`
IMPORTANT: after any "pip install", restart the jupyter kernel or it won't see the new packages! (ModuleNotFoundError)

Run `notebooks/01-aw-all-raw.ipynb` first, which shows some overview of the raw datasets (TODO: same things in this file for the oghist and gdp),
then run `notebooks/01-aw-fao-filtered.ipynb` which shows our filtered/reshaped/processed imports (Also still a lot of TODOs)
