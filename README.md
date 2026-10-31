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

