"""
Generates a polished Word document project report:
`Jaipur_Frozen_Foods_Project_Report.docx`
Extracts the executed charts from `food_plant_causal_analysis.ipynb` and
combines the Experiment Design, 300k-row Data Audit, A/B Results, DiD Analysis,
Segmentation, CUPED Variance Reduction, and Decision Memo into one .docx report.
"""

import base64
from io import BytesIO
import nbformat
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn


def extract_notebook_images(nb_path: str) -> list[BytesIO]:
    nb = nbformat.read(nb_path, as_version=4)
    images = []
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        for out in cell.get("outputs", []):
            data = out.get("data", {})
            if "image/png" in data:
                raw = base64.b64decode(data["image/png"])
                images.append(BytesIO(raw))
    return images


def style_table_header(row, bg_hex="1F4E79"):
    for cell in row.cells:
        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
        cell._tc.get_or_add_tcPr().append(shading)
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                r.font.size = Pt(9.5)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]]):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
    style_table_header(table.rows[0])

    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F2F6FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            row_cells[c_idx].text = str(val)
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg}"/>')
            row_cells[c_idx]._tc.get_or_add_tcPr().append(shading)
            for p in row_cells[c_idx].paragraphs:
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.size = Pt(9)

    doc.add_paragraph()


def add_heading_1(doc: Document, text: str):
    h = doc.add_heading(text, level=1)
    for r in h.runs:
        r.font.color.rgb = RGBColor(31, 78, 121)
        r.font.size = Pt(15)


def add_heading_2(doc: Document, text: str):
    h = doc.add_heading(text, level=2)
    for r in h.runs:
        r.font.color.rgb = RGBColor(46, 117, 182)
        r.font.size = Pt(12)


def add_bullet(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    r1 = p.add_run(bold_prefix)
    r1.bold = True
    p.add_run(text)


def main():
    images = extract_notebook_images("food_plant_causal_analysis.ipynb")
    print(f"Extracted {len(images)} figures from notebook.")

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

    # Default font
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)

    # =========================================================================
    # Title Block
    # =========================================================================
    title = doc.add_heading("Food Plant Experiment & Causal Analysis", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in title.runs:
        r.font.color.rgb = RGBColor(31, 78, 121)

    sub = doc.add_paragraph(
        "Jaipur Frozen Foods Pvt. Ltd. | A/B Experiment Design, Difference-in-Differences, Segmentation & CUPED\n"
        "Date: December 1, 2026  |  Recommendation: GO (Staged Rollout on Line A & Line B; Hold Line C)"
    )
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in sub.runs:
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(89, 89, 89)

    doc.add_paragraph()

    # =========================================================================
    # 1. Executive Summary & Decision Memo
    # =========================================================================
    add_heading_1(doc, "1. Executive Summary & Decision Recommendation")
    doc.add_paragraph(
        "Leadership at Jaipur Frozen Foods Pvt. Ltd. rolled out an un-experimented process change in Q4 (September 1, 2026) "
        "and claimed a +2.67 percentage point (pp) improvement in process yield. Before committing capital to a new "
        "Dynamic Steam-Blanching & Flash-Chill Valve Control initiative, we audited 300,000 historical batch records, "
        "separated seasonal weather effects from true causal impact using Difference-in-Differences (DiD), and designed "
        "and analyzed a 28-day randomized A/B experiment (18,000 batches)."
    )

    add_bullet(
        doc,
        "A/B Experiment Decision — GO (Staged Rollout): ",
        "Deploy immediately to Line_A (+1.6804 pp, 95% CI [+1.5655, +1.7952]) and Line_B (+1.3789 pp, 95% CI [+1.2599, +1.4978]), "
        "with all four guardrails passing. HOLD / EXTEND Line_C (-0.0695 pp, 95% CI [-0.1987, +0.0598], p_Holm = 0.2922) "
        "pending valve actuator calibration."
    )
    add_bullet(
        doc,
        "Last Quarter's Q4 Change (DiD) — Real but Overstated: ",
        "66.0% of management's claimed +2.671 pp jump was seasonal cooling (Udaipur control rose +1.764 pp). "
        "The true causal DiD lift is +0.9023 pp (95% CI [+0.8627, +0.9420] pp, p < 0.0001), with parallel trends confirmed (F = 1.029, p = 0.4135)."
    )
    add_bullet(
        doc,
        "Variance Reduction (CUPED Stretch): ",
        "Adjusting for pre-experiment yield (rho = 0.7286) cut variance by 54.9% (95% CI [+0.9583, +1.0609] pp), "
        "showing future tests can reach equivalent precision in 12.6 days instead of 28 days (10.8 days with full OLS HC3 adjustment)."
    )

    # =========================================================================
    # 2. Data Ingestion & Quality Audit (300,000 Rows)
    # =========================================================================
    add_heading_1(doc, "2. Data Ingestion & Quality Audit (300,000 Plant Records)")
    doc.add_paragraph(
        "The historical dataset spans 12 months (December 1, 2025 – November 30, 2026) across Jaipur (180,345 batches) "
        "and Udaipur (119,655 batches) on three production lines (Line_A, Line_B, Line_C). Three systematic data quality "
        "issues were identified and remediated prior to modeling:"
    )
    add_styled_table(
        doc,
        ["Data Quality Issue", "Audit Finding", "Remediation Applied"],
        [
            [
                "Inconsistent Supplier Names",
                "21 raw text variants (e.g., 'SURYA_AGRO', 'surya agro pvt ltd', 'bikaner cold').",
                "Normalized to 5 canonical suppliers (Surya Agro, Aravalli Fresh, Mewar Harvest, Bikaner Cold Farms, Thar Valley Foods)."
            ],
            [
                "Mixed kg & Gram Weights",
                "35,358 rows labeled 'g' and 6,076 rows with missing unit labels; 36,064 rows (12.02%) in grams.",
                "Applied dual unit-label + physical-bound rule (weight_unit == 'g' OR raw_input_weight > 5,000) to convert all weights to kg."
            ],
            [
                "Missing Night-Shift Moisture",
                "90.09% of Night-shift moisture readings missing (90,099 / 100,008) vs. ~1.5% on Morning/Evening (MNAR/MAR).",
                "Avoided listwise deletion and naive mean imputation; added `moisture_missing` indicator and excluded moisture as a gating filter."
            ],
        ],
    )

    # =========================================================================
    # 3. Experiment Design & Power Analysis
    # =========================================================================
    add_heading_1(doc, "3. A/B Experiment Design & Power Analysis")
    doc.add_paragraph(
        "We designed a 50/50 batch-randomized experiment in Jaipur for the Dynamic Steam-Blanching & Flash-Chill Valve Control "
        "protocol, enforcing a 3-minute automated line purge between mode switches to protect SUTVA."
    )
    add_bullet(doc, "Null Hypothesis (H0): ", "Mean process yield is equal between Treatment and Control (mu_T - mu_C = 0).")
    add_bullet(doc, "Alternative Hypothesis (H1): ", "Mean process yield differs between Treatment and Control (two-sided, alpha = 0.05).")
    add_bullet(
        doc,
        "Primary Metric (process_yield_pct): ",
        "Chosen over wastage % and quality rejection rate because it directly measures salable edible output per kg of raw produce "
        "(capturing both trim loss and dehydration shrinkage) and provides high continuous statistical power."
    )
    add_bullet(
        doc,
        "Guardrail Metrics: ",
        "wastage_pct (must not increase > +0.20 pp), quality_rejected (must not increase > +0.50 pp), "
        "throughput_kg_hr (must not drop > 2%), and energy_kwh_per_ton (must not increase > +3%)."
    )

    doc.add_paragraph(
        "Using Jaipur's recent 3-month baseline (mean = 85.917%, SD = 2.755 pp, 494.1 batches/day), detecting an MDE of +0.80 pp "
        "(Cohen's d = 0.2904) at alpha = 0.05 and 80% power requires 188 batches/arm (376 total, ~0.8 days). "
        "We fixed the horizon at 28 days (18,000 batches) to span 4 full weekly/supplier cycles, power Line x Shift subgroups, "
        "and power the 3.6% binary quality-rejection guardrail."
    )

    add_styled_table(
        doc,
        ["MDE (pp)", "Cohen's d", "Required n / Arm", "Total N", "Min. Duration (Jaipur)"],
        [
            ["0.40", "0.1452", "746", "1,492", "3.0 days"],
            ["0.60", "0.2178", "332", "664", "1.3 days"],
            ["0.80 (Primary)", "0.2904", "188", "376", "0.8 days"],
            ["1.00", "0.3630", "121", "242", "0.5 days"],
            ["1.20", "0.4356", "84", "168", "0.3 days"],
        ],
    )

    if len(images) > 0:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(images[0], width=Inches(5.6))

    # =========================================================================
    # 4. A/B Experiment Analysis (18,000 Batches)
    # =========================================================================
    add_heading_1(doc, "4. A/B Experiment Analysis (Nov 1–28, 2026)")
    add_bullet(
        doc,
        "Sample Ratio Mismatch (SRM): ",
        "Control = 9,008 (50.04%), Treatment = 8,992 (49.96%). Pearson chi-square = 0.0142, p = 0.9051 -> PASS."
    )
    add_bullet(
        doc,
        "Randomization Balance: ",
        "All 16 covariate indicators (line, shift, SKU, supplier, pre_yield_pct, raw_input_kg) had |SMD| <= 0.0342, well below the 0.10 threshold."
    )

    if len(images) > 1:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(images[1], width=Inches(5.4))

    add_styled_table(
        doc,
        ["Metric", "Control Mean", "Treatment Mean", "Diff (Trt - Ctrl)", "95% CI (Analytic)", "95% CI (Bootstrap)", "p-value"],
        [
            ["process_yield_pct", "86.5479%", "87.5897%", "+1.0418 pp", "[+0.9653, +1.1183]", "[+0.9647, +1.1158]", "< 0.0001"],
            ["wastage_pct", "10.7500%", "9.5610%", "-1.1890 pp", "[-1.2670, -1.1110]", "[-1.2638, -1.1088]", "< 0.0001"],
            ["quality_rejected", "3.64%", "2.85%", "-0.79 pp", "[-1.31, -0.28] pp", "[-1.32, -0.28] pp", "0.0026"],
            ["throughput_kg_hr", "1,331.21", "1,334.02", "+2.81 kg/hr", "[-0.83, +6.45]", "[-0.86, +6.52]", "0.1304"],
            ["energy_kwh_per_ton", "142.08", "143.84", "+1.76 kWh/ton", "[+1.51, +2.01]", "[+1.52, +2.00]", "< 0.0001"],
        ],
    )

    # =========================================================================
    # 5. Difference-in-Differences (Last Quarter's Change)
    # =========================================================================
    add_heading_1(doc, "5. Last Quarter's Change: Difference-in-Differences (DiD)")
    doc.add_paragraph(
        "To evaluate Jaipur's un-experimented September 1 change, we compared Jaipur against Udaipur (control plant) across "
        "the 12-month dataset. In Q4 (Sep–Nov) vs. Q3 (Jun–Aug), Jaipur rose +2.671 pp (83.246% -> 85.917%), while "
        "Udaipur rose +1.764 pp (82.863% -> 84.627%) due to cooler autumn weather—meaning 66.0% of Jaipur's raw jump was seasonal."
    )
    add_bullet(
        doc,
        "TWFE DiD Estimate (with Month, Line, Shift, SKU, Supplier FE & Date-Clustered SEs): ",
        "+0.9023 pp (SE = 0.0202, 95% CI [+0.8627, +0.9420] pp, p < 0.0001)."
    )
    add_bullet(
        doc,
        "Parallel-Trends Verification: ",
        "Event-study joint Wald F-test across 8 pre-launch months yields F = 1.029, p = 0.4135 (PASS — no pre-trend divergence)."
    )

    if len(images) > 2:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(images[2], width=Inches(6.0))

    # =========================================================================
    # 6. Segmentation Analysis
    # =========================================================================
    add_heading_1(doc, "6. Segmentation Analysis (Heterogeneous Effects)")
    doc.add_paragraph(
        "Subgroup effects across Production Line, Shift, SKU, and Supplier were tested with Holm-Bonferroni correction. "
        "Gains were concentrated on Line_A (+1.6804 pp) and Line_B (+1.3789 pp), while Line_C showed no significant effect "
        "(-0.0695 pp, p_Holm = 0.2922). Morning shift (+1.3007 pp) outperformed Night shift (+0.6108 pp)."
    )
    add_styled_table(
        doc,
        ["Dimension", "Segment", "N", "ATE (pp)", "95% CI", "p_Holm"],
        [
            ["production_line", "Line_A", "6,498", "+1.6804", "[+1.5655, +1.7952]", "< 0.0001"],
            ["production_line", "Line_B", "6,143", "+1.3789", "[+1.2599, +1.4978]", "< 0.0001"],
            ["production_line", "Line_C", "5,359", "-0.0695", "[-0.1987, +0.0598]", "0.2922"],
            ["shift", "Morning", "6,806", "+1.3007", "[+1.1812, +1.4203]", "< 0.0001"],
            ["shift", "Evening", "6,329", "+1.0188", "[+0.8956, +1.1420]", "< 0.0001"],
            ["shift", "Night", "4,865", "+0.6108", "[+0.4679, +0.7538]", "< 0.0001"],
        ],
    )

    if len(images) > 3:
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(images[3], width=Inches(5.6))

    # =========================================================================
    # 7. CUPED & Regression Adjustment (Stretch)
    # =========================================================================
    add_heading_1(doc, "7. Stretch Requirement: CUPED & Regression Adjustment")
    doc.add_paragraph(
        "Using pre-experiment baseline yield (pre_yield_pct, correlation rho = 0.7286 with experiment yield), "
        "CUPED reduced outcome variance by 54.9% and full OLS regression adjustment (HC3 SEs) reduced variance by 61.3%, "
        "demonstrating that future experiments can achieve the same precision in less than half the time."
    )
    add_styled_table(
        doc,
        ["Method", "ATE (pp)", "SE", "95% CI", "Variance Reduction", "Implied Duration"],
        [
            ["Unadjusted (Welch t-test)", "+1.0418", "0.0390", "[+0.9653, +1.1183]", "0.0%", "28.0 days"],
            ["CUPED (pre_yield_pct)", "+1.0096", "0.0262", "[+0.9583, +1.0609]", "54.9%", "12.6 days"],
            ["OLS Regression Adjustment (HC3)", "+1.0092", "0.0243", "[+0.9616, +1.0568]", "61.3%", "10.8 days"],
        ],
    )

    # =========================================================================
    # 8. Threats to Causal Validity & Next Steps
    # =========================================================================
    add_heading_1(doc, "8. What Could Make Our Causal Estimate Wrong?")
    add_bullet(
        doc,
        "1. Thermal / Line Carryover (SUTVA Violation): ",
        "If the 3-minute purge between Control and Treatment batches on the same physical line is insufficient, "
        "residual steam or chiller inertia would attenuate the estimated treatment effect toward zero."
    )
    add_bullet(
        doc,
        "2. Night-Shift Moisture Blindspot (MNAR): ",
        "With 90.09% of Night-shift moisture readings missing, we cannot verify whether Night-shift's smaller lift "
        "(+0.61 pp vs. +1.30 pp Morning) stems from raw-material moisture drift or operator compliance."
    )
    add_bullet(
        doc,
        "3. Time-Varying Regional Shocks in DiD: ",
        "While pre-trends between Jaipur and Udaipur are parallel, any Jaipur-specific shock concurrent with September 1 "
        "(e.g., local power grid upgrades or regional harvest quality) would bias the +0.90 pp DiD estimate."
    )
    add_bullet(
        doc,
        "4. Hawthorne / Operator Learning Effect: ",
        "Operators knew a trial was active in November; Morning-shift gains may attenuate post-rollout without automated closed-loop alerts."
    )

    out_path = "Jaipur_Frozen_Foods_Project_Report.docx"
    doc.save(out_path)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
