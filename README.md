# Food Plant Experiment & Causal Analysis

**Jaipur Frozen Foods Pvt. Ltd.** — End-to-end A/B experiment design, causal inference (Difference-in-Differences), heterogeneous segmentation, and CUPED variance reduction across 300,000 production records and 18,000 experiment batches.

## Repository Contents
- **[experiment_design_document.md](experiment_design_document.md)** — Pre-registered A/B test design: hypotheses, primary & guardrail metric hierarchy, randomization protocol, and power analysis.
- **[food_plant_causal_analysis.ipynb](food_plant_causal_analysis.ipynb)** — Executed Python analysis notebook covering:
  - 300k-row data audit & cleaning (supplier normalization, mixed kg/g unit remediation, Night-shift moisture MNAR audit)
  - Power analysis & power curves
  - A/B experiment analysis (SRM check, SMD balance Love plot, Welch's *t*-test & 2,000-resample Bootstrap 95% CIs, guardrails)
  - Difference-in-Differences (TWFE DiD) against Udaipur control region + parallel-trends event study
  - Segmented treatment effects (Line, Shift, SKU, Supplier) with Holm-Bonferroni correction
  - CUPED & OLS regression adjustment variance reduction
- **[decision_memo.md](decision_memo.md)** — One-page executive decision memo with **GO (Staged Rollout)** recommendation and causal validity risks.
- **[generate_data.py](generate_data.py)** — Reproducible synthetic data generator (`data/plant_production_records.csv` and `data/experiment_ab_data.csv`).
- **[build_notebook.py](build_notebook.py)** — Script to regenerate `food_plant_causal_analysis.ipynb`.

## Reproducing Locally
```bash
python -m venv .venv
# Activate .venv and install dependencies:
pip install numpy pandas scipy statsmodels matplotlib seaborn jupyter nbformat nbconvert ipykernel

# Generate the 300k-row plant dataset and 18k-row A/B dataset:
python generate_data.py

# Execute the notebook:
jupyter nbconvert --to notebook --execute --inplace food_plant_causal_analysis.ipynb
```
