"""
Synthetic Data Generator for Jaipur Frozen Foods Plant Experiment & Causal Analysis.

Generates:
1. data/plant_production_records.csv (~300,000 rows):
   - 12 months of batch production, raw material, machine, and quality records
   - 2 regions (Jaipur = Treatment for last quarter's un-experimented change; Udaipur = Control)
   - 3 production lines per region (Line_A, Line_B, Line_C)
   - Intentional data quality issues:
     * Inconsistent supplier names (case, punctuation, suffixes, underscores)
     * Mixed kg and gram weights (with some missing unit labels)
     * Missing moisture readings (~90% MNAR) during Night shifts
2. data/experiment_ab_data.csv (~18,000 rows):
   - 28-day randomized A/B test for the new Dynamic Steam-Blanching & Flash-Chill initiative
   - Includes pre-experiment baseline covariate (pre_yield_pct) for CUPED
   - Realistic heterogeneous treatment effects across lines, shifts, and SKUs
"""

from pathlib import Path
import numpy as np
import pandas as pd


def main() -> None:
    rng = np.random.default_rng(42)
    out_dir = Path("data")
    out_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # 1. Generate 300,000-row Plant Production & Quality Dataset
    # =========================================================================
    n_rows = 300_000
    print(f"Generating {n_rows:,} plant production records...")

    # Date range: 2025-12-01 to 2026-11-30 (12 months)
    start_ts = pd.Timestamp("2025-12-01")
    end_ts = pd.Timestamp("2026-11-30 23:59:59")
    total_seconds = int((end_ts - start_ts).total_seconds())
    rand_seconds = rng.integers(0, total_seconds, size=n_rows)
    timestamps = start_ts + pd.to_timedelta(rand_seconds, unit="s")

    # Derive shift from hour of day
    hours = timestamps.hour
    shift = np.where(
        (hours >= 6) & (hours < 14),
        "Morning",
        np.where((hours >= 14) & (hours < 22), "Evening", "Night"),
    )

    # Region: Jaipur (60% = 180k) vs Udaipur Control (40% = 120k)
    region = rng.choice(["Jaipur", "Udaipur"], size=n_rows, p=[0.60, 0.40])
    production_line = rng.choice(["Line_A", "Line_B", "Line_C"], size=n_rows, p=[0.36, 0.34, 0.30])

    skus = [
        "Green_Peas_IQF",
        "Sweet_Corn_IQF",
        "Mixed_Veg_IQF",
        "Paneer_Cubes_IQF",
        "Aloo_Tikki_Frozen",
    ]
    sku_probs = [0.28, 0.22, 0.22, 0.14, 0.14]
    product_sku = rng.choice(skus, size=n_rows, p=sku_probs)

    # Canonical suppliers and messy variants
    supplier_variants = {
        "Surya Agro": ["Surya Agro", "surya agro pvt ltd", "SURYA_AGRO", "Surya Agro Farms", "surya  agro"],
        "Aravalli Fresh": ["Aravalli Fresh", "aravalli fresh", "Aravalli-Fresh", "ARAVALLI FRESH CO"],
        "Mewar Harvest": ["Mewar Harvest", "mewar_harvest", "Mewar Harvest Co.", "MEWAR HARVEST"],
        "Bikaner Cold Farms": ["Bikaner Cold Farms", "bikaner cold", "BIKANER_COLD_FARMS", "Bikaner Cold"],
        "Thar Valley Foods": ["Thar Valley Foods", "thar valley", "Thar-Valley Foods", "THAR VALLEY"],
    }
    canon_suppliers = list(supplier_variants.keys())
    canon_choice = rng.choice(canon_suppliers, size=n_rows, p=[0.26, 0.22, 0.20, 0.18, 0.14])

    supplier_raw = np.empty(n_rows, dtype=object)
    for sup, variants in supplier_variants.items():
        mask = canon_choice == sup
        supplier_raw[mask] = rng.choice(variants, size=mask.sum())

    # Seasonal ambient effect (day of year): cooler in Dec-Feb & Oct-Nov, hotter in Apr-Jul
    day_of_year = timestamps.day_of_year.to_numpy()
    # Cosine curve peaking in Jan (doy ~15) and troughing in Jul (doy ~195)
    seasonal_yield_effect = 1.95 * np.cos(2 * np.pi * (day_of_year - 15) / 365.0)

    # Region baseline + Line + SKU + Shift + Supplier effects
    region_effect = np.where(region == "Jaipur", 0.40, 0.0)
    line_effect = np.where(production_line == "Line_A", 0.8, np.where(production_line == "Line_B", 0.3, -0.7))
    shift_effect = np.where(shift == "Morning", 0.5, np.where(shift == "Evening", 0.1, -0.9))

    sku_effect_map = {
        "Green_Peas_IQF": 1.2,
        "Sweet_Corn_IQF": 0.8,
        "Mixed_Veg_IQF": 0.0,
        "Paneer_Cubes_IQF": -1.1,
        "Aloo_Tikki_Frozen": -0.6,
    }
    sku_effect = np.vectorize(sku_effect_map.get)(product_sku)

    sup_effect_map = {
        "Surya Agro": 0.6,
        "Aravalli Fresh": 0.3,
        "Mewar Harvest": 0.0,
        "Bikaner Cold Farms": -0.4,
        "Thar Valley Foods": -0.7,
    }
    sup_effect = np.vectorize(sup_effect_map.get)(canon_choice)

    # Last quarter un-experimented change in Jaipur: 2026-09-01 onwards
    is_post_q4 = np.asarray(timestamps >= pd.Timestamp("2026-09-01"))
    is_jaipur = region == "Jaipur"
    # True causal DiD effect = +0.90 pp (whereas seasonal jump Sep-Nov vs Jun-Aug is ~+1.95 pp)
    last_qtr_causal_lift = np.where(is_jaipur & is_post_q4, 0.90, 0.0)

    # True process yield (%)
    base_yield = 84.2
    noise = rng.normal(0, 2.3, size=n_rows)
    true_yield_pct = np.clip(
        base_yield
        + seasonal_yield_effect
        + region_effect
        + line_effect
        + shift_effect
        + sku_effect
        + sup_effect
        + last_qtr_causal_lift
        + noise,
        60.0,
        98.5,
    )

    # Raw input weight in kg (batches between 350 kg and 950 kg)
    raw_input_kg = np.round(rng.normal(620, 95, size=n_rows).clip(300, 1100), 2)
    good_output_kg = np.round(raw_input_kg * (true_yield_pct / 100.0), 2)

    # Wastage (% of raw input lost to trim/spillage)
    wastage_pct = np.clip(100.0 - true_yield_pct - rng.uniform(1.5, 4.0, size=n_rows), 1.0, 30.0)
    wastage_kg = np.round(raw_input_kg * (wastage_pct / 100.0), 2)

    # Introduce mixed kg and grams (~12% in grams, ~2% missing unit label)
    is_grams = rng.random(n_rows) < 0.12
    raw_input_recorded = np.where(is_grams, np.round(raw_input_kg * 1000.0, 1), raw_input_kg)
    output_recorded = np.where(is_grams, np.round(good_output_kg * 1000.0, 1), good_output_kg)
    weight_unit = np.where(is_grams, "g", "kg").astype(object)
    # 2% missing unit labels
    missing_unit_mask = rng.random(n_rows) < 0.02
    weight_unit[missing_unit_mask] = np.nan

    # Machine blast-freezer temperature (C): -36 to -30 C
    machine_temp_c = np.round(
        -33.0 - 0.15 * seasonal_yield_effect + rng.normal(0, 1.1, size=n_rows), 2
    )

    # Moisture (%) - missing for ~90% of Night shift records!
    moisture_pct = np.round(
        13.5 - 0.10 * seasonal_yield_effect + rng.normal(0, 1.4, size=n_rows), 2
    ).clip(7.0, 24.0)
    night_missing = (shift == "Night") & (rng.random(n_rows) < 0.90)
    day_missing = (shift != "Night") & (rng.random(n_rows) < 0.015)
    moisture_pct = moisture_pct.astype(float)
    moisture_pct[night_missing | day_missing] = np.nan

    # Quality rejection (binary): higher when yield is low or night shift
    logit_rej = -3.35 - 0.12 * (true_yield_pct - 84.0) + np.where(shift == "Night", 0.25, 0.0)
    prob_rej = 1.0 / (1.0 + np.exp(-logit_rej))
    quality_rejected = (rng.random(n_rows) < prob_rej).astype(int)

    # Throughput (kg/hr)
    throughput_kg_hr = np.round(
        np.where(production_line == "Line_A", 1450, np.where(production_line == "Line_B", 1320, 1180))
        + rng.normal(0, 65, size=n_rows),
        1,
    )

    df_plant = pd.DataFrame(
        {
            "record_id": np.arange(1, n_rows + 1),
            "batch_id": [f"B{100000 + i}" for i in range(n_rows)],
            "timestamp": timestamps,
            "region": region,
            "production_line": production_line,
            "shift": shift,
            "product_sku": product_sku,
            "supplier_raw": supplier_raw,
            "raw_input_weight": raw_input_recorded,
            "output_weight": output_recorded,
            "weight_unit": weight_unit,
            "wastage_kg": wastage_kg,
            "machine_temp_c": machine_temp_c,
            "moisture_pct": moisture_pct,
            "quality_rejected": quality_rejected,
            "throughput_kg_hr": throughput_kg_hr,
        }
    )

    # Sort by timestamp for realism
    df_plant = df_plant.sort_values("timestamp").reset_index(drop=True)
    plant_path = out_dir / "plant_production_records.csv"
    df_plant.to_csv(plant_path, index=False)
    print(f"Saved {plant_path} ({len(df_plant):,} rows, {plant_path.stat().st_size / 1e6:.1f} MB)")

    # =========================================================================
    # 2. Generate 18,000-row A/B Experiment Dataset (Jaipur Plant, Nov 2026)
    # =========================================================================
    n_exp = 18_000
    print(f"Generating {n_exp:,} A/B experiment records...")

    exp_start = pd.Timestamp("2026-11-01")
    exp_days = rng.integers(0, 28, size=n_exp)
    exp_dates = exp_start + pd.to_timedelta(exp_days, unit="D")
    exp_line = rng.choice(["Line_A", "Line_B", "Line_C"], size=n_exp, p=[0.36, 0.34, 0.30])
    exp_shift = rng.choice(["Morning", "Evening", "Night"], size=n_exp, p=[0.38, 0.35, 0.27])
    exp_sku = rng.choice(skus, size=n_exp, p=sku_probs)
    exp_sup = rng.choice(canon_suppliers, size=n_exp, p=[0.26, 0.22, 0.20, 0.18, 0.14])

    # 50/50 randomization
    treatment = rng.choice(["Control", "Treatment"], size=n_exp, p=[0.50, 0.50])
    is_treat = (treatment == "Treatment").astype(float)

    # Pre-experiment baseline yield (correlated with actual outcome for CUPED)
    exp_line_eff = np.where(exp_line == "Line_A", 0.8, np.where(exp_line == "Line_B", 0.3, -0.7))
    exp_shift_eff = np.where(exp_shift == "Morning", 0.5, np.where(exp_shift == "Evening", 0.1, -0.9))
    exp_sku_eff = np.vectorize(sku_effect_map.get)(exp_sku)
    exp_sup_eff = np.vectorize(sup_effect_map.get)(exp_sup)

    # Shared latent batch/lot quality factor so rho(pre_yield, post_yield) ~ 0.68
    latent_factor = rng.normal(0, 1.65, size=n_exp)
    pre_yield_pct = np.round(
        86.0
        + exp_line_eff
        + exp_shift_eff
        + exp_sku_eff
        + exp_sup_eff
        + latent_factor
        + rng.normal(0, 1.15, size=n_exp),
        3,
    )

    # Heterogeneous treatment effect:
    # Line_A: +1.65, Line_B: +1.35, Line_C: -0.10 (older actuator mismatch)
    # Night shift gets slightly less (-0.45) than Morning (+0.25)
    tau_line = np.where(exp_line == "Line_A", 1.65, np.where(exp_line == "Line_B", 1.35, -0.10))
    tau_shift = np.where(exp_shift == "Morning", 0.25, np.where(exp_shift == "Evening", 0.0, -0.45))
    tau_i = tau_line + tau_shift

    post_noise = rng.normal(0, 1.25, size=n_exp)
    exp_yield_pct = np.round(
        np.clip(
            86.1
            + exp_line_eff
            + exp_shift_eff
            + exp_sku_eff
            + exp_sup_eff
            + latent_factor
            + is_treat * tau_i
            + post_noise,
            65.0,
            99.0,
        ),
        3,
    )

    exp_raw_kg = np.round(rng.normal(625, 90, size=n_exp).clip(320, 1050), 2)
    exp_wastage_pct = np.round(
        np.clip(100.0 - exp_yield_pct - rng.uniform(1.8, 3.6, size=n_exp) - 0.15 * is_treat, 1.0, 28.0),
        3,
    )

    # Quality rejection guardrail: ~3.7% Control, ~3.4% Treatment
    exp_logit_rej = -3.28 - 0.08 * is_treat - 0.10 * (exp_yield_pct - 86.0)
    exp_prob_rej = 1.0 / (1.0 + np.exp(-exp_logit_rej))
    exp_rejected = (rng.random(n_exp) < exp_prob_rej).astype(int)

    # Throughput guardrail (kg/hr): no degradation
    exp_throughput = np.round(
        np.where(exp_line == "Line_A", 1455, np.where(exp_line == "Line_B", 1325, 1185))
        + 4.0 * is_treat
        + rng.normal(0, 60, size=n_exp),
        1,
    )

    # Energy guardrail (kWh per ton): slight +1.3% increase (+1.8 kWh/ton)
    exp_energy = np.round(142.0 + 1.8 * is_treat + rng.normal(0, 8.5, size=n_exp), 2)

    df_exp = pd.DataFrame(
        {
            "batch_id": [f"EXP_{200000 + i}" for i in range(n_exp)],
            "date": exp_dates,
            "production_line": exp_line,
            "shift": exp_shift,
            "product_sku": exp_sku,
            "supplier_clean": exp_sup,
            "treatment": treatment,
            "pre_yield_pct": pre_yield_pct,
            "raw_input_kg": exp_raw_kg,
            "process_yield_pct": exp_yield_pct,
            "wastage_pct": exp_wastage_pct,
            "quality_rejected": exp_rejected,
            "throughput_kg_hr": exp_throughput,
            "energy_kwh_per_ton": exp_energy,
        }
    ).sort_values("date").reset_index(drop=True)

    exp_path = out_dir / "experiment_ab_data.csv"
    df_exp.to_csv(exp_path, index=False)
    print(f"Saved {exp_path} ({len(df_exp):,} rows, {exp_path.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
