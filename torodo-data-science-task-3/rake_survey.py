"""Survey cleaning, raking, estimation, sensitivity analysis, and charts.

Torodo Internship, Data Science, Task 3: Survey Weighting by Raking.
Run from the directory containing survey_responses.csv and customer_register_margins.csv:
    python rake_survey.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
SURVEY_PATH = HERE / "survey_responses.csv"
MARGINS_PATH = HERE / "customer_register_margins.csv"

DIMENSIONS = ["block", "gender", "age_band", "appliance_band"]

BLOCK_MAP = {
    "bijakhar": "Bijakhar",
    "beejakhar": "Bijakhar",
    "kosamdih": "Kosamdih",
    "kosam dih": "Kosamdih",
    "tendupani": "Tendupani",
    "tendupaani": "Tendupani",
    "harrabahar": "Harrabahar",
    "harabahar": "Harrabahar",
    "khairwani": "Khairwani",
    "khairwaani": "Khairwani",
}

GENDER_MAP = {
    "m": "Male",
    "male": "Male",
    "f": "Female",
    "female": "Female",
}


def load_and_clean(survey_path: Path):
    """Load survey_responses.csv, apply cleaning rules, and return (clean_df, log_counts)."""
    raw = pd.read_csv(survey_path)
    counts = {"raw_rows": len(raw)}

    # 1. Keep complete interviews only
    comp = raw[raw["status"] == "complete"].copy()
    counts["partial_removed"] = len(raw) - len(comp)
    counts["after_partial"] = len(comp)

    # 2. Keep one interview per customer account (the later complete one)
    comp = comp.sort_values(["call_date", "resp_id"])
    dedup = comp.drop_duplicates("account_no", keep="last").copy()
    counts["duplicate_accounts_removed"] = len(comp) - len(dedup)
    counts["after_dedup"] = len(dedup)

    # 3. Exclude INT-06 rows from 9-10 Oct 2026 (monthly kWh entered instead of appliances)
    int06_mask = (dedup["interviewer_id"] == "INT-06") & (
        dedup["call_date"].isin(["2026-10-09", "2026-10-10"])
    )
    clean = dedup[~int06_mask].copy()
    counts["int06_removed"] = int(int06_mask.sum())
    counts["final_n"] = len(clean)

    # 4. Standardise block and gender
    clean["block"] = clean["block"].astype(str).str.strip().str.lower().map(BLOCK_MAP)
    clean["gender"] = clean["gender"].astype(str).str.strip().str.lower().map(GENDER_MAP)
    if clean["block"].isna().any() or clean["gender"].isna().any():
        raise ValueError("Unmapped block or gender values found after standardisation.")

    # 5. Derive age_band and appliance_band
    clean["age_band"] = pd.cut(
        clean["age_years"],
        bins=[17, 29, 44, 59, 200],
        labels=["18-29", "30-44", "45-59", "60+"],
    ).astype(str)
    clean["appliance_band"] = pd.cut(
        clean["appliances"],
        bins=[0, 2, 5, 200],
        labels=["1-2", "3-5", "6+"],
    ).astype(str)

    # 6. Clean question-level invalid / out-of-scope values
    # Q3: power-cut days in last 30 days cannot exceed 30 (99 = refused)
    clean["q3_clean"] = clean["q3_outage_days"].where(
        (clean["q3_outage_days"] >= 0) & (clean["q3_outage_days"] <= 30)
    )
    # Q5: asked only if has_smartphone == 'Y'
    clean["q5_clean"] = clean["q5_uses_upi"].where(clean["has_smartphone"] == "Y")

    return clean, counts


def rake_weights(df: pd.DataFrame, targets: dict, dims: list, tol: float = 0.001, max_iter: int = 200):
    """Iterative proportional fitting (raking) starting from weight = 1."""
    w = np.ones(len(df), dtype=float)
    for _ in range(max_iter):
        for d in dims:
            for cat in df[d].unique():
                mask = (df[d] == cat).values
                target = targets[(d, cat)]
                w[mask] *= target / w[mask].sum()
        max_err = max(
            abs(w[(df[d] == cat).values].sum() / targets[(d, cat)] - 1.0)
            for d in dims
            for cat in df[d].unique()
        )
        if max_err <= tol:
            break
    return w, max_err


def trim_and_rerake(df: pd.DataFrame, targets: dict, dims: list, cap: float = 65.0, tol: float = 0.001):
    """Rake, then iteratively cap weights at `cap` and re-rake until max/min <= 20 and margins <= tol."""
    w, max_err = rake_weights(df, targets, dims, tol=tol)
    for _ in range(20):
        if w.max() / w.min() <= 20.0 and max_err <= tol:
            break
        w = np.minimum(w, cap)
        # Re-rake from trimmed weights
        for _ in range(200):
            for d in dims:
                for cat in df[d].unique():
                    mask = (df[d] == cat).values
                    w[mask] *= targets[(d, cat)] / w[mask].sum()
            max_err = max(
                abs(w[(df[d] == cat).values].sum() / targets[(d, cat)] - 1.0)
                for d in dims
                for cat in df[d].unique()
            )
            if max_err <= tol:
                break
    return w, max_err


def kish_deff_and_neff(w: np.ndarray):
    """Return (design_effect, effective_sample_size) using Kish's formula."""
    n = len(w)
    deff = n * np.sum(w ** 2) / (np.sum(w) ** 2)
    return deff, n / deff


def estimate_proportion(indicator_mask: np.ndarray, valid_mask: np.ndarray, w: np.ndarray):
    """Compute unweighted %, weighted %, 95% CI, n, and n_eff."""
    v = valid_mask.astype(bool)
    y = indicator_mask[v].astype(float)
    wv = w[v]
    n = int(v.sum())
    unweighted = float(y.mean() * 100.0)
    p = float(np.sum(wv * y) / np.sum(wv))
    _, n_eff = kish_deff_and_neff(wv)
    se = np.sqrt(p * (1.0 - p) / n_eff)
    ci_low = max(0.0, (p - 1.96 * se) * 100.0)
    ci_high = min(100.0, (p + 1.96 * se) * 100.0)
    return {
        "n": n,
        "unweighted": round(unweighted, 2),
        "weighted": round(p * 100.0, 2),
        "ci_low": round(ci_low, 2),
        "ci_high": round(ci_high, 2),
        "n_eff": round(n_eff, 1),
    }


def estimate_mean(values: np.ndarray, valid_mask: np.ndarray, w: np.ndarray):
    """Compute unweighted mean, weighted mean, 95% CI using weighted SD / sqrt(n_eff), n, and n_eff."""
    v = valid_mask.astype(bool)
    y = values[v].astype(float)
    wv = w[v]
    n = int(v.sum())
    unweighted = float(y.mean())
    w_mean = float(np.sum(wv * y) / np.sum(wv))
    w_var = float(np.sum(wv * (y - w_mean) ** 2) / np.sum(wv))
    w_sd = np.sqrt(w_var)
    _, n_eff = kish_deff_and_neff(wv)
    se = w_sd / np.sqrt(n_eff)
    return {
        "n": n,
        "unweighted": round(unweighted, 2),
        "weighted": round(w_mean, 2),
        "ci_low": round(w_mean - 1.96 * se, 2),
        "ci_high": round(w_mean + 1.96 * se, 2),
        "n_eff": round(n_eff, 1),
    }


def compute_all_results(df: pd.DataFrame, w: np.ndarray) -> pd.DataFrame:
    """Compute all board indicators and return a DataFrame."""
    q1_valid = df["q1_payment_pref"].isin([1, 2, 3]).values
    q2_valid = df["q2_evening_supply_rating"].isin([1, 2, 3, 4, 5]).values
    q3_valid = df["q3_clean"].notna().values
    q4_valid = df["q4_appliance_loan_interest"].isin(["Y", "N"]).values
    q5_valid = (df["has_smartphone"] == "Y").values & df["q5_clean"].isin(["Y", "N"]).values
    women_q1_valid = (df["gender"] == "Female").values & q1_valid

    specs = [
        (
            "Prefer digital payment (bank or UPI) (%)",
            "All valid Q1 respondents (excl. 98/99)",
            estimate_proportion(df["q1_payment_pref"].isin([2, 3]).values, q1_valid, w),
        ),
        (
            "Prefer weekly UPI top-ups (%)",
            "All valid Q1 respondents (excl. 98/99)",
            estimate_proportion((df["q1_payment_pref"] == 3).values, q1_valid, w),
        ),
        (
            "Women: prefer digital payment (%)",
            "Female account holders with valid Q1 (excl. 98/99)",
            estimate_proportion(df["q1_payment_pref"].isin([2, 3]).values, women_q1_valid, w),
        ),
        (
            "Evening supply rating (1-5 mean)",
            "All valid Q2 respondents (excl. 98)",
            estimate_mean(df["q2_evening_supply_rating"].values, q2_valid, w),
        ),
        (
            "Evening supply rated Good/Very good (%)",
            "All valid Q2 respondents (excl. 98)",
            estimate_proportion(df["q2_evening_supply_rating"].isin([4, 5]).values, q2_valid, w),
        ),
        (
            "Power-cut days in last 30 days (mean)",
            "Valid Q3 respondents (0-30 days; excl. 99 and >30)",
            estimate_mean(df["q3_clean"].values, q3_valid, w),
        ),
        (
            "Would take appliance loan (%)",
            "All valid Q4 respondents (Y/N; excl. 98)",
            estimate_proportion((df["q4_appliance_loan_interest"] == "Y").values, q4_valid, w),
        ),
        (
            "Smartphone owners using UPI (%)",
            "Smartphone owners (A5=Y) with valid Q5",
            estimate_proportion((df["q5_clean"] == "Y").values, q5_valid, w),
        ),
    ]

    rows = []
    for indicator, base, res in specs:
        rows.append({"indicator": indicator, "base": base, **res})
    return pd.DataFrame(rows)


def plot_sample_vs_register(df: pd.DataFrame, margins_df: pd.DataFrame, out_path: Path):
    """Plot respondent share vs register share for all four dimensions."""
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle("Survey Sample Share vs. Customer Register Share (%)", fontsize=14, fontweight="bold")

    dim_titles = {
        "block": "Block",
        "gender": "Gender",
        "age_band": "Age Band",
        "appliance_band": "Appliance Band",
    }

    for ax, dim in zip(axes.flat, DIMENSIONS):
        sub_m = margins_df[margins_df["dimension"] == dim].copy()
        cats = list(sub_m["category"])
        reg_share = (sub_m["accounts"] / sub_m["accounts"].sum() * 100.0).values
        samp_counts = df[dim].value_counts()
        samp_share = np.array([samp_counts.get(c, 0) / len(df) * 100.0 for c in cats])

        x = np.arange(len(cats))
        width = 0.36
        ax.bar(x - width / 2, samp_share, width, label="Survey sample", color="#4C78A8")
        ax.bar(x + width / 2, reg_share, width, label="Customer register", color="#F58518")
        ax.set_title(dim_titles[dim], fontsize=11, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(cats, rotation=15 if len(cats) > 3 else 0)
        ax.set_ylabel("Share (%)")
        ax.set_ylim(0, max(max(samp_share), max(reg_share)) * 1.18)
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        for i, (s, r) in enumerate(zip(samp_share, reg_share)):
            ax.text(i - width / 2, s + 0.8, f"{s:.1f}%", ha="center", va="bottom", fontsize=8)
            ax.text(i + width / 2, r + 0.8, f"{r:.1f}%", ha="center", va="bottom", fontsize=8)

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", bbox_to_anchor=(0.98, 0.96))
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(out_path, dpi=180)
    plt.close(fig)


def plot_unweighted_vs_weighted(results_df: pd.DataFrame, out_path: Path):
    """Plot unweighted vs weighted estimates with 95% confidence intervals."""
    pct_df = results_df[results_df["indicator"].str.contains(r"\(%\)")].copy()
    mean_df = results_df[~results_df["indicator"].str.contains(r"\(%\)")].copy()

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13, 5.5), gridspec_kw={"width_ratios": [2.2, 1.0]}
    )
    fig.suptitle("Unweighted vs. Weighted Survey Estimates (with 95% CIs)", fontsize=13, fontweight="bold")

    # Left: Percentage indicators
    y_pos = np.arange(len(pct_df))
    h = 0.34
    ax1.barh(y_pos + h / 2, pct_df["unweighted"], h, label="Unweighted", color="#9ECAE9")
    xerr_low = pct_df["weighted"] - pct_df["ci_low"]
    xerr_high = pct_df["ci_high"] - pct_df["weighted"]
    ax1.barh(
        y_pos - h / 2,
        pct_df["weighted"],
        h,
        xerr=[xerr_low, xerr_high],
        capsize=4,
        label="Weighted (95% CI)",
        color="#1F77B4",
    )
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(pct_df["indicator"].str.replace(r" \(%\)", "", regex=True))
    ax1.invert_yaxis()
    ax1.set_xlabel("Percentage (%)")
    ax1.set_xlim(0, 85)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    for i, row in enumerate(pct_df.itertuples()):
        ax1.text(row.unweighted + 0.8, i + h / 2, f"{row.unweighted:.1f}%", va="center", fontsize=8)
        ax1.text(row.ci_high + 0.8, i - h / 2, f"{row.weighted:.1f}%", va="center", fontsize=8, fontweight="bold")

    # Right: Mean indicators
    y2 = np.arange(len(mean_df))
    ax2.barh(y2 + h / 2, mean_df["unweighted"], h, label="Unweighted", color="#9ECAE9")
    m_err_low = mean_df["weighted"] - mean_df["ci_low"]
    m_err_high = mean_df["ci_high"] - mean_df["weighted"]
    ax2.barh(
        y2 - h / 2,
        mean_df["weighted"],
        h,
        xerr=[m_err_low, m_err_high],
        capsize=4,
        label="Weighted (95% CI)",
        color="#1F77B4",
    )
    ax2.set_yticks(y2)
    ax2.set_yticklabels(mean_df["indicator"])
    ax2.invert_yaxis()
    ax2.set_xlabel("Mean score / days")
    ax2.set_xlim(0, 4.5)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for i, row in enumerate(mean_df.itertuples()):
        ax2.text(row.unweighted + 0.08, i + h / 2, f"{row.unweighted:.2f}", va="center", fontsize=8)
        ax2.text(row.ci_high + 0.08, i - h / 2, f"{row.weighted:.2f}", va="center", fontsize=8, fontweight="bold")

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper right", ncol=2, bbox_to_anchor=(0.98, 0.96))
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    plt.savefig(out_path, dpi=180)
    plt.close(fig)


def main():
    margins_df = pd.read_csv(MARGINS_PATH)
    targets = {(r["dimension"], r["category"]): float(r["accounts"]) for _, r in margins_df.iterrows()}

    df, counts = load_and_clean(SURVEY_PATH)
    print("Cleaning counts:", counts)

    # Untrimmed raking
    w_raw, err_raw = rake_weights(df, targets, DIMENSIONS)
    deff_raw, neff_raw = kish_deff_and_neff(w_raw)
    print(
        f"Untrimmed raking: min={w_raw.min():.2f}, max={w_raw.max():.2f}, "
        f"ratio={w_raw.max()/w_raw.min():.2f}, deff={deff_raw:.2f}, n_eff={neff_raw:.1f}, max_err={err_raw:.5f}"
    )

    # Trimmed + re-raked (cap=65)
    w_trim, err_trim = trim_and_rerake(df, targets, DIMENSIONS, cap=65.0)
    deff_trim, neff_trim = kish_deff_and_neff(w_trim)
    print(
        f"Trimmed (cap=65) raking: min={w_trim.min():.2f}, max={w_trim.max():.2f}, "
        f"ratio={w_trim.max()/w_trim.min():.2f}, deff={deff_trim:.2f}, n_eff={neff_trim:.1f}, max_err={err_trim:.5f}"
    )

    df["weight"] = w_trim
    weights_out = df[["resp_id", "block", "gender", "age_band", "appliance_band", "weight"]].copy()
    weights_out["weight"] = weights_out["weight"].round(6)
    weights_out.to_csv(HERE / "weights.csv", index=False)

    # Results table
    results_df = compute_all_results(df, w_trim)
    results_df.to_csv(HERE / "results_table.csv", index=False)
    print("\nResults table:\n", results_df.to_string(index=False))

    # Leave-one-out sensitivity analysis
    sens_rows = []
    for left_out in DIMENSIONS:
        sub_dims = [d for d in DIMENSIONS if d != left_out]
        w_loo, _ = trim_and_rerake(df, targets, sub_dims, cap=65.0)
        res_loo = compute_all_results(df, w_loo)
        for _, r in res_loo.iterrows():
            sens_rows.append(
                {
                    "left_out_variable": left_out,
                    "indicator": r["indicator"],
                    "estimate": r["weighted"],
                }
            )
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(HERE / "sensitivity.csv", index=False)

    # Block-level summary (for the basic 6-step Google Sheet view)
    blk_reg = margins_df[margins_df["dimension"] == "block"].set_index("category")["accounts"]
    blk_samp = df["block"].value_counts()
    blk_rows = []
    for b in ["Bijakhar", "Kosamdih", "Tendupani", "Harrabahar", "Khairwani"]:
        sc = int(blk_samp.get(b, 0))
        rc = int(blk_reg[b])
        ss = sc / len(df)
        rs = rc / blk_reg.sum()
        blk_rows.append(
            {
                "block": b,
                "survey_count": sc,
                "survey_share_pct": round(ss * 100, 2),
                "register_accounts": rc,
                "register_share_pct": round(rs * 100, 2),
                "block_only_weight": round(rs / ss, 4),
            }
        )
    pd.DataFrame(blk_rows).to_csv(HERE / "block_weights_summary.csv", index=False)

    # Charts
    plot_sample_vs_register(df, margins_df, HERE / "sample_vs_register.png")
    plot_unweighted_vs_weighted(results_df, HERE / "unweighted_vs_weighted.png")
    print("\nSaved weights.csv, results_table.csv, sensitivity.csv, block_weights_summary.csv, and charts.")


if __name__ == "__main__":
    main()
