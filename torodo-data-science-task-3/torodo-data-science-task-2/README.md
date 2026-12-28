# Task 2: Control Charts for Solar Plant Output

Analysis of daily meter readings for Dhoopkiran Mini-Grids (`MG-01` to `MG-12`, 1 July – 28 October 2026) using weather-adjusted Performance Index (PI) Individuals and Moving Range (I–MR) control charts.

## Contents

- `run_analysis.py` — reproducible Python script that cleans the data, computes PI and July baseline control limits, detects signals across 4 rules, and writes `flags.csv`, `energy_impact.csv`, and `charts/`.
- `task2_control_charts.ipynb` — Jupyter notebook with all outputs and charts visible.
- `charts/` — I & MR control charts for all 12 plants (`MG-01_control_chart.png` to `MG-12_control_chart.png`), `all_plants_overview.png`, `top3_plants_highlight.png`, and `chart_guide_example.png`.
- `cleaning_log.md` — full record of all data-entry issues found and row counts.
- `flags.csv` — all flagged plant problems, data-entry issues, and isolated watch points.
- `energy_impact.csv` — lost kWh and diesel back-up cost impact (INR) using the cost card in force on each date.
- `memo.md` — one-page operations memo naming the first two plants to visit, financial impact, and a weekly routine change.
- `chart_guide.md` — one-page plain-language guide for plant technicians.

## How to Rerun from an Empty Folder

1. Clone or copy this folder (ensuring the 5 input files `plant_daily_log.csv`, `block_irradiance.csv`, `plants.csv`, `backup_cost_card.csv`, `field_notes.md` and `run_analysis.py` are present).
2. Install Python 3.10+ with `pandas`, `numpy`, and `matplotlib`:
   ```bash
   pip install pandas numpy matplotlib
   ```
3. Run the analysis script:
   ```bash
   python run_analysis.py
   ```
   This regenerates `flags.csv`, `energy_impact.csv`, and all PNGs in `charts/`.

## Verification & Field-Test Notes

- **Fresh-run check:** Tested `python run_analysis.py` in a clean environment; all outputs (`flags.csv`, `energy_impact.csv`, and 15 PNGs in `charts/`) regenerated without manual edits.
- **Technician guide note:** Kept all statistical jargon out of `chart_guide.md` (explaining "Performance Index" simply as "Daily score = Actual kWh ÷ Expected kWh" and using color-coded callouts on `chart_guide_example.png`).
