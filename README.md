# India–Nepal Border Trans-Smuggling Forecasting & Deployment Planner (2027)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/veerendranayak/border-smuggling-forecast/blob/main/border_smuggling_forecast_2027.ipynb)

A self-contained data science & forecasting worksheet that works seamlessly in **Google Colab** and **VS Code (Jupyter)**.

## Files Included
- `border_smuggling_forecast_2027.ipynb` — End-to-end Jupyter Notebook (EDA, `GradientBoostingRegressor` ML forecasting, configurable severity weights & risk labels, natural-language executive briefing sentences, visualizations, and Excel export).
- `border_smuggling_historical_2024_2026.csv` — 108 rows of historical monthly data (3 Bihar–Nepal check posts: **Raxaul**, **Jogbani**, **Bhimnagar** × 36 months, 2024–2026).
- `border_smuggling_worksheet_2027.xlsx` — Formatted 4-sheet Excel workbook ready to share:
  1. `Executive_Briefing_2027` — Plain-English sentence predictions & force deployment recommendations per peak window.
  2. `Forecast_2027_Detailed` — 36 monthly checkpost predictions, `%` influx vs baseline, weighted risk scores, labels, and per-month sentences.
  3. `Weights_and_2027_Config` — Item severity weights (`Arms=10`, `FICN=8`, `Drugs=6`, `Contraband=4`), risk thresholds, and 2027 event calendar.
  4. `Historical_Data_2024_2026` — Full 108-row historical dataset.

## Running in Google Colab (1-Click)
1. Click the **Open in Colab** badge above (or open [this link](https://colab.research.google.com/github/veerendranayak/border-smuggling-forecast/blob/main/border_smuggling_forecast_2027.ipynb)).
2. Click **Runtime → Run all**. The notebook automatically generates the 108-row baseline CSV if not uploaded, trains the ML models, renders all charts and briefing sentences, and downloads the updated `.xlsx` worksheet and `.csv` to your computer.

## Running in VS Code (Jupyter)
1. Clone this repository and open the folder in VS Code.
2. Open `border_smuggling_forecast_2027.ipynb` and select a Python environment with `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`, and `openpyxl`.
3. Click **Run All**. All charts render inline and `border_smuggling_worksheet_2027.xlsx` is updated locally.
