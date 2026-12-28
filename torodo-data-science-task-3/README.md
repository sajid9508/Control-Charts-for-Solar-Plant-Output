# Task 3: Survey Weighting by Raking

## How to rerun this work

1. Install Python 3.8+ with `pandas`, `numpy`, and `matplotlib`.
2. From this directory, run:
   ```bash
   python rake_survey.py
   python check_weights.py weights.csv customer_register_margins.csv survey_responses.csv > checker_output.txt
   ```
3. This regenerates `weights.csv`, `results_table.csv`, `sensitivity.csv`, `block_weights_summary.csv`, `sample_vs_register.png`, `unweighted_vs_weighted.png`, and `checker_output.txt` (ending in `RESULT: PASS`).

---

> **For your certificate you only need the steps in START-HERE.md.** This file describes the full project. It is optional.

Torodo Internship · Data Science · Task 3 · Level: Applied · about 16 hours

## The situation

Dhoopkiran Mini-Grids (fictional) sells solar electricity to 18,640 active customer accounts in five blocks. In October 2026 its customer office phoned customers and asked five questions: how they want to pay their bill, how they rate the evening supply, how many days the power went off, whether they would take an appliance loan, and whether they use UPI.

About 1,100 customers finished the interview. But the people who answered are not a mini copy of the customers. Phone calls reached more men than women, more customers with many appliances, and far more customers from Bijakhar (near the town) than from the remote blocks.

The billing manager has already put the raw result ("63% of customers want to pay digitally") in a draft customer newsletter. The board meets in December and wants numbers it can trust.

Your job: clean the survey, build **raking weights** so the respondents match the customer register, produce weighted estimates with honest margins of error, and explain in plain words what weighting can and cannot fix.

## What's in the kit

| File | What it is |
| --- | --- |
| `survey_responses.csv` | 1,173 rows, one per call that reached a customer. Columns are described in `codebook.csv`. Includes partial interviews and some customers who were called twice. |
| `customer_register_margins.csv` | The number of active customer accounts on 30 Sep 2026 by `block` (5), `gender` of the account holder (2), `age_band` (4) and `appliance_band` (3). Columns: `dimension`, `category`, `accounts`. These are totals only. The full register is private. |
| `questionnaire.md` | The questions exactly as asked, with answer codes and the skip rule for Q5. |
| `codebook.csv` | Every column: type, allowed values and special codes (98 = don't know, 99 = refused). |
| `fieldwork_log.md` | The supervisor's notes: how the calls were made and six things that went wrong. Read this first. |
| `check_weights.py` | A checker. It does not make weights. It tells you whether your weights match the register and what the weighting costs in precision. Standard library only. |

## Steps

1. **Read `fieldwork_log.md` and `questionnaire.md`.** List every problem you expect to see in the data before you open it.
2. **Clean.** Keep complete interviews only. Keep one interview per customer account (the later complete one). Standardise `block` and `gender`. Make `age_band` (18-29, 30-44, 45-59, 60+) from `age_years` and `appliance_band` (1-2, 3-5, 6+) from `appliances`. Decide what to do with the INT-06 rows from 9 and 10 Oct, and say why. Write every step and row count in `cleaning_log.md`.
3. **Compare.** Make one chart that puts the respondent share next to the register share for every category of the four dimensions. Which groups are under-represented?
4. **Rake.** Start every respondent at weight 1. Then repeat: for each dimension in turn, multiply the weights in each category by (register total ÷ current weighted total). Stop when every margin is within 0.1%. **Write this loop yourself** (it is about 15 lines). Then look at the spread of your weights. If the largest is more than about 20 times the smallest, try trimming (cap the weights, then rake again) and say what changed.
5. **Check.** Save `weights.csv` with the columns `resp_id`, `block`, `gender`, `age_band`, `appliance_band`, `weight`. Run:
   `python check_weights.py weights.csv customer_register_margins.csv survey_responses.csv`
   Save the full output as `checker_output.txt`. It must end with `RESULT: PASS`.
6. **Estimate.** For each board question, compute the unweighted and the weighted result. Leave out 98 and 99 codes, impossible values and skipped questions, and state the base (who was asked and gave a valid answer). Q5 is about smartphone owners only. For a weighted percentage p, use the effective sample size n_eff = (Σw)² ÷ Σw² and an approximate 95% interval p ± 1.96 × √(p(1−p) ÷ n_eff). For a weighted mean, use the weighted standard deviation ÷ √n_eff. Repeat the payment question for women account holders only.
7. **Show the difference.** Make one chart with unweighted and weighted results side by side, with the intervals.
8. **Write the methods note.** `methods_note.md`, at most two pages, for the board: what you did, in plain words; the design effect and effective sample size; which numbers moved most after weighting and why; and at least one bias that weighting cannot fix. End with the one sentence you would put in the newsletter instead of "63%".

## Deliverables

One public link to a GitHub repository, or a Google Drive folder set to "Anyone with the link can view", containing:

- your notebook or scripts (the raking loop must be visible)
- `cleaning_log.md`
- `weights.csv`
- `checker_output.txt`
- `results_table.csv` with the columns `indicator`, `base`, `n`, `unweighted`, `weighted`, `ci_low`, `ci_high`, `n_eff`
- two charts: sample vs register, and unweighted vs weighted
- `methods_note.md`
- a short `README.md` saying how to rerun your work

## Also part of this project: How much does each weight matter?

Leave out one of the four weighting variables at a time, and show how the main results change. Then write answers to five questions that a board member without statistics could ask, for example "Why did you not simply ask more people?", each in at most 60 words.

- **Hand in:** sensitivity.csv (which variable was left out, indicator, estimate) and board_questions.md
- **Your reviewer checks:** The table has four extra runs, the text names the variable that matters most, and the answers are right and contain no jargon.

## How to submit

Open the link in a private or incognito window first. If it asks you to sign in, fix the sharing setting. Paste the link into the Task 3 box on your Torodo dashboard. A person reviews every submission within 24 hours. If something needs fixing, you'll get specific notes and can resubmit.

## Acceptance criteria

Your reviewer will check:

1. The link opens without a login and all the deliverables are there.
2. `checker_output.txt` ends with `RESULT: PASS`, and the reviewer gets the same result when running the checker on your `weights.csv`.
3. Only complete interviews are used, one per customer account. The cleaning log gives a count for every exclusion.
4. Special codes, impossible values and the Q5 skip rule are handled, and the base is stated for every indicator.
5. The weighted share who prefer a digital payment option is close to the reviewer's reference (within ±2.5 percentage points), and every weighted result has a 95% interval based on the effective sample size.
6. The methods note gives the design effect, names at least one bias weighting cannot fix, and offers a newsletter sentence in plain words.

## Self-check before you submit

- How many customers are in your final analysis, and can you account for every row you removed?
- Do your weights add up to 18,640?
- Which single category had the biggest gap between sample and register?
- Why is your effective sample size smaller than your number of respondents?
- Who could not be reached at all, and could weighting ever fix that?
- Would a board member understand your newsletter sentence without help?

## Tools

Free tools only: Python 3 with pandas, NumPy and matplotlib, in Jupyter or Google Colab. R is fine too if you prefer it, but run `check_weights.py` with Python.

---

Data notice: all data is synthetic and created for Torodo. Dhoopkiran Mini-Grids, its customers, blocks, villages and interviewers are fictional.
