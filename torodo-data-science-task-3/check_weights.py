"""Check a survey weights file against the customer register margins.

Torodo Internship, Data Science, Task 3. Standard library only (Python 3.8+).

Usage:
    python check_weights.py weights.csv
    python check_weights.py weights.csv customer_register_margins.csv survey_responses.csv

weights.csv must have these columns (one row per respondent you analysed):
    resp_id, block, gender, age_band, appliance_band, weight

Category labels must match customer_register_margins.csv exactly
(for example block "Harrabahar", gender "Female", age_band "45-59", appliance_band "6+").

The checker does NOT make weights for you. It tells you whether your weights
reproduce the register, and how much precision the weighting costs.
"""
import csv
import sys
from pathlib import Path

TOLERANCE = 0.005  # 0.5% per category
DIMENSIONS = ["block", "gender", "age_band", "appliance_band"]


def load_margins(path):
    margins = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            margins[(row["dimension"], row["category"])] = float(row["accounts"])
    return margins


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    here = Path(__file__).resolve().parent
    weights_path = Path(argv[1])
    margins_path = Path(argv[2]) if len(argv) > 2 else here / "customer_register_margins.csv"
    survey_path = Path(argv[3]) if len(argv) > 3 else here / "survey_responses.csv"

    margins = load_margins(margins_path)
    population = sum(v for (d, _), v in margins.items() if d == "block")

    problems = []
    rows = []
    with open(weights_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = [c for c in ["resp_id", "weight"] + DIMENSIONS if c not in (reader.fieldnames or [])]
        if missing:
            print("FAIL: weights file is missing column(s): " + ", ".join(missing))
            return 1
        for i, row in enumerate(reader, start=2):
            try:
                w = float(row["weight"])
            except ValueError:
                problems.append(f"line {i}: weight '{row['weight']}' is not a number")
                continue
            if not w > 0:
                problems.append(f"line {i}: weight must be greater than 0 (got {w})")
            for d in DIMENSIONS:
                if (d, row[d]) not in margins:
                    problems.append(f"line {i}: {d} '{row[d]}' is not a register category")
            rows.append((row["resp_id"].strip(), w, {d: row[d] for d in DIMENSIONS}))

    ids = [r[0] for r in rows]
    if len(set(ids)) != len(ids):
        problems.append(f"{len(ids) - len(set(ids))} duplicate resp_id value(s)")

    # optional cross-check with the survey file
    if survey_path.exists():
        with open(survey_path, newline="", encoding="utf-8") as f:
            survey = {r["resp_id"]: r for r in csv.DictReader(f)}
        unknown = [i for i in ids if i not in survey]
        if unknown:
            problems.append(f"{len(unknown)} resp_id(s) not found in the survey file, e.g. {unknown[:3]}")
        partial = [i for i in ids if i in survey and survey[i]["status"] != "complete"]
        if partial:
            problems.append(f"{len(partial)} resp_id(s) are partial interviews, e.g. {partial[:3]}")
        accounts = [survey[i]["account_no"] for i in ids if i in survey]
        if len(set(accounts)) != len(accounts):
            problems.append(f"{len(accounts) - len(set(accounts))} customer account(s) appear more than once")

    print(f"Respondents in weights file: {len(rows)}")
    print(f"Register population:         {population:,.0f}")
    total = sum(r[1] for r in rows)
    print(f"Sum of weights:              {total:,.1f}  ({(total / population - 1) * 100:+.2f}%)")
    if abs(total / population - 1) > TOLERANCE:
        problems.append("sum of weights is not within 0.5% of the register population")

    print("\nMargin check (weighted total vs register):")
    print(f"  {'dimension':<14} {'category':<10} {'register':>9} {'weighted':>10} {'diff %':>8}")
    for (d, c), target in margins.items():
        got = sum(r[1] for r in rows if r[2][d] == c)
        diff = (got / target - 1) if target else 0.0
        flag = "" if abs(diff) <= TOLERANCE else "  <-- off"
        print(f"  {d:<14} {c:<10} {target:>9,.0f} {got:>10,.1f} {diff * 100:>+7.2f}%{flag}")
        if abs(diff) > TOLERANCE:
            problems.append(f"{d}={c} is {diff * 100:+.2f}% from the register")

    if rows:
        ws = [r[1] for r in rows]
        n = len(ws)
        deff = n * sum(w * w for w in ws) / (sum(ws) ** 2)
        print("\nWeight summary:")
        print(f"  min {min(ws):.2f}   max {max(ws):.2f}   max/min ratio {max(ws) / min(ws):.1f}")
        print(f"  Kish design effect {deff:.2f}   effective sample size {n / deff:.0f}")
        if max(ws) / min(ws) > 20:
            print("  Note: a max/min ratio above 20 is high. Consider trimming and re-raking,")
            print("        and explain your choice in the methods note.")

    print()
    if problems:
        for p in problems[:25]:
            print("  - " + p)
        if len(problems) > 25:
            print(f"  ... and {len(problems) - 25} more")
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS (every margin within 0.5% of the register)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
