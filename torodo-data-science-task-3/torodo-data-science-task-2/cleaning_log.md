# Cleaning Log — Task 2: Control Charts for Solar Plant Output

Source file: `plant_daily_log.csv` (1,433 raw rows across 12 plants, 1 Jul – 28 Oct 2026; 120 calendar days × 12 plants = 1,440 expected plant-days).

## Summary of Data-Entry Issues Found

| Issue Type | Count | Details & Examples | Action Taken |
| --- | ---: | --- | --- |
| **Exact duplicate rows** | 9 extra rows (18 total) | Identical `(date, plant_id, meter_kwh, operator_code)` logged twice: `MG-08` (12 Jul, 24 Jul), `MG-01` (21 Aug), `MG-10` (14 Sep, 18 Sep), `MG-05` (17 Sep), `MG-11` (23 Sep), `MG-12` (6 Oct), `MG-02` (11 Oct). | Removed exact duplicates, keeping first occurrence (1,433 → 1,424 rows). |
| **Lowercase `plant_id`** | 20 rows | Entries such as `mg-04` (3 Jul), `mg-01` (11 Jul, 21 Jul, 16 Sep, 1 Oct), `mg-03` (26 Jul, 31 Jul, 3 Oct, 23 Oct), etc. | Normalized all `plant_id` values to uppercase (`MG-01` to `MG-12`). |
| **Comma decimal separator** | 2 rows | `MG-05` on `2026-07-28` (`324,8`) and `2026-10-12` (`349,4`). | Replaced `,` with `.` and parsed as float (`324.8`, `349.4`). |
| **Missing decimal point (10× typo)** | 1 row | `MG-11` on `2026-09-09` recorded `2327` kWh (expected ~230.9 kWh, raw PI = 10.08). | Corrected `2327` to `232.7` kWh (PI = 1.008). |
| **Copied previous-day readings** | 14 rows | `MG-02` (operator `OP-021`) has identical consecutive `meter_kwh` on 14 days in Sep–Oct (`09-07`, `09-10`, `09-13`, `09-15`, `09-18`, `09-22`, `09-25`, `10-01`, `10-02`, `10-05`, `10-16`, `10-18`, `10-26`, `10-27`), creating artificial PI swings (0.656 to 1.381). | Flagged in `flags.csv` as `data entry` (kept separate from plant faults; no plant repair needed). |
| **Missing plant-days** | 16 plant-days | `MG-03` missing 4 days (including `2026-09-14` & `2026-09-15` when switched off for battery replacement per `field_notes.md`); `MG-01`, `MG-04`, `MG-09`, `MG-12` missing 2 days each; `MG-07`, `MG-08`, `MG-10`, `MG-11` missing 1 day each. | Left as gaps on time-series charts (not imputed). |

## Supporting Files Checked

- `block_irradiance.csv`: 600 rows (120 days × 5 blocks), 0 duplicates, 0 missing dates, 0 invalid values.
- `plants.csv`: 12 rows (`MG-01` to `MG-12`), complete metadata.
- `backup_cost_card.csv`: 2 rate periods (`₹31.00/kWh` through `2026-08-31`; `₹33.50/kWh` from `2026-09-01`).
