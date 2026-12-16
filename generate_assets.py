"""Generate the historical CSV dataset and the Jupyter Notebook (.ipynb)
for the India-Nepal Border Trans-Smuggling Forecasting project.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import nbformat as nbf

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "border_smuggling_historical_2024_2026.csv"
NOTEBOOK_PATH = PROJECT_DIR / "border_smuggling_forecast_2027.ipynb"


def generate_historical_dataset() -> pd.DataFrame:
    """Create 3 years (2024-2026) x 12 months x 3 Bihar-Nepal check posts = 108 rows."""
    rng = np.random.default_rng(42)

    checkposts = {
        "Raxaul": {
            "ficn_base": 14,
            "arms_base": 9,
            "drugs_base": 12,
            "contraband_base": 24,
            "monsoon_contraband_mult": 0.85,
        },
        "Jogbani": {
            "ficn_base": 10,
            "arms_base": 6,
            "drugs_base": 16,
            "contraband_base": 20,
            "monsoon_contraband_mult": 0.90,
        },
        "Bhimnagar": {
            "ficn_base": 7,
            "arms_base": 5,
            "drugs_base": 9,
            "contraband_base": 14,
            "monsoon_contraband_mult": 1.25,  # riverine shift during monsoon
        },
    }

    weights = {"FICN": 8, "Arms": 10, "Drugs": 6, "Contraband": 4}
    month_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]

    rows = []
    for year in [2024, 2025, 2026]:
        year_growth = 1.0 + 0.05 * (year - 2024)  # modest 5% annual trend
        for month in range(1, 13):
            is_election = int(
                (year == 2024 and month in [4, 5])  # 2024 Lok Sabha Elections
                or (year == 2025 and month in [10, 11])  # 2025 Bihar Assembly Elections
            )
            is_by_election = int(
                (year == 2024 and month in [11])
                or (year == 2026 and month in [4, 10])
            )
            is_holi = int(month == 3)
            is_major_festival = int(month in [10, 11, 12])  # Diwali/Chhath/Year-end
            is_monsoon = int(month in [7, 8])

            events = []
            if is_election:
                events.append("General/Assembly Election")
            if is_by_election:
                events.append("By-Election")
            if is_holi:
                events.append("Holi Festival")
            if is_major_festival:
                events.append("Diwali/Chhath/Festive Season" if month in [10, 11] else "Year-End Festive Transit")
            if is_monsoon:
                events.append("Monsoon Season")
            active_events = ", ".join(events) if events else "Normal Period"

            for cp_name, cfg in checkposts.items():
                # FICN: strong surge during elections & by-elections
                ficn_mu = cfg["ficn_base"] * year_growth
                ficn_mu *= (1.0 + 1.45 * is_election + 0.85 * is_by_election + 0.18 * is_major_festival)
                ficn = max(1, int(round(rng.normal(ficn_mu, max(1.2, ficn_mu * 0.09)))))

                # Arms: strong surge during elections & by-elections
                arms_mu = cfg["arms_base"] * year_growth
                arms_mu *= (1.0 + 1.35 * is_election + 0.78 * is_by_election + 0.10 * is_monsoon)
                arms = max(1, int(round(rng.normal(arms_mu, max(1.0, arms_mu * 0.10)))))

                # Drugs: strong surge during Holi & festive months
                drugs_mu = cfg["drugs_base"] * year_growth
                drugs_mu *= (1.0 + 1.40 * is_holi + 0.62 * is_major_festival + 0.15 * is_by_election)
                drugs = max(1, int(round(rng.normal(drugs_mu, max(1.2, drugs_mu * 0.09)))))

                # Contraband: varies across festivals, Holi, and monsoon
                contra_mu = cfg["contraband_base"] * year_growth
                contra_mu *= (1.0 + 0.45 * is_major_festival + 0.25 * is_holi + 0.15 * is_election)
                if is_monsoon:
                    contra_mu *= cfg["monsoon_contraband_mult"]
                contraband = max(2, int(round(rng.normal(contra_mu, max(1.8, contra_mu * 0.10)))))

                total_incidents = ficn + arms + drugs + contraband
                weighted_score = (
                    ficn * weights["FICN"]
                    + arms * weights["Arms"]
                    + drugs * weights["Drugs"]
                    + contraband * weights["Contraband"]
                )

                if weighted_score >= 520:
                    risk_label = "Critical"
                elif weighted_score >= 380:
                    risk_label = "High"
                elif weighted_score >= 250:
                    risk_label = "Medium"
                else:
                    risk_label = "Low"

                rows.append(
                    {
                        "Date": f"{year}-{month:02d}-01",
                        "Year": year,
                        "Month": month,
                        "Month_Name": month_names[month - 1],
                        "Checkpost": cp_name,
                        "FICN_Incidents": ficn,
                        "Arms_Incidents": arms,
                        "Drugs_Incidents": drugs,
                        "Contraband_Incidents": contraband,
                        "Is_Election": is_election,
                        "Is_By_Election": is_by_election,
                        "Is_Holi": is_holi,
                        "Is_Major_Festival": is_major_festival,
                        "Is_Monsoon": is_monsoon,
                        "Active_Events": active_events,
                        "Total_Incidents": total_incidents,
                        "Weighted_Risk_Score": weighted_score,
                        "Risk_Label": risk_label,
                    }
                )

    df = pd.DataFrame(rows)
    df.to_csv(CSV_PATH, index=False)
    return df


def build_notebook() -> None:
    """Create the Colab + VS Code compatible Jupyter Notebook."""
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    nb.metadata["language_info"] = {"name": "python", "version": "3.12"}

    cells = []

    # Cell 1: Title & Overview
    cells.append(
        nbf.v4.new_markdown_cell(
            """# India–Nepal Border Trans-Smuggling Forecasting & Deployment Planner (2027)

**Environment:** Works seamlessly in both **Google Colab** and **VS Code (Jupyter)**.

### Objective
Analyze 3 years (2024–2026) of historical seizure/incident trends across three Bihar–Nepal exit/entry check posts (**Raxaul**, **Jogbani**, and **Bhimnagar**) covering four banned categories:
- **FICN** (Fake Indian Currency Notes) — spikes during **Elections & By-Elections**
- **Arms** — spikes during **Elections & By-Elections**
- **Drugs** — spikes during **Holi** & **Major Festivals**
- **Contraband Items** — varies seasonally across festivals and monsoon corridors

Using **supervised machine learning** (`scikit-learn` `GradientBoostingRegressor`) paired with **configurable item severity weights & risk labels**, this worksheet:
1. Forecasts monthly smuggling influx for **2027** across all three check posts.
2. Generates **plain-English executive prediction sentences** (with `%` influx above baseline, peak time ranges, key items, trigger events, and recommended force deployment strength).
3. Exports a formatted, multi-sheet **Excel Worksheet** (`border_smuggling_worksheet_2027.xlsx`) ready to share."""
        )
    )

    # Cell 2: Environment Setup (Colab + VS Code)
    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 1. Environment Detection & Package Setup (Google Colab + VS Code Compatible)
# ==============================================================================
import os
import sys
import math
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

IN_COLAB = "google.colab" in sys.modules
print(f"Running in: {'Google Colab' if IN_COLAB else 'Local / VS Code Jupyter'}")

# Ensure openpyxl is available in Colab (pandas, numpy, sklearn, matplotlib, seaborn are pre-installed)
if IN_COLAB:
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "openpyxl"])

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import KFold, cross_val_score
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 110

WORK_DIR = Path.cwd()
CSV_FILE = WORK_DIR / "border_smuggling_historical_2024_2026.csv"
EXCEL_OUTPUT = WORK_DIR / "border_smuggling_worksheet_2027.xlsx"
print(f"Working directory: {WORK_DIR}")"""
        )
    )

    # Cell 3: Configurable Weights, Thresholds & 2027 Event Calendar
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 2. Configurable Severity Weights, Risk Labels & 2027 Event Calendar
Adjust the weights, risk thresholds, or expected 2027 event months below and re-run the notebook to immediately update all forecasts, sentences, and the exported Excel worksheet."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 2. Configurable Weights, Risk Label Thresholds & 2027 Event Calendar
# ==============================================================================
ITEM_WEIGHTS = {
    "FICN": 8,        # High national-security & economic impact
    "Arms": 10,       # Highest security severity
    "Drugs": 6,       # High social/public-health impact
    "Contraband": 4,  # Commercial/customs smuggling
}

# Weighted Risk Score thresholds -> Risk Label & Force Deployment Recommendation
RISK_THRESHOLDS = [
    ("Critical", 520, "2.0x Strength (+100% reinforcement: additional frisking squads, dog squad & intel unit)"),
    ("High",     380, "1.5x Strength (+50% reinforcement: extra check-post shifts & mobile nakas)"),
    ("Medium",   250, "1.2x Strength (+20% heightened vigilance & targeted frisking)"),
    ("Low",        0, "1.0x Standard Strength (routine check-post & frisking deployment)"),
]

def assign_risk_label(score: float) -> str:
    for label, threshold, _ in RISK_THRESHOLDS:
        if score >= threshold:
            return label
    return "Low"

def assign_deployment(label: str) -> str:
    for lbl, _, rec in RISK_THRESHOLDS:
        if lbl == label:
            return rec
    return RISK_THRESHOLDS[-1][2]

# 2027 Forecast Calendar (Bihar–Nepal border assumptions — edit as needed)
FORECAST_YEAR = 2027
EVENT_CALENDAR_2027 = {
    1:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "Normal Period"},
    2:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "Normal Period"},
    3:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 1, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "Holi Festival"},
    4:  {"Is_Election": 0, "Is_By_Election": 1, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "By-Election"},
    5:  {"Is_Election": 0, "Is_By_Election": 1, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "By-Election"},
    6:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "Normal Period"},
    7:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 1, "Active_Events": "Monsoon Season"},
    8:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 1, "Active_Events": "Monsoon Season"},
    9:  {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 0, "Is_Monsoon": 0, "Active_Events": "Normal Period"},
    10: {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 1, "Is_Monsoon": 0, "Active_Events": "Diwali/Chhath/Festive Season"},
    11: {"Is_Election": 0, "Is_By_Election": 1, "Is_Holi": 0, "Is_Major_Festival": 1, "Is_Monsoon": 0, "Active_Events": "By-Election, Diwali/Chhath/Festive Season"},
    12: {"Is_Election": 0, "Is_By_Election": 0, "Is_Holi": 0, "Is_Major_Festival": 1, "Is_Monsoon": 0, "Active_Events": "Year-End Festive Transit"},
}

print("Configured Item Weights:", ITEM_WEIGHTS)"""
        )
    )

    # Cell 4: Load Historical Dataset (Local -> GitHub Raw URL -> Offline Fallback)
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 3. Load Historical Dataset (2024–2026)
Loads `border_smuggling_historical_2024_2026.csv` (108 rows: 3 Bihar–Nepal check posts × 36 months) from the local workspace in VS Code, or automatically fetches it directly from **GitHub** when opened in Google Colab (with an offline fallback generator only if GitHub is unreachable)."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 3. Load Historical Dataset (Local -> GitHub Raw CSV -> Offline Fallback)
# ==============================================================================
def build_default_historical_csv(target_path: Path) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    checkposts = {
        "Raxaul":    {"ficn_base": 14, "arms_base": 9, "drugs_base": 12, "contraband_base": 24, "monsoon_mult": 0.85},
        "Jogbani":   {"ficn_base": 10, "arms_base": 6, "drugs_base": 16, "contraband_base": 20, "monsoon_mult": 0.90},
        "Bhimnagar": {"ficn_base": 7,  "arms_base": 5, "drugs_base": 9,  "contraband_base": 14, "monsoon_mult": 1.25},
    }
    month_names = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
    ]
    rows = []
    for year in [2024, 2025, 2026]:
        yg = 1.0 + 0.05 * (year - 2024)
        for month in range(1, 13):
            is_el = int((year == 2024 and month in [4, 5]) or (year == 2025 and month in [10, 11]))
            is_by = int((year == 2024 and month == 11) or (year == 2026 and month in [4, 10]))
            is_ho = int(month == 3)
            is_fe = int(month in [10, 11, 12])
            is_mo = int(month in [7, 8])
            ev = []
            if is_el: ev.append("General/Assembly Election")
            if is_by: ev.append("By-Election")
            if is_ho: ev.append("Holi Festival")
            if is_fe: ev.append("Diwali/Chhath/Festive Season" if month in [10, 11] else "Year-End Festive Transit")
            if is_mo: ev.append("Monsoon Season")
            active = ", ".join(ev) if ev else "Normal Period"
            for cp, cfg in checkposts.items():
                ficn_mu = cfg["ficn_base"] * yg * (1.0 + 1.45 * is_el + 0.85 * is_by + 0.18 * is_fe)
                arms_mu = cfg["arms_base"] * yg * (1.0 + 1.35 * is_el + 0.78 * is_by + 0.10 * is_mo)
                drugs_mu = cfg["drugs_base"] * yg * (1.0 + 1.40 * is_ho + 0.62 * is_fe + 0.15 * is_by)
                contra_mu = cfg["contraband_base"] * yg * (1.0 + 0.45 * is_fe + 0.25 * is_ho + 0.15 * is_el)
                if is_mo:
                    contra_mu *= cfg["monsoon_mult"]
                ficn = max(1, int(round(rng.normal(ficn_mu, max(1.2, ficn_mu * 0.09)))))
                arms = max(1, int(round(rng.normal(arms_mu, max(1.0, arms_mu * 0.10)))))
                drugs = max(1, int(round(rng.normal(drugs_mu, max(1.2, drugs_mu * 0.09)))))
                contra = max(2, int(round(rng.normal(contra_mu, max(1.8, contra_mu * 0.10)))))
                score = ficn * ITEM_WEIGHTS["FICN"] + arms * ITEM_WEIGHTS["Arms"] + drugs * ITEM_WEIGHTS["Drugs"] + contra * ITEM_WEIGHTS["Contraband"]
                rows.append({
                    "Date": f"{year}-{month:02d}-01", "Year": year, "Month": month,
                    "Month_Name": month_names[month - 1], "Checkpost": cp,
                    "FICN_Incidents": ficn, "Arms_Incidents": arms,
                    "Drugs_Incidents": drugs, "Contraband_Incidents": contra,
                    "Is_Election": is_el, "Is_By_Election": is_by, "Is_Holi": is_ho,
                    "Is_Major_Festival": is_fe, "Is_Monsoon": is_mo, "Active_Events": active,
                    "Total_Incidents": ficn + arms + drugs + contra,
                    "Weighted_Risk_Score": score, "Risk_Label": assign_risk_label(score),
                })
    out_df = pd.DataFrame(rows)
    out_df.to_csv(target_path, index=False)
    return out_df

GITHUB_RAW_CSV_URL = (
    "https://raw.githubusercontent.com/veerendranayak/border-smuggling-forecast/"
    "main/border_smuggling_historical_2024_2026.csv"
)

if CSV_FILE.exists():
    df_hist = pd.read_csv(CSV_FILE)
    print(f"Loaded local historical CSV: {CSV_FILE} ({len(df_hist)} rows)")
else:
    try:
        df_hist = pd.read_csv(GITHUB_RAW_CSV_URL)
        df_hist.to_csv(CSV_FILE, index=False)
        print(f"Loaded historical CSV directly from GitHub ({len(df_hist)} rows):")
        print(f"  {GITHUB_RAW_CSV_URL}")
    except Exception as exc:
        print(f"Could not fetch CSV from GitHub ({exc}) — generating default 108-row dataset...")
        df_hist = build_default_historical_csv(CSV_FILE)
        print(f"Generated and saved: {CSV_FILE} ({len(df_hist)} rows)")

# Recompute Weighted Risk Score & Risk Label using current ITEM_WEIGHTS
df_hist["Weighted_Risk_Score"] = (
    df_hist["FICN_Incidents"] * ITEM_WEIGHTS["FICN"]
    + df_hist["Arms_Incidents"] * ITEM_WEIGHTS["Arms"]
    + df_hist["Drugs_Incidents"] * ITEM_WEIGHTS["Drugs"]
    + df_hist["Contraband_Incidents"] * ITEM_WEIGHTS["Contraband"]
)
df_hist["Risk_Label"] = df_hist["Weighted_Risk_Score"].apply(assign_risk_label)

print("\\nRisk Label Distribution (2024–2026):")
print(df_hist["Risk_Label"].value_counts().reindex(["Critical", "High", "Medium", "Low"], fill_value=0))
df_hist.head(9)"""
        )
    )

    # Cell 5: Exploratory Data Analysis Charts
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 4. Historical Trend Analysis (2024–2026)
Visualizing how **FICN & Arms** surge during election windows, **Drugs** surge during Holi and major festivals, and **Contraband** varies across seasons."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 4. Exploratory Data Analysis (Historical Patterns)
# ==============================================================================
fig, axes = plt.subplots(1, 2, figsize=(15, 5))

# Plot 1: Monthly average incidents by category across all check posts
monthly_avg = df_hist.groupby("Month")[
    ["FICN_Incidents", "Arms_Incidents", "Drugs_Incidents", "Contraband_Incidents"]
].mean()
monthly_avg.index = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly_avg.rename(columns={
    "FICN_Incidents": "FICN",
    "Arms_Incidents": "Arms",
    "Drugs_Incidents": "Drugs",
    "Contraband_Incidents": "Contraband",
}).plot(kind="line", marker="o", linewidth=2.2, ax=axes[0])
axes[0].set_title("Historical Monthly Average Incidents by Category (2024–2026)", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Month")
axes[0].set_ylabel("Avg Monthly Incidents per Checkpost")
axes[0].legend(title="Category")

# Plot 2: Event Impact Comparison
event_groups = {
    "Normal Period": df_hist[df_hist["Active_Events"] == "Normal Period"],
    "Holi": df_hist[df_hist["Is_Holi"] == 1],
    "By-Election": df_hist[df_hist["Is_By_Election"] == 1],
    "Election": df_hist[df_hist["Is_Election"] == 1],
    "Major Festival": df_hist[df_hist["Is_Major_Festival"] == 1],
    "Monsoon": df_hist[df_hist["Is_Monsoon"] == 1],
}
impact_df = pd.DataFrame({
    k: v[["FICN_Incidents", "Arms_Incidents", "Drugs_Incidents", "Contraband_Incidents"]].mean()
    for k, v in event_groups.items()
}).T
impact_df.rename(columns={
    "FICN_Incidents": "FICN", "Arms_Incidents": "Arms",
    "Drugs_Incidents": "Drugs", "Contraband_Incidents": "Contraband",
}).plot(kind="bar", ax=axes[1], width=0.75)
axes[1].set_title("Average Smuggling Volume by Event Type", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Event / Period")
axes[1].set_ylabel("Avg Incidents per Checkpost-Month")
axes[1].tick_params(axis="x", rotation=25)
axes[1].legend(title="Category")

plt.tight_layout()
plt.show()"""
        )
    )

    # Cell 6: ML Model Training & Evaluation
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 5. Supervised ML Forecasting Model (`GradientBoostingRegressor`)
We train four dedicated `GradientBoostingRegressor` models (one each for **FICN**, **Arms**, **Drugs**, and **Contraband**) using:
- Checkpost identity (`Raxaul`, `Jogbani`, `Bhimnagar`)
- Time & cyclical seasonality (`Year`, `Month_Sin`, `Month_Cos`)
- Event indicators (`Is_Election`, `Is_By_Election`, `Is_Holi`, `Is_Major_Festival`, `Is_Monsoon`)

We validate each model using 5-fold cross-validation (`MAE` and `R²`) before generating the **2027** monthly predictions."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 5. Feature Engineering, Model Training & Cross-Validation
# ==============================================================================
CHECKPOSTS = ["Raxaul", "Jogbani", "Bhimnagar"]
TARGETS = {
    "FICN": "FICN_Incidents",
    "Arms": "Arms_Incidents",
    "Drugs": "Drugs_Incidents",
    "Contraband": "Contraband_Incidents",
}

def prepare_features(df_in: pd.DataFrame) -> pd.DataFrame:
    X = pd.DataFrame(index=df_in.index)
    X["Year"] = df_in["Year"]
    X["Month_Sin"] = np.sin(2 * np.pi * df_in["Month"] / 12.0)
    X["Month_Cos"] = np.cos(2 * np.pi * df_in["Month"] / 12.0)
    X["Is_Election"] = df_in["Is_Election"]
    X["Is_By_Election"] = df_in["Is_By_Election"]
    X["Is_Holi"] = df_in["Is_Holi"]
    X["Is_Major_Festival"] = df_in["Is_Major_Festival"]
    X["Is_Monsoon"] = df_in["Is_Monsoon"]
    for cp in CHECKPOSTS:
        X[f"CP_{cp}"] = (df_in["Checkpost"] == cp).astype(int)
    return X

X_train = prepare_features(df_hist)
models = {}
eval_rows = []
feature_importances = {}

kf = KFold(n_splits=5, shuffle=True, random_state=42)

for short_name, col_name in TARGETS.items():
    y = df_hist[col_name].values
    model = GradientBoostingRegressor(
        n_estimators=140,
        learning_rate=0.06,
        max_depth=3,
        random_state=42,
    )
    cv_r2 = cross_val_score(model, X_train, y, cv=kf, scoring="r2").mean()
    cv_mae = -cross_val_score(model, X_train, y, cv=kf, scoring="neg_mean_absolute_error").mean()

    model.fit(X_train, y)
    models[short_name] = model
    feature_importances[short_name] = pd.Series(model.feature_importances_, index=X_train.columns)
    eval_rows.append({
        "Target": short_name,
        "CV_R2": round(cv_r2, 3),
        "CV_MAE_Incidents": round(cv_mae, 2),
        "Train_MAE": round(mean_absolute_error(y, model.predict(X_train)), 2),
    })

eval_df = pd.DataFrame(eval_rows)
print("5-Fold Cross-Validation Performance:")
display(eval_df)"""
        )
    )

    # Cell 7: Generate 2027 Forecast & Compute % Influx vs Baseline
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 6. Generate 2027 Monthly Forecasts & Weighted Risk Labels
We predict all 12 months of **2027** across **Raxaul**, **Jogbani**, and **Bhimnagar** (36 rows), apply the configured **item weights** to compute `Weighted_Risk_Score` and `Risk_Label`, and calculate the **% influx above each check post's normal baseline**."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 6. Forecast 2027 Across All 3 Check Posts (36 Rows)
# ==============================================================================
MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

# Compute each checkpost's historical "Normal Period" baseline for % influx calculation
normal_hist = df_hist[df_hist["Active_Events"] == "Normal Period"]
baselines = normal_hist.groupby("Checkpost")[
    ["FICN_Incidents", "Arms_Incidents", "Drugs_Incidents", "Contraband_Incidents", "Weighted_Risk_Score"]
].mean()

future_rows = []
for month in range(1, 13):
    ev = EVENT_CALENDAR_2027[month]
    for cp in CHECKPOSTS:
        future_rows.append({
            "Date": f"{FORECAST_YEAR}-{month:02d}-01",
            "Year": FORECAST_YEAR,
            "Month": month,
            "Month_Name": MONTH_NAMES[month - 1],
            "Checkpost": cp,
            "Is_Election": ev["Is_Election"],
            "Is_By_Election": ev["Is_By_Election"],
            "Is_Holi": ev["Is_Holi"],
            "Is_Major_Festival": ev["Is_Major_Festival"],
            "Is_Monsoon": ev["Is_Monsoon"],
            "Active_Events": ev["Active_Events"],
        })

df_forecast = pd.DataFrame(future_rows)
X_future = prepare_features(df_forecast)

for short_name, col_name in TARGETS.items():
    preds = np.clip(np.round(models[short_name].predict(X_future)), 1, None).astype(int)
    df_forecast[f"Pred_{short_name}"] = preds

df_forecast["Pred_Total_Incidents"] = (
    df_forecast["Pred_FICN"]
    + df_forecast["Pred_Arms"]
    + df_forecast["Pred_Drugs"]
    + df_forecast["Pred_Contraband"]
)
df_forecast["Weighted_Risk_Score"] = (
    df_forecast["Pred_FICN"] * ITEM_WEIGHTS["FICN"]
    + df_forecast["Pred_Arms"] * ITEM_WEIGHTS["Arms"]
    + df_forecast["Pred_Drugs"] * ITEM_WEIGHTS["Drugs"]
    + df_forecast["Pred_Contraband"] * ITEM_WEIGHTS["Contraband"]
)
df_forecast["Risk_Label"] = df_forecast["Weighted_Risk_Score"].apply(assign_risk_label)
df_forecast["Recommended_Deployment"] = df_forecast["Risk_Label"].apply(assign_deployment)

# Calculate % influx vs normal baseline (overall weighted risk & per item)
def calc_influx_pct(row, col_pred, col_base):
    base_val = baselines.loc[row["Checkpost"], col_base]
    return round(((row[col_pred] - base_val) / base_val) * 100.0, 1)

df_forecast["Overall_Influx_Pct"] = df_forecast.apply(
    lambda r: calc_influx_pct(r, "Weighted_Risk_Score", "Weighted_Risk_Score"), axis=1
)
df_forecast["FICN_Influx_Pct"] = df_forecast.apply(
    lambda r: calc_influx_pct(r, "Pred_FICN", "FICN_Incidents"), axis=1
)
df_forecast["Arms_Influx_Pct"] = df_forecast.apply(
    lambda r: calc_influx_pct(r, "Pred_Arms", "Arms_Incidents"), axis=1
)
df_forecast["Drugs_Influx_Pct"] = df_forecast.apply(
    lambda r: calc_influx_pct(r, "Pred_Drugs", "Drugs_Incidents"), axis=1
)
df_forecast["Contraband_Influx_Pct"] = df_forecast.apply(
    lambda r: calc_influx_pct(r, "Pred_Contraband", "Contraband_Incidents"), axis=1
)

# Determine top surging features for each row
def get_top_drivers(row):
    item_pcts = {
        "FICN": row["FICN_Influx_Pct"],
        "Arms": row["Arms_Influx_Pct"],
        "Drugs": row["Drugs_Influx_Pct"],
        "Contraband": row["Contraband_Influx_Pct"],
    }
    sorted_items = sorted(item_pcts.items(), key=lambda x: x[1], reverse=True)
    # Pick items with >= 25% surge, or top 2 if none
    surging = [f"{k} (+{v:.0f}%)" for k, v in sorted_items if v >= 25]
    if not surging:
        surging = [f"{k} ({v:+.0f}%)" for k, v in sorted_items[:2]]
    return ", ".join(surging[:3])

df_forecast["Top_Surging_Items"] = df_forecast.apply(get_top_drivers, axis=1)

# Per-row natural language sentence
def build_row_sentence(row) -> str:
    sign = "rise" if row["Overall_Influx_Pct"] >= 0 else "dip"
    pct_abs = abs(row["Overall_Influx_Pct"])
    event_clause = (
        f"driven by {row['Active_Events']}"
        if row["Active_Events"] != "Normal Period"
        else "under routine border conditions"
    )
    return (
        f"In {row['Month_Name']} {row['Year']}, the {row['Checkpost']} exit/entry point is predicted "
        f"to see a {pct_abs:.0f}% {sign} in overall weighted smuggling influx ({event_clause}), "
        f"led by {row['Top_Surging_Items']}, placing it at {row['Risk_Label'].upper()} risk — "
        f"recommend {row['Recommended_Deployment']}."
    )

df_forecast["Prediction_Sentence"] = df_forecast.apply(build_row_sentence, axis=1)

print(f"2027 Forecast Risk Distribution ({len(df_forecast)} checkpost-months):")
print(df_forecast["Risk_Label"].value_counts().reindex(["Critical", "High", "Medium", "Low"], fill_value=0))
df_forecast[["Month_Name", "Checkpost", "Pred_FICN", "Pred_Arms", "Pred_Drugs", "Pred_Contraband", "Weighted_Risk_Score", "Overall_Influx_Pct", "Risk_Label"]].head(12)"""
        )
    )

    # Cell 8: Executive Natural-Language Briefing (Grouped Peak Windows)
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 7. Natural-Language Executive Briefing (Peak Windows & Deployment Plan)
Instead of raw tables alone, this section groups consecutive elevated-risk months into actionable **time-range sentences** per exit/entry point — directly answering *when* and *where* to deploy extra strength in 2027."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 7. Executive Natural-Language Prediction Sentences (Grouped by Peak Windows)
# ==============================================================================
def build_executive_briefing(df_f: pd.DataFrame) -> pd.DataFrame:
    briefing_rows = []
    priority_rank = {"Critical": 1, "High": 2, "Medium": 3, "Low": 4}

    for cp in CHECKPOSTS:
        cp_df = df_f[df_f["Checkpost"] == cp].sort_values("Month").reset_index(drop=True)
        # Identify true surge months (>= 25% above this checkpost's own normal baseline)
        elevated = cp_df[cp_df["Overall_Influx_Pct"] >= 25.0]

        def event_regime(row):
            if row["Is_Election"] or row["Is_By_Election"]:
                return "Election"
            if row["Is_Holi"]:
                return "Holi"
            if row["Is_Major_Festival"]:
                return "Festival"
            if row["Is_Monsoon"]:
                return "Monsoon"
            return "Other"

        # Group consecutive surge months that share the same primary event regime
        windows = []
        current_group = []
        for _, row in elevated.iterrows():
            if (
                not current_group
                or (
                    row["Month"] == current_group[-1]["Month"] + 1
                    and event_regime(row) == event_regime(current_group[-1])
                )
            ):
                current_group.append(row)
            else:
                windows.append(current_group)
                current_group = [row]
        if current_group:
            windows.append(current_group)

        for grp in windows:
            grp_df = pd.DataFrame(grp)
            start_m = grp_df.iloc[0]["Month_Name"]
            end_m = grp_df.iloc[-1]["Month_Name"]
            period_str = f"{start_m} {FORECAST_YEAR}" if start_m == end_m else f"{start_m}–{end_m} {FORECAST_YEAR}"

            avg_influx = grp_df["Overall_Influx_Pct"].mean()
            peak_influx = grp_df["Overall_Influx_Pct"].max()
            # Pick highest risk label in window
            worst_label = sorted(grp_df["Risk_Label"].unique(), key=lambda l: priority_rank[l])[0]
            deployment = assign_deployment(worst_label)

            # Determine dominant items across the window
            item_means = {
                "FICN": grp_df["FICN_Influx_Pct"].mean(),
                "Arms": grp_df["Arms_Influx_Pct"].mean(),
                "Drugs": grp_df["Drugs_Influx_Pct"].mean(),
                "Contraband": grp_df["Contraband_Influx_Pct"].mean(),
            }
            top_items = [k for k, v in sorted(item_means.items(), key=lambda x: x[1], reverse=True) if v >= 20]
            if not top_items:
                top_items = [max(item_means, key=item_means.get)]
            if len(top_items) == 1:
                items_phrase = f"{top_items[0]} (+{item_means[top_items[0]]:.0f}%)"
            elif len(top_items) == 2:
                items_phrase = f"{top_items[0]} (+{item_means[top_items[0]]:.0f}%) and {top_items[1]} (+{item_means[top_items[1]]:.0f}%)"
            else:
                items_phrase = (
                    ", ".join(f"{k} (+{item_means[k]:.0f}%)" for k in top_items[:-1])
                    + f", and {top_items[-1]} (+{item_means[top_items[-1]]:.0f}%)"
                )

            events_list = []
            for e in grp_df["Active_Events"].unique():
                if e != "Normal Period":
                    for part in e.split(", "):
                        if part not in events_list:
                            events_list.append(part)
            events_str = ", ".join(events_list) if events_list else "Seasonal Transit"

            sentence = (
                f"In {FORECAST_YEAR}, there is a prediction that the {cp} exit/entry point will experience "
                f"an average +{avg_influx:.0f}% (peak +{peak_influx:.0f}%) influx in weighted trans-smuggling "
                f"activity during {period_str}, primarily in {items_phrase}, driven by {events_str}. "
                f"Risk Level: {worst_label.upper()}. Recommended Action: Deploy {deployment}."
            )

            briefing_rows.append({
                "Checkpost": cp,
                "Peak_Time_Range": period_str,
                "Peak_Risk_Level": worst_label,
                "Avg_Influx_Pct": round(avg_influx, 1),
                "Primary_Features": ", ".join(top_items),
                "Trigger_Events": events_str,
                "Deployment_Recommendation": deployment,
                "Executive_Prediction_Sentence": sentence,
            })

    return pd.DataFrame(briefing_rows)

df_briefing = build_executive_briefing(df_forecast)

print("=" * 95)
print(f"EXECUTIVE INTELLIGENCE BRIEFING — INDIA–NEPAL BORDER SMUGGLING FORECAST ({FORECAST_YEAR})")
print("=" * 95)
for idx, row in df_briefing.iterrows():
    print(f"\\n[{idx + 1}] {row['Checkpost'].upper()} | {row['Peak_Time_Range']} | {row['Peak_Risk_Level'].upper()} RISK")
    print(f"    {row['Executive_Prediction_Sentence']}")"""
        )
    )

    # Cell 9: Forecast Visualizations (Heatmap + Breakdown + Feature Importance)
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 8. 2027 Forecast Visualizations & Feature Importance
Visual overview of **where** and **when** high-risk windows occur in 2027, plus which features drive each ML model's predictions."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 8. Forecast Heatmap, Monthly Breakdown & Feature Importance Charts
# ==============================================================================
fig, axes = plt.subplots(1, 2, figsize=(16, 5.2))

# Chart 1: 2027 Monthly Weighted Risk Score Heatmap
heatmap_data = df_forecast.pivot(index="Checkpost", columns="Month", values="Weighted_Risk_Score")
heatmap_data = heatmap_data.reindex(CHECKPOSTS)
heatmap_data.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt=".0f",
    cmap="YlOrRd",
    linewidths=0.5,
    cbar_kws={"label": "Weighted Risk Score"},
    ax=axes[0],
)
axes[0].set_title(f"{FORECAST_YEAR} Monthly Weighted Risk Score Heatmap by Checkpost", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Month (2027)")
axes[0].set_ylabel("Exit / Entry Point")

# Chart 2: Total Predicted Monthly Incidents by Category (All Checkposts Combined)
monthly_pred = df_forecast.groupby("Month")[["Pred_FICN", "Pred_Arms", "Pred_Drugs", "Pred_Contraband"]].sum()
monthly_pred.index = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly_pred.rename(columns={
    "Pred_FICN": "FICN", "Pred_Arms": "Arms", "Pred_Drugs": "Drugs", "Pred_Contraband": "Contraband"
}).plot(kind="bar", stacked=True, ax=axes[1], width=0.72)
axes[1].set_title(f"{FORECAST_YEAR} Predicted Total Smuggling Volume by Month", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Month (2027)")
axes[1].set_ylabel("Predicted Total Incidents (All 3 Checkposts)")
axes[1].tick_params(axis="x", rotation=0)
axes[1].legend(title="Category")

plt.tight_layout()
plt.show()

# Chart 3: Feature Importance across the 4 ML Models
fi_df = pd.DataFrame(feature_importances)
fi_df.plot(kind="barh", figsize=(10, 5.5), width=0.78)
plt.title("ML Feature Importance by Smuggling Category (GradientBoostingRegressor)", fontsize=12, fontweight="bold")
plt.xlabel("Relative Feature Importance")
plt.ylabel("Model Feature")
plt.legend(title="Target Category", loc="lower right")
plt.tight_layout()
plt.show()"""
        )
    )

    # Cell 10: Export Multi-Sheet Formatted Excel Workbook
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 9. Export Multi-Sheet Excel Worksheet (`border_smuggling_worksheet_2027.xlsx`)
Generates a clean, shareable Excel workbook with 4 tabs:
1. **`Executive_Briefing_2027`** — Natural-language sentence predictions & deployment recommendations
2. **`Forecast_2027_Detailed`** — All 36 checkpost-month predictions, `%` influx, risk scores & sentences
3. **`Weights_and_2027_Config`** — Editable item weights, risk thresholds & 2027 event calendar
4. **`Historical_Data_2024_2026`** — All 108 historical data rows"""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 9. Export Styled Multi-Sheet Excel Workbook
# ==============================================================================
weights_cfg_df = pd.DataFrame([
    {"Feature": k, "Severity_Weight": v, "Notes": "Edit weight in notebook cell 2 to recalculate risk scores"}
    for k, v in ITEM_WEIGHTS.items()
])
thresholds_cfg_df = pd.DataFrame([
    {"Risk_Label": lbl, "Min_Weighted_Score": thr, "Recommended_Deployment": rec}
    for lbl, thr, rec in RISK_THRESHOLDS
])
calendar_cfg_df = pd.DataFrame([
    {"Month": m, "Month_Name": MONTH_NAMES[m - 1], **cfg}
    for m, cfg in EVENT_CALENDAR_2027.items()
])

with pd.ExcelWriter(EXCEL_OUTPUT, engine="openpyxl") as writer:
    df_briefing.to_excel(writer, sheet_name="Executive_Briefing_2027", index=False)
    df_forecast.to_excel(writer, sheet_name="Forecast_2027_Detailed", index=False)

    # Write config tables neatly stacked on Weights_and_2027_Config
    weights_cfg_df.to_excel(writer, sheet_name="Weights_and_2027_Config", index=False, startrow=0)
    thresholds_cfg_df.to_excel(writer, sheet_name="Weights_and_2027_Config", index=False, startrow=len(weights_cfg_df) + 3)
    calendar_cfg_df.to_excel(writer, sheet_name="Weights_and_2027_Config", index=False, startrow=len(weights_cfg_df) + len(thresholds_cfg_df) + 6)

    df_hist.to_excel(writer, sheet_name="Historical_Data_2024_2026", index=False)

# Apply clean styling with openpyxl
wb = openpyxl.load_workbook(EXCEL_OUTPUT)
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=10)
thin_border = Border(
    left=Side(style="thin", color="D9D9D9"),
    right=Side(style="thin", color="D9D9D9"),
    top=Side(style="thin", color="D9D9D9"),
    bottom=Side(style="thin", color="D9D9D9"),
)
risk_fills = {
    "Critical": PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
    "High":     PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"),
    "Medium":   PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid"),
    "Low":      PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
}

for ws in wb.worksheets:
    ws.views.sheetView[0].showGridLines = True
    # Style header row(s)
    for row in ws.iter_rows():
        first_val = str(row[0].value or "")
        is_header = row[0].row == 1 or first_val in ("Feature", "Risk_Label", "Month")
        for cell in row:
            if cell.value is not None:
                cell.border = thin_border
                if is_header:
                    cell.fill = header_fill
                    cell.font = header_font
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                else:
                    cell.alignment = Alignment(vertical="top", wrap_text=True)
                    if str(cell.value) in risk_fills:
                        cell.fill = risk_fills[str(cell.value)]
                        cell.font = Font(bold=True)

    # Auto-fit column widths with sensible caps
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        header_text = str(col[0].value or "")
        if "Sentence" in header_text or "Recommendation" in header_text or "Deployment" in header_text:
            ws.column_dimensions[col_letter].width = 58
        else:
            ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 32)

    ws.freeze_panes = "A2"

wb.save(EXCEL_OUTPUT)
print(f"Successfully exported formatted Excel worksheet: {EXCEL_OUTPUT}")"""
        )
    )

    # Cell 11: Optional Colab Auto-Download Cell
    cells.append(
        nbf.v4.new_markdown_cell(
            """## 10. Download Worksheet (Google Colab Helper)
When running in **Google Colab**, execute this cell to download the generated Excel worksheet and CSV directly to your computer. In **VS Code**, the files are already saved in your local project folder."""
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# ==============================================================================
# 10. Colab File Download Helper (Safe No-Op in VS Code)
# ==============================================================================
if IN_COLAB:
    from google.colab import files
    files.download(str(EXCEL_OUTPUT))
    files.download(str(CSV_FILE))
else:
    print("Files saved locally in your workspace:")
    print(f"  - Excel Worksheet : {EXCEL_OUTPUT}")
    print(f"  - Historical CSV  : {CSV_FILE}")"""
        )
    )

    nb["cells"] = cells
    with open(NOTEBOOK_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Created notebook: {NOTEBOOK_PATH}")


if __name__ == "__main__":
    df = generate_historical_dataset()
    print(f"Generated CSV with {len(df)} rows: {CSV_PATH}")
    build_notebook()
