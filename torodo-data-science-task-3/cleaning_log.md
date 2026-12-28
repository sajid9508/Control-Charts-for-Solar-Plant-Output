# Cleaning Log: October 2026 Customer Phone Survey

## Expected issues (before opening the data)
Based on `fieldwork_log.md` and `questionnaire.md`:
1. Partial interviews (`status = partial`) where calls dropped after Q1.
2. Duplicate calls for 23 accounts that had two phone numbers in the register.
3. Hand-typed `block` names (first week drop-down failure) and inconsistent `gender` formatting.
4. `INT-06` rows on 9–10 Oct 2026 where monthly kWh units were entered in the `appliances` field.
5. `Q5` asked of some non-smartphone owners (`has_smartphone = N`).
6. Impossible `Q3` power-cut values above 30 days, plus special codes `98` (Don't know) and `99` (Refused).

## Row-level cleaning steps and counts

| Step | Action | Rows removed | Remaining |
| --- | --- | ---: | ---: |
| 0 | Raw `survey_responses.csv` | — | 1,173 |
| 1 | Remove partial interviews (`status != "complete"`) | 47 | 1,126 |
| 2 | Deduplicate by `account_no`, keeping the later complete interview (sorted by `call_date`, `resp_id`) | 8 | 1,118 |
| 3 | Exclude `INT-06` interviews on 2026-10-09 and 2026-10-10 (`R-0340`, `R-0341`, `R-0342`, `R-0406`, `R-0407`, `R-0408`, `R-0409`, `R-0410`) because `appliances` was recorded as monthly kWh units and `appliance_band` cannot be recovered | 8 | **1,110** |

## Standardisation and derived variables (on the 1,110 clean rows)
- **`block`**: Trimmed whitespace and mapped 18 raw spellings (e.g. `Beejakhar`, `BIJAKHAR`, `Kosam Dih`, `Tendupaani`, `Harabahar`, `Khairwaani`) to the 5 register blocks: `Bijakhar` (463), `Kosamdih` (288), `Tendupani` (192), `Harrabahar` (99), `Khairwani` (68).
- **`gender`**: Mapped `M`/`male`/`Male` to `Male` (940) and `F`/`female`/`Female` to `Female` (170).
- **`age_band`**: Derived from `age_years` into `18-29` (134), `30-44` (528), `45-59` (377), `60+` (71).
- **`appliance_band`**: Derived from `appliances` into `1-2` (308), `3-5` (591), `6+` (211).

## Question-level exclusions (item-level bases)
- **Q1 (payment preference)**: Excluded `98` (Don't know) and `99` (Refused) → **1,060** valid responses (165 women).
- **Q2 (evening supply rating)**: Excluded `98` (Don't know) → **1,059** valid responses.
- **Q3 (power-cut days)**: Excluded `99` (Refused) and 2 impossible values above 30 (`31` and `45`) → **1,096** valid responses.
- **Q4 (appliance loan)**: Excluded `98` (Don't know) → **1,071** valid responses.
- **Q5 (UPI use)**: Enforced skip rule (`has_smartphone == "Y"`), excluding 6 rows where `has_smartphone == "N"` was asked by mistake → **787** valid responses.
