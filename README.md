# Clinica-Triage-AI
#  Explainable Clinical Risk & Ward Triage Engine

**ClinicaTriage AI** is an explainable, multi-score clinical decision-support console designed for rural clinics, primary care outposts, and high-volume emergency departments where immediate laboratory testing or specialist consultation is unavailable.


---

## Inspiration & Clinical Problem
In low-resource medical settings, early physiological deterioration—such as **compensated/occult shock** (normal systolic blood pressure masked by tachycardia) or **early sepsis**—is frequently overlooked when clinicians rely solely on isolated vital sign cutoffs. Frontline healthcare workers need a fast, transparent tool that synthesizes standard bedside parameters into clear organ-system alerts and actionable clinical bundles without black-box opacity.

## Key Features
1. **Interactive Anatomical Triage Console (Single Patient):**
   - Computes **NEWS2** (0–20), **qSOFA** (0–3), **CURB-65** (0–5), **Glasgow Coma Scale (GCS E/V/M)**, **Mean Arterial Pressure (MAP)**, and **Shock Index (HR/SBP)**.
   - Features an interactive anatomical system map highlighting affected organ systems (**Neurological, Respiratory, Cardiovascular, Systemic/Sepsis**) with hover tooltips and click-to-inspect clinical breakdowns.
   - Generates transparent clinical triggers, evidence-based **Actionable Care Bundles** (Hour-1 Sepsis Bundle, Airway/O2 titration, Perfusion/Shock resuscitation), and an auto-formatted **SOAP / Handover Note**.
2. **Emergency Ward Batch Prioritization (Pandas):**
   - Evaluates multi-patient cohorts via CSV upload or synthetic ER simulation, automatically prioritizing patients by clinical acuity (`RED - Urgent`, `AMBER - Watch`, `GREEN - Stable`) with exportable CSV handover lists.
3. **Reproducible Quantitative Evaluation & Benchmark:**
   - Benchmarked on a reproducible synthetic cohort (`N = 500` encounters, fixed random `seed = 42`) modeling overt deterioration, early sepsis, and occult shock phenotypes.

---

## Quantitative Evaluation & Baseline Comparison (`N = 500`, `seed = 42`)

| Triage Strategy | Sensitivity (%) | Specificity (%) | F1-Score (%) | Missed Critical Cases (FN) |
| :--- | :---: | :---: | :---: | :---: |
| **Baseline 1:** Simple Vital Thresholds (`SBP < 90` or `SpO2 < 90%`) | 29.8% | 100.0% | 45.9% | 170 / 242 |
| **Baseline 2:** Isolated `NEWS2 >= 7` | 31.4% | 99.2% | 47.5% | 166 / 242 |
| **ClinicaTriage AI** (`NEWS2 + qSOFA + SI + MAP + GCS`) | **77.3%** | **99.2%** | **86.8%** | **55 / 242** |

- **Clinical Impact:** ClinicaTriage AI increases sensitivity for critical deterioration by **+47.5 percentage points** over traditional single-vital thresholds and catches **115 additional high-risk patients** while maintaining **99.2% specificity**.

---

## Ethical Scope, Beneficiaries & Limitations
- **Who Benefits:** Rural physicians, nurses, medical students/interns, and emergency triage teams operating in resource-constrained clinics.
- **Who Could Be Harmed & Failure Modes:** Over-reliance on automated scoring without bedside clinical judgment could delay care in atypical presentations (e.g., patients on beta-blockers whose heart rate cannot rise during shock, or chronic hypercapnic COPD patients requiring individualized SpO2 targets).
- **Limitations:** Evaluated on reproducible synthetic physiological cohorts (`seed = 42`) rather than prospective hospital EHR data. Excludes pediatric and obstetric reference ranges. Strictly intended as a clinical decision-support aid, not an autonomous diagnostic device.

---
## AI Tools Disclosure
An AI assistant (Google Gemini) was used solely for brainstorming layout structure, CSS styling tips, and editing English documentation; all clinical scoring logic, medical criteria, visual design decisions, and final code implementation were created and verified by the author.

## How to Run Locally
```bash
git clone https://github.com/1a2sf4/Clinica-Triage-AI.git
cd Clinica-Triage-AI
pip install -r requirements.txt
streamlit run app.py

```

You can test the batch upload feature directly using the included sample_patients.csv file.
