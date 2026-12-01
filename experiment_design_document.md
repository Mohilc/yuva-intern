# Experiment Design Document: Dynamic Steam-Blanching & Flash-Chill Valve Control

**Organization:** Jaipur Frozen Foods Pvt. Ltd. (Jaipur Plant — Lines A, B, C)  
**Author:** Data Science & Causal Inference Team  
**Date:** December 1, 2026  

---

## 1. Background & Objective
Following an un-experimented process change in Q4 (September 2026) whose claimed gains were confounded by seasonal cooling, leadership requires a **rigorous randomized controlled A/B test** before rolling out the next major initiative: **Dynamic Steam-Blanching & Flash-Chill Valve Control** across Jaipur's three IQF production lines (`Line_A`, `Line_B`, `Line_C`).

The initiative dynamically adjusts blanching steam pressure and flash-chill valve dwell time based on incoming raw material lot characteristics to minimize moisture loss and ice-crystal damage without degrading food safety or throughput.

---

## 2. Hypotheses
- **Null Hypothesis ($H_0$):** Dynamic Steam-Blanching & Flash-Chill Valve Control has **no effect** on mean batch process yield compared to the standard static protocol:
  $$H_0: \mu_{\text{Treatment}} - \mu_{\text{Control}} = 0$$
- **Alternative Hypothesis ($H_1$):** The new protocol changes mean batch process yield (two-sided test to detect either improvement or unintended yield loss):
  $$H_1: \mu_{\text{Treatment}} - \mu_{\text{Control}} \neq 0$$

---

## 3. Metric Hierarchy

### 3.1 Primary Metric
- **Process Yield (%):**
  $$\text{Process Yield (\%)} = \frac{\text{Good Frozen Output (kg)}}{\text{Raw Material Input (kg)}} \times 100$$
- **Why Process Yield over Wastage % or Quality Rejection Rate?**
  1. **Direct Unit Economics:** Process yield captures both physical trim/spillage losses *and* dehydration/moisture-loss shrinkage during blanching and blast freezing—making it the single most comprehensive measure of edible salable output per kg of raw produce.
  2. **Continuous & High Statistical Power:** Unlike binary `quality_rejected` (~3.6% base rate), continuous `process_yield_pct` ($\sigma \approx 2.755\text{ pp}$) provides substantially higher statistical power per batch.
  3. **Complementary Coverage:** Wastage and quality rejections are tracked as **guardrails** so yield cannot be artificially inflated by passing defective product.

### 3.2 Guardrail Metrics & Acceptance Thresholds
| Guardrail Metric | Definition | Acceptance Criterion (Non-Inferiority / Safety) |
| :--- | :--- | :--- |
| **Wastage Percentage (%)** | $\frac{\text{Wastage (kg)}}{\text{Raw Input (kg)}} \times 100$ | Must **not increase** (upper 95% CI $\le +0.20\text{ pp}$) |
| **Quality Rejection Rate** | Share of batches failing QC (`quality_rejected = 1`) | Must **not increase** by $> +0.50\text{ pp}$ (upper 95% CI $\le +0.005$) |
| **Line Throughput (kg/hr)** | Effective processing speed per line | Must **not decrease** by $> 2\%$ ($\ge -25\text{ kg/hr}$) |
| **Energy Intensity (kWh/ton)** | Refrigeration & steam energy per ton output | Must **not increase** by $> 3\%$ ($\le +4.3\text{ kWh/ton}$) |

---

## 4. Experimental Design & Randomization Protocol
- **Unit of Randomization:** Individual production batch (`batch_id`), randomized **50/50** (`Control` vs. `Treatment`) at batch scheduling time.
- **Scope:** All 3 production lines (`Line_A`, `Line_B`, `Line_C`), all 3 shifts (`Morning`, `Evening`, `Night`), and all 5 IQF SKUs (`Green_Peas_IQF`, `Sweet_Corn_IQF`, `Mixed_Veg_IQF`, `Paneer_Cubes_IQF`, `Aloo_Tikki_Frozen`).
- **Washout / Carryover Mitigation (SUTVA):** A 3-minute automated line purge/stabilization buffer is enforced between consecutive batches when switching valve control modes to prevent thermal carryover between Control and Treatment batches.
- **Data Quality Safeguards:**
  - All scale weights are ingested in standardized **kg** (remediating historical kg/g unit mixing).
  - Supplier IDs are mapped to **5 canonical supplier codes** at intake.
  - Because historical `moisture_pct` was missing for **90.09%** of Night-shift batches, moisture is **not** used as a gating covariate or naive filter; instead, shift-stratified monitoring and pre-period batch yield (`pre_yield_pct`) are recorded for every batch.

---

## 5. Power Analysis & Sample Size Calculation
Using Jaipur's recent 3-month cleaned baseline (`2026-09-01` to `2026-11-30`, $N = 44,961$ batches):
- **Baseline Mean ($\mu_0$):** $85.917\%$
- **Baseline Standard Deviation ($\sigma_0$):** $2.755\text{ pp}$
- **Average Daily Volume (Jaipur):** $494.1\text{ batches/day}$ across 3 lines
- **Significance Level ($\alpha$):** $0.05$ (two-sided)
- **Target Power ($1 - \beta$):** $0.80$
- **Minimum Detectable Effect (MDE):** $+0.80\text{ pp}$ (standardized effect size Cohen's $d = 0.80 / 2.755 = 0.2904$)

| MDE (pp) | Cohen's $d$ | Required $n$ per Arm | Total $N$ | Min. Duration (Jaipur) |
| :---: | :---: | :---: | :---: | :---: |
| 0.40 | 0.1452 | 746 | 1,492 | 3.0 days |
| 0.60 | 0.2178 | 332 | 664 | 1.3 days |
| **0.80 (Primary)** | **0.2904** | **188** | **376** | **0.8 days** |
| 1.00 | 0.3630 | 121 | 242 | 0.5 days |
| 1.20 | 0.4356 | 84 | 168 | 0.3 days |

### Why Run for 28 Days (~18,000 Batches) Instead of 1 Day?
1. **Weekly & Supplier-Lot Cycles:** A 1-day test only captures a single ambient weather profile and a subset of supplier deliveries; 28 days covers 4 full weekly cycles.
2. **Subgroup Power:** Detecting heterogeneous effects across `Line × Shift` segments (e.g., `Line_C` or `Night` shift) requires ~1,500–2,000+ batches per segment.
3. **Binary Guardrail Power:** `quality_rejected` has a ~3.6% base rate; detecting a $\pm 0.8\text{ pp}$ shift at 80% power requires ~8,000+ batches per arm.

---

## 6. Pre-Registered Analysis Plan
1. **Integrity Checks:**
   - **Sample Ratio Mismatch (SRM):** Pearson $\chi^2$ test against 50/50 split ($\alpha_{\text{SRM}} = 0.01$).
   - **Covariate Balance:** Standardized Mean Difference ($|\text{SMD}| < 0.10$) across `production_line`, `shift`, `product_sku`, `supplier_clean`, `pre_yield_pct`, and `raw_input_kg`.
2. **Primary & Guardrail Inference:** Welch's two-sample $t$-test + non-parametric **Bootstrap (2,000 resamples)** for 95% confidence intervals.
3. **Segmentation:** Subgroup ATEs by `production_line`, `shift`, `product_sku`, and `supplier_clean` with **Holm-Bonferroni** family-wise error rate adjustment.
4. **Variance Reduction (Stretch):** Apply **CUPED** using `pre_yield_pct` and **OLS regression adjustment** (`HC3` robust SEs) to quantify precision gains and potential test-duration savings.
