# Women's Work and Fertility, 2000 to 2023

DATASCI 350 final project. Since 2000, has rising female labour force
participation gone along with falling fertility, and does that relationship
differ by region and income level?

**Authors:** Nathaniel Schrader, Aixmar Parra, John Wei, Andrey Kosygin

## Data

World Bank World Development Indicators, pulled from the World Bank API:

| Indicator | Code | Meaning |
|---|---|---|
| Female labour force participation | `SL.TLF.CACT.FE.ZS` | % of women 15+ working or looking for work (modelled ILO estimate) |
| Fertility rate | `SP.DYN.TFRT.IN` | Births per woman |

Plus the World Bank country list (region and income group), which we use to
drop regional aggregates. Coverage: 217 countries, 2000 to 2023.

## Repository layout

| Path | What it does |
|---|---|
| `scripts/pull_data.py` | Calls the World Bank API once and saves the responses to `data/raw/` |
| `data/raw/` | The committed data snapshot (raw JSON plus `indicators.csv` and `countries.csv`) |
| `report.qmd` | The Quarto report. Reads only `data/raw/`, never the API |
| `requirements.txt` | Python packages, pinned to exact versions |
| `Dockerfile` | Builds an Ubuntu 24.04 image with Python, Quarto 1.10.18 and the packages, then renders the report |
| `.dockerignore`, `.gitattributes` | Keep the build context small and line endings Linux-style |

## Reproduce the report

You need Docker and nothing else. Run these from the top folder of the repository:

```bash
docker build -t datasci350-project .
docker run --rm -v "$(pwd)/output:/project/output" datasci350-project
```

The rendered report appears at `output/report.html`. The first build takes
several minutes because it downloads Ubuntu, Quarto and the Python packages.

The report renders from the committed snapshot, so it needs no internet
connection at render time and gives the same result on any machine.

## Re-pulling the data (optional)

You don't need to do this to reproduce the report. To refresh the snapshot,
you need Python 3.11+:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/pull_data.py
```

Re-pulling may change the numbers, because the World Bank revises its
estimates. Commit the new files in `data/raw/` if you do.
