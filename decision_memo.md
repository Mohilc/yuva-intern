# DECISION MEMO: Jaipur Frozen Foods — Plant Causal Evaluation & A/B Rollout

**To:** VP of Operations & Plant Leadership  
**From:** Data Science & Causal Inference Team  
**Date:** December 1, 2026  
**Subject:** **GO (Staged Rollout)** for Dynamic Steam-Blanching & Flash-Chill; Correction of Q4 Yield Attribution  

---

## 1. Executive Recommendation
- **New Initiative (A/B Test): GO — Staged Rollout.** Deploy immediately to **Line_A** and **Line_B**, which delivered **+1.68 pp** and **+1.38 pp** yield gains respectively with zero guardrail violations. **HOLD / EXTEND Line_C** (`-0.07 pp`, $p = 0.292$) pending mechanical valve actuator calibration, then run a targeted 7-day verification test on Line_C.
- **Last Quarter's Q4 Change (DiD): Real but Overstated.** Management's claimed **+2.67 pp** gain was **66.0% seasonal**; the true causal lift was **+0.90 pp** (95% CI: **[+0.86, +0.94] pp**).

---

## 2. Last Quarter's Change: Separating Seasonality from Causal Lift
Using 300,000 cleaned production records (standardized 21 supplier variants to 5 canonical suppliers, converted 36,064 gram-recorded weights to kg, and flagged 90.1% Night-shift moisture missingness), we compared **Jaipur** against **Udaipur** (control plant):
- **Naive Jaipur Pre-Post (Q4 vs. Q3):** $+2.671\text{ pp}$ ($83.246\% \to 85.917\%$)
- **Udaipur Seasonal Shift (Control):** $+1.764\text{ pp}$ ($82.863\% \to 84.627\%$) — **66.0%** of Jaipur's raw jump
- **TWFE Difference-in-Differences Estimate:** **$+0.9023\text{ pp}$** (Clustered SE $= 0.0202$, **95% CI: $[+0.8627, +0.9420]\text{ pp}$**, $p < 0.0001$)
- **Parallel-Trends Assumption:** **PASS** — Joint pre-trend $F$-test across 8 pre-launch months yields $F = 1.029, p = 0.4135$.

---

## 3. New Initiative A/B Test Results ($N = 18,000$ Batches, Nov 1–28, 2026)
- **Randomization Integrity:** **PASS.** SRM $\chi^2 = 0.0142$ ($p = 0.9051$; 50.04% Control / 49.96% Treatment). Max covariate $|\text{SMD}| = 0.0342$ (well below $0.10$ threshold).

| Metric | Control | Treatment | Estimate (Trt − Ctrl) | 95% Confidence Interval | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Process Yield (%) [Primary]** | 86.55% | 87.59% | **+1.0418 pp** | **[+0.9653, +1.1183]** (Boot: [+0.9647, +1.1158]) | **Win ($p < 0.0001$)** |
| **Wastage (%) [Guardrail]** | 10.75% | 9.56% | **-1.1890 pp** | **[-1.2670, -1.1110]** | **Pass (Improved)** |
| **Quality Rejection [Guardrail]** | 3.64% | 2.85% | **-0.79 pp** | **[-1.31, -0.28] pp** | **Pass (Improved)** |
| **Throughput (kg/hr) [Guardrail]** | 1,331.2 | 1,334.0 | **+2.81 kg/hr** | **[-0.83, +6.45]** | **Pass (Neutral)** |
| **Energy (kWh/ton) [Guardrail]** | 142.08 | 143.84 | **+1.76 kWh/ton** | **[+1.51, +2.01]** (+1.24%) | **Pass ($\le +3\%$ budget)** |

### Segmentation & Variance Reduction (CUPED)
- **Where We Won vs. Lost:** `Line_A` (**+1.6804 pp**, 95% CI $[+1.5655, +1.7952]$) and `Line_B` (**+1.3789 pp**, 95% CI $[+1.2599, +1.4978]$) drove all gains. `Line_C` showed **no benefit** (**-0.0695 pp**, 95% CI $[-0.1987, +0.0598]$, $p_{\text{Holm}} = 0.2922$). `Night` shift gained less (**+0.6108 pp**) than `Morning` (**+1.3007 pp**).
- **CUPED & Test Speedup:** Adjusting for pre-period yield ($\rho = 0.7286$) reduced variance by **54.9%** (ATE = **+1.0096 pp**, 95% CI **[+0.9583, +1.0609] pp**), meaning future tests can reach the same precision in **12.6 days** instead of 28 days (**10.8 days** with full OLS regression adjustment, 61.3% variance reduction).

---

## 4. What Could Make Our Causal Estimate Wrong?
1. **Thermal/Line Carryover (SUTVA Violation):** If the 3-minute purge between Control and Treatment batches on the same line is insufficient, residual steam/chiller inertia could attenuate the true treatment effect toward zero.
2. **Night-Shift Moisture Blindspot (MNAR):** With 90.1% of Night-shift moisture readings missing, we cannot verify whether Night-shift's smaller gain (+0.61 pp vs. +1.30 pp Morning) is caused by raw material moisture drift or operator compliance.
3. **DiD Time-Varying Confounders:** While pre-trends between Jaipur and Udaipur are parallel, any Jaipur-specific shock in Q4 (e.g., local power grid stability or regional crop quality) concurrent with the Sep 1 launch would bias the +0.90 pp DiD estimate.
4. **Hawthorne / Operator Learning Effect:** Operators knew an experiment was running in November; initial attentiveness on Morning shifts may fade post-rollout without automated closed-loop alerts.
