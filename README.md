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

The committed `public/data/food_gdp_income.csv` was exported from downloads of 2026-12-22 and has 213,390 rows. The A1 notebooks used older downloads (206,292 rows).
The World Bank changes the file names inside its GDP zip between downloads. If `dataset.py` does not find them, adapt the three `GDP_...` file names there.

1. download the raw datasets and place them in `data/raw`
   Datasets to download are:
   - https://bulks-faostat.fao.org/production/FoodBalanceSheets_E_All_Data_(Normalized).zip (save it as `data/raw/FoodBalanceSheets_E_All_Data_Normalized.zip`)
   - https://www.fao.org/faostat/en/#definitions then click on the page on "Country/Region" and then on the download button, save it as `data/raw/FAOSTAT_data_country_region_11-6-2026.csv`. The site does not provide a deeplink for this download.
   - https://www.fao.org/faostat/en/#definitions then click on the page on "Item Group" and then on the download button, save it as `data/raw/FAOSTAT_data_item_group_11-6-2026.csv`. The site does not provide a deeplink for this download.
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

# Decision Records (ADRs)

After struggling with multiple possible choices for different inclusion criterias and which things to aggregate and which not, the question came up of how to deal with that?
The answer is decision records, and a decision tree.

## Decision Tree

1. Is the option even correct/applicable? Is it wrong? (Aggregates in the raw dataset for example) - Simply drop it.
2. Is the option defined by the Research Question? - Take it, else go on with the next steps. - Kind: Operationalization.
3. How much does it cost/increase the complexity, to keep two or more options? - Keep cheap extra options and decide at a later point, if possible let the user choose in an interactive visualization. If expensive to keep or to implement, drop it.
4. Will including additional options actually affect the results? - If not sure, compare the most plausible option with the others. If the outcomes are the same, drop them. If they are different, report and document that, then decide whether to include or drop them.
5. If an option seems to be "likely irrelevant", still document this decision/interpretation/choice.

## ADR format

We place it in `docs/decisions.md` and it looks like this, leaned on https://github.com/adr/madr/blob/develop/template/adr-template-bare-minimal.md (https://github.com/adr/madr), but compacted to oneliners in our case:

```md
## D#: Title
Options: A | B
Choice: ...
Reason: ...
Affects: ...
Checked: ...
```

Example:

```md
## D1: Mapping fiscal year to data year
Options: FY = Y+2 (GNI data year) | FY in force during Y
Choice: FY = Y+2
Reason: After some online research, we conclude that the actual data in these rows is collected within a calendar
        year X (for example 2015), and when this year is finished, it will become available for a dataset earliest
        in X+1 (2016), and the Fiscal Year therefore begins earliest in X+1 and has to end in X+2 (2016-2017),
        therefore the FY are always 2 ahead of the calendar years. (A FY is named after the year it ends in).
        However, this is not generally always reliable +2, it just happens to be the case for the data that we have.
        But, we have a simple evidence that we can use:
        OGHIST.xlsx: Sheet "Thresholds", Rows 6 and 7 are linking those calendar years with fiscal years.
Affects: "How rich was that country in that year" is answered correctly now, but "Which label did that country have in that year"
        might get skewed now sometimes. (Some countries had name changes over time, for example: Yugoslavia).
Checked: OGHIST "Thresholds" Rows 6+7
```


# G3: Interactive D3 visualization

React + Vite + D3 web app in `src/`. The code there is only setup with simple placeholder charts, the actual visualizations are still to be done by us.

```bash
pnpm install
pnpm dev        # http://localhost:5173
pnpm lint
pnpm build      # static site in dist/
pnpm preview    # serves dist/ locally
```

| Path | Purpose |
|---|---|
| `src/visualizations/index.js` | Lists paths and titles of our three visualizations |
| `src/visualizations/Visualization1.jsx` | Placeholder, pattern 1: D3 calculates scales, React renders the SVG |
| `src/visualizations/Visualization2.jsx` | Placeholder, pattern 2: D3 renders and animates inside a React `ref` |
| `src/visualizations/Visualization3.jsx` | Placeholder, table with facts about the dataset |
| `src/pages/Dashboard.jsx` | Landing page, shows all three with the `compact` prop for a simplified version |
| `src/pages/Layout.jsx` | Navigation around every page |
| `src/data/` | Loads and types the dataset CSV once; every visualization gets the rows as its `data` prop |
| `src/main.jsx` | App entry; its `d3-transition` import keeps `.transition()` working in the production build |
| `scripts/copy-dataset.mjs` | Copies the dataset into the web app (`pnpm data`) |

Routes: `/#/` is the dashboard, `/#/visualization-1` to `/#/visualization-3` are the single visualizations.

To update the dataset, run `python -m infovis.dataset` and then `pnpm data`. This copies `data/processed/food_gdp_income.csv` to `public/data/`,
from where it is included in the build. Commit that copy to publish it.

`dist/` uses relative URLs, so it can be served from any path of any static web server.

## Deployment to GitHub Pages

`.github/workflows/pages.yml` lints and builds every push, and publishes `main` to https://electrocnic.github.io/infovis/.

- One-time setup by the repo owner: Settings > Pages > Source: "GitHub Actions". The repo has to be public, or its owner needs a paid GitHub plan.
- The workflow does not run the Python part, it publishes the committed `public/data/food_gdp_income.csv`.
- The published page is public even if the repo is private, and so is the dataset. FAO and World Bank have to be credited as sources on the page (see the footer in `src/pages/Layout.jsx`).

# Use of AI

Everything up to and including commit `2172c88` was made without AI-generated content.
From then on, AI-generated commits have the title prefix `[AI]` and describe in the message body what was generated. All other commits are made by us without AI-generated code.
List them with `git log --grep='^\[AI\]'`.

| Commit title | Tool | Generated parts |
|---|---|---|
| `[AI] build: set up React + D3 app for G3` | Claude Code (Claude Opus 5.6) | `src/`, `scripts/`, `vite.config.js`, the `d3` and `d3-transition` dependencies and `data` script in `package.json`, `pnpm-lock.yaml`, the title in `index.html`, the README sections "G3: Interactive D3 visualization" and "Use of AI" |
| `[AI] ci: deploy to GitHub Pages` | Claude Code (Claude Opus 5.6) | `.github/workflows/pages.yml`, the README section "Deployment to GitHub Pages" |
| `[AI] feat: add routes for dashboard and three visualizations` | Claude Code (Claude Opus 5.6) | `react-router` dependency, `src/App.jsx`, `src/App.css`, `src/pages/`, the placeholders in `src/visualizations/`, the `compact` prop in `src/examples/D3RenderedBars.jsx`, the README text about routes |
| `[AI] fix: export dataset from the December downloads` | Claude Code (Claude Opus 5.6) | The three GDP zip file names in `infovis/dataset.py`. `public/data/food_gdp_income.csv` is the output of our own `infovis/dataset.py`, only the export was run by AI |
| `[AI] feat: use the dataset in the placeholder visualizations` | Claude Code (Claude Opus 5.6) | `src/data/useDataset.js`, the placeholder charts in `src/visualizations/` (they replace `src/examples/`), loading state and source credits in `src/App.jsx`, `src/App.css` and `src/pages/`, the README text about it and about the December downloads |

AI is used for setup, examples, DevOps, explanations and as a search engine. The design and implementation of the actual visualizations is our own work.
