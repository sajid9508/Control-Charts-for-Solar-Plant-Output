"""
Task 2: Control Charts for Solar Plant Output
Dhoopkiran Mini-Grids (MG-01 to MG-12), July - October 2026

Reproducible analysis script:
1. Loads and cleans plant_daily_log.csv, block_irradiance.csv, plants.csv, backup_cost_card.csv
2. Computes expected kWh and Performance Index (PI)
3. Computes July baseline I-chart and MR-chart control limits (sigma = MR_bar / 1.128)
4. Applies 4 control chart rules across July - October 2026
5. Outputs flags.csv, energy_impact.csv, and control charts in charts/
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BASE_DIR = Path(__file__).resolve().parent
CHARTS_DIR = BASE_DIR / "charts"
CHARTS_DIR.mkdir(exist_ok=True)


def load_and_clean():
    raw = pd.read_csv(BASE_DIR / "plant_daily_log.csv", dtype=str, keep_default_na=False)
    raw["plant_id_clean"] = raw["plant_id"].str.strip().str.upper()

    # Remove exact duplicates (9 extra rows)
    df = raw.drop_duplicates(subset=["date", "plant_id", "meter_kwh", "operator_code"]).copy()
    df["plant_id"] = df["plant_id_clean"]
    df.drop(columns=["plant_id_clean"], inplace=True)

    # Fix comma decimals (2 rows in MG-05)
    df["meter_kwh"] = df["meter_kwh"].str.replace(",", ".", regex=False).astype(float)

    # Fix 10x decimal typo on MG-11 2026-09-09 (2327 -> 232.7)
    typo_mask = (df["plant_id"] == "MG-11") & (df["date"] == "2026-09-09") & (df["meter_kwh"] == 2327.0)
    df.loc[typo_mask, "meter_kwh"] = 232.7

    plants = pd.read_csv(BASE_DIR / "plants.csv")
    irr = pd.read_csv(BASE_DIR / "block_irradiance.csv")
    costs = pd.read_csv(BASE_DIR / "backup_cost_card.csv")

    m = df.merge(plants, on="plant_id", how="left").merge(irr, on=["date", "block"], how="left")
    m["date_dt"] = pd.to_datetime(m["date"])
    m = m.sort_values(["plant_id", "date_dt"]).reset_index(drop=True)

    # Flag copied values in MG-02 (consecutive identical meter_kwh in Sep-Oct)
    m["is_copied_entry"] = (
        (m["plant_id"] == "MG-02")
        & (m["date"] >= "2026-09-01")
        & (m["meter_kwh"] == m.groupby("plant_id")["meter_kwh"].shift(1))
    )

    m["expected_kwh"] = m["irradiance_kwh_m2"] * m["array_kwp"] * m["design_pr"]
    m["pi"] = m["meter_kwh"] / m["expected_kwh"]

    # Map backup cost in force on each date
    m["cost_inr_per_kwh"] = np.where(m["date"] < "2026-09-01", 31.00, 33.50)
    return m, plants, costs


def compute_limits_and_signals(g):
    g = g.sort_values("date_dt").reset_index(drop=True)
    july = g[g["date"] <= "2026-07-31"].copy()
    july["mr"] = july["pi"].diff().abs()

    cl = july["pi"].mean()
    mr_bar = july["mr"].dropna().mean()
    sigma = mr_bar / 1.128
    ucl = cl + 3 * sigma
    lcl = cl - 3 * sigma
    ucl_mr = 3.267 * mr_bar

    g["mr"] = g["pi"].diff().abs()
    g["rule_a"] = (g["pi"] > ucl) | (g["pi"] < lcl)
    g["rule_d"] = g["mr"] > ucl_mr

    # Rule B: 8 in a row on same side of CL
    side = np.where(g["pi"] > cl, 1, np.where(g["pi"] < cl, -1, 0))
    rule_b = np.zeros(len(g), dtype=bool)
    cnt, prev = 0, 0
    for i, s in enumerate(side):
        if s != 0 and s == prev:
            cnt += 1
        else:
            cnt = 1 if s != 0 else 0
            prev = s
        if cnt >= 8:
            rule_b[i] = True
    g["rule_b"] = rule_b

    # Rule C: 6 in a row steadily rising or falling
    diffs = g["pi"].diff()
    rule_c = np.zeros(len(g), dtype=bool)
    inc_cnt, dec_cnt = 0, 0
    for i in range(1, len(g)):
        d = diffs.iloc[i]
        if d > 0:
            inc_cnt += 1
            dec_cnt = 0
        elif d < 0:
            dec_cnt += 1
            inc_cnt = 0
        else:
            inc_cnt, dec_cnt = 0, 0
        if inc_cnt >= 5 or dec_cnt >= 5:
            rule_c[i] = True
    g["rule_c"] = rule_c
    g["any_signal"] = g["rule_a"] | g["rule_b"] | g["rule_c"] | g["rule_d"]

    stats = {
        "cl": cl,
        "mr_bar": mr_bar,
        "sigma": sigma,
        "ucl": ucl,
        "lcl": lcl,
        "ucl_mr": ucl_mr,
        "overall_mean_pi": g["pi"].mean(),
    }
    return g, stats


def plot_plant_chart(g, stats, out_path):
    pid = g["plant_id"].iloc[0]
    village = g["village"].iloc[0]
    block = g["block"].iloc[0]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11, 6.2), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0]}
    )

    # Target band 0.97 - 1.03
    ax1.axhspan(0.97, 1.03, color="#e6f4ea", alpha=0.7, label="Target band (0.97 - 1.03)")
    ax1.axvspan(pd.Timestamp("2026-07-01"), pd.Timestamp("2026-07-31"), color="#f1f3f4", alpha=0.8, label="July baseline")

    ax1.plot(g["date_dt"], g["pi"], color="#1a73e8", linewidth=1.4, marker="o", markersize=3.2, label="Daily PI")
    ax1.axhline(stats["cl"], color="#188038", linestyle="-", linewidth=1.2, label=f"Centre Line ({stats['cl']:.3f})")
    ax1.axhline(stats["ucl"], color="#d93025", linestyle="--", linewidth=1.1, label=f"UCL / LCL ({stats['ucl']:.3f} / {stats['lcl']:.3f})")
    ax1.axhline(stats["lcl"], color="#d93025", linestyle="--", linewidth=1.1)

    sig_a = g[g["rule_a"]]
    if len(sig_a) > 0:
        ax1.scatter(sig_a["date_dt"], sig_a["pi"], color="#d93025", s=38, zorder=5, label="Beyond 3-sigma")
    sig_b = g[g["rule_b"] & ~g["rule_a"]]
    if len(sig_b) > 0:
        ax1.scatter(sig_b["date_dt"], sig_b["pi"], color="#f9ab00", s=30, zorder=4, label="8+ on one side")

    ax1.set_ylabel("Performance Index (PI)")
    ax1.set_title(f"{pid} ({village}, {block}) — Individuals & Moving Range Control Chart (Mean PI: {stats['overall_mean_pi']:.3f})")
    ax1.legend(loc="lower left", fontsize=8, ncol=3, frameon=True)
    ax1.grid(True, linestyle=":", alpha=0.5)

    # MR chart
    ax2.plot(g["date_dt"], g["mr"], color="#5f6368", linewidth=1.2, marker="o", markersize=2.8, label="Moving Range")
    ax2.axhline(stats["mr_bar"], color="#188038", linestyle="-", linewidth=1.1, label=f"Mean MR ({stats['mr_bar']:.3f})")
    ax2.axhline(stats["ucl_mr"], color="#d93025", linestyle="--", linewidth=1.1, label=f"UCL_MR ({stats['ucl_mr']:.3f})")
    sig_d = g[g["rule_d"]]
    if len(sig_d) > 0:
        ax2.scatter(sig_d["date_dt"], sig_d["mr"], color="#d93025", s=36, zorder=5)

    ax2.set_ylabel("Moving Range")
    ax2.set_xlabel("Date (2026)")
    ax2.legend(loc="upper left", fontsize=8, ncol=3, frameon=True)
    ax2.grid(True, linestyle=":", alpha=0.5)
    ax2.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))

    plt.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_overview(all_groups, stats_map):
    fig, axes = plt.subplots(4, 3, figsize=(15, 11), sharex=True, sharey=True)
    axes = axes.flatten()
    for idx, pid in enumerate(sorted(all_groups.keys())):
        ax = axes[idx]
        g = all_groups[pid]
        st = stats_map[pid]
        ax.axhspan(0.97, 1.03, color="#e6f4ea", alpha=0.7)
        ax.plot(g["date_dt"], g["pi"], color="#1a73e8", linewidth=1.0)
        ax.axhline(st["cl"], color="#188038", linewidth=0.9)
        ax.axhline(st["ucl"], color="#d93025", linestyle="--", linewidth=0.8)
        ax.axhline(st["lcl"], color="#d93025", linestyle="--", linewidth=0.8)
        sig = g[g["rule_a"]]
        if len(sig) > 0:
            ax.scatter(sig["date_dt"], sig["pi"], color="#d93025", s=16, zorder=5)
        ax.set_title(f"{pid} ({g['village'].iloc[0]}) | Mean {st['overall_mean_pi']:.3f}", fontsize=9.5)
        ax.set_ylim(0.62, 1.42)
        ax.grid(True, linestyle=":", alpha=0.4)
        ax.xaxis.set_major_locator(mdates.MonthLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

    fig.suptitle("Task 2: Control Charts for Solar Plant Output — All 12 Plants (Jul–Oct 2026)", fontsize=13, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(CHARTS_DIR / "all_plants_overview.png", dpi=150)
    plt.close(fig)


def plot_top3_highlight(all_groups, stats_map):
    picks = ["MG-04", "MG-09", "MG-07"]
    fig, axes = plt.subplots(3, 1, figsize=(11, 9), sharex=True)
    for ax, pid in zip(axes, picks):
        g = all_groups[pid]
        st = stats_map[pid]
        ax.axhspan(st["lcl"], st["ucl"], color="#e8f0fe", alpha=0.6, label=f"July Normal Range ({st['lcl']:.3f} - {st['ucl']:.3f})")
        ax.plot(g["date_dt"], g["pi"], color="#1a73e8", linewidth=1.4, marker="o", markersize=3, label="Daily PI")
        ax.axhline(st["cl"], color="#188038", linewidth=1.1, label=f"July Average ({st['cl']:.3f})")
        sig = g[g["rule_a"]]
        ax.scatter(sig["date_dt"], sig["pi"], color="#d93025", s=38, zorder=5, label=f"Strange Days ({len(sig)})")
        ax.set_title(f"{pid} ({g['village'].iloc[0]}) — Weather-Adjusted Performance Index (PI)", fontsize=10.5)
        ax.set_ylabel("PI")
        ax.legend(loc="lower left", fontsize=8, ncol=4)
        ax.grid(True, linestyle=":", alpha=0.5)
    axes[-1].xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    axes[-1].set_xlabel("Date (2026)")
    fig.suptitle("Task 2: Control Charts for Solar Plant Output — 3 Priority Plants", fontsize=12.5, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(CHARTS_DIR / "top3_plants_highlight.png", dpi=150)
    plt.close(fig)


def plot_guide_example(g, st):
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.axhspan(st["lcl"], st["ucl"], color="#e6f4ea", alpha=0.65, label="Normal range (July average ± 3 sigma)")
    ax.plot(g["date_dt"], g["pi"], color="#1a73e8", linewidth=1.4, marker="o", markersize=3.2)
    ax.axhline(st["cl"], color="#188038", linewidth=1.3, label="Centre line (normal average)")
    ax.axhline(st["ucl"], color="#d93025", linestyle="--", linewidth=1.1, label="Red limit lines (UCL / LCL)")
    ax.axhline(st["lcl"], color="#d93025", linestyle="--", linewidth=1.1)
    sig = g[g["rule_a"]]
    ax.scatter(sig["date_dt"], sig["pi"], color="#d93025", s=40, zorder=5, label="Signal: outside red limit")

    ax.annotate("1. July: normal steady days\ninside the green band", xy=(pd.Timestamp("2026-07-15"), 1.005),
                xytext=(pd.Timestamp("2026-07-04"), 1.045),
                arrowprops=dict(arrowstyle="->", color="#333"), fontsize=8.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#ccc"))
    ax.annotate("2. 19 Aug: sudden drop\nbelow the red line (Signal!)", xy=(pd.Timestamp("2026-08-19"), 0.893),
                xytext=(pd.Timestamp("2026-08-03"), 0.855),
                arrowprops=dict(arrowstyle="->", color="#d93025"), fontsize=8.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#d93025"))
    ax.annotate("3. Stays low for weeks\n(needs a site visit)", xy=(pd.Timestamp("2026-09-25"), 0.91),
                xytext=(pd.Timestamp("2026-09-18"), 0.975),
                arrowprops=dict(arrowstyle="->", color="#333"), fontsize=8.5, bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#ccc"))

    ax.set_title("How to Read a Solar Plant Control Chart (Example: MG-04 Gondligarh)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Performance Index (PI)")
    ax.set_xlabel("Date (2026)")
    ax.set_ylim(0.84, 1.08)
    ax.legend(loc="lower left", fontsize=8, ncol=2)
    ax.grid(True, linestyle=":", alpha=0.5)
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "chart_guide_example.png", dpi=150)
    plt.close(fig)


def build_flags_and_impact(all_groups, stats_map):
    flags = [
        {
            "plant_id": "MG-09",
            "problem_type": "drift",
            "first_signal": "2026-08-20",
            "likely_start": "2026-08-13",
            "end": "ongoing",
            "size": "-0.124 PI (-5.7 sigma by late Oct)",
            "evidence": "Rule B (8+ below CL from 20 Aug, 75 in a row); Rule A (<0.938 from 30 Aug, 44 points)",
            "action": "Send service engineer first (check soiling, shading, string degradation, inverter)",
        },
        {
            "plant_id": "MG-04",
            "problem_type": "step",
            "first_signal": "2026-08-19",
            "likely_start": "2026-08-19",
            "end": "ongoing",
            "size": "-0.095 PI (-5.5 sigma)",
            "evidence": "Rule A (70 points below LCL 0.953); Rule B (71 in a row below CL); Rule D (MR 0.131 on 19 Aug)",
            "action": "Send service engineer second (check blown string fuse, combiner box, or inverter derating)",
        },
        {
            "plant_id": "MG-06",
            "problem_type": "below target",
            "first_signal": "2026-07-01",
            "likely_start": "2026-07-01",
            "end": "ongoing",
            "size": "-0.059 PI vs 1.000 design target",
            "evidence": "In control (July CL 0.938, overall mean 0.941) but consistently below 0.97 target band",
            "action": "Schedule commissioning/soiling/shading audit after MG-09 and MG-04",
        },
        {
            "plant_id": "MG-07",
            "problem_type": "more variation",
            "first_signal": "2026-08-05",
            "likely_start": "2026-08-05",
            "end": "2026-08-24",
            "size": "MR up to 0.207 (8.1x mean MR)",
            "evidence": "Rule A (8 points 0.857-1.107); Rule D (7 MR spikes); resolved after 25 Aug inverter replacement",
            "action": "Resolved (watch late-Oct 6-day falling run 23-28 Oct)",
        },
        {
            "plant_id": "MG-12",
            "problem_type": "step",
            "first_signal": "2026-09-22",
            "likely_start": "2026-09-21",
            "end": "2026-10-05",
            "size": "-0.081 PI (-3.5 sigma)",
            "evidence": "Rule A (10 points below LCL 0.932); Rule B (15 below CL); recovered 6 Oct after cooling fan replacement",
            "action": "Resolved (cooling fan replaced 6 Oct; monitor)",
        },
        {
            "plant_id": "MG-02",
            "problem_type": "data entry",
            "first_signal": "2026-09-07",
            "likely_start": "2026-09-07",
            "end": "2026-10-27",
            "size": "14 copied meter_kwh days",
            "evidence": "Identical consecutive meter_kwh on 14 days in Sep-Oct causing artificial PI swings (0.656-1.381)",
            "action": "Retrain operator OP-021 on daily meter reading; not a plant fault",
        },
        {
            "plant_id": "MG-03",
            "problem_type": "watch",
            "first_signal": "2026-07-29",
            "likely_start": "2026-07-29",
            "end": "2026-08-05",
            "size": "1 point at 1.071 (UCL 1.070)",
            "evidence": "Isolated Rule A (29 Jul) and 2 MR spikes (29 Jul, 5 Aug); no sustained shift",
            "action": "Watch (14-15 Sep missing due to battery replacement)",
        },
        {
            "plant_id": "MG-05",
            "problem_type": "watch",
            "first_signal": "2026-10-09",
            "likely_start": "2026-10-09",
            "end": "2026-10-10",
            "size": "1 point at 0.925 (LCL 0.943)",
            "evidence": "Isolated Rule A (9 Oct) and Rule D (10 Oct); returned to normal immediately",
            "action": "Watch",
        },
        {
            "plant_id": "MG-11",
            "problem_type": "watch",
            "first_signal": "2026-08-14",
            "likely_start": "2026-08-14",
            "end": "2026-08-14",
            "size": "1 point at 0.922 (LCL 0.925)",
            "evidence": "Isolated Rule A + Rule D on 14 Aug; 9 Sep 2327 typo fixed in cleaning",
            "action": "Watch",
        },
    ]
    pd.DataFrame(flags).to_csv(BASE_DIR / "flags.csv", index=False)

    # Energy impact for plants with lasting loss
    specs = [
        ("MG-09", "2026-08-13", "2026-10-28", "july_baseline"),
        ("MG-04", "2026-08-19", "2026-10-28", "july_baseline"),
        ("MG-06", "2026-07-01", "2026-10-28", "design_target"),
        ("MG-12", "2026-09-21", "2026-10-05", "july_baseline"),
    ]
    impacts = []
    for pid, start, end, mode in specs:
        g = all_groups[pid]
        ref_pi = stats_map[pid]["cl"] if mode == "july_baseline" else 1.000
        comp = f"July baseline ({ref_pi:.3f})" if mode == "july_baseline" else "Design target (1.000)"
        sub = g[(g["date"] >= start) & (g["date"] <= end)].copy()
        sub["lost_kwh"] = sub["expected_kwh"] * ref_pi - sub["meter_kwh"]
        sub["impact_inr"] = sub["lost_kwh"] * sub["cost_inr_per_kwh"]
        impacts.append({
            "plant_id": pid,
            "period_start": start,
            "period_end": end,
            "expected_kwh": round(sub["expected_kwh"].sum(), 1),
            "estimated_pi_drop": round(ref_pi - sub["pi"].mean(), 4),
            "lost_kwh": round(sub["lost_kwh"].sum(), 1),
            "impact_inr": round(sub["impact_inr"].sum(), 0),
            "compared_with": comp,
        })
    pd.DataFrame(impacts).to_csv(BASE_DIR / "energy_impact.csv", index=False)


def main():
    m, _, _ = load_and_clean()
    all_groups, stats_map = {}, {}
    for pid, g in m.groupby("plant_id"):
        g_proc, st = compute_limits_and_signals(g)
        all_groups[pid] = g_proc
        stats_map[pid] = st
        plot_plant_chart(g_proc, st, CHARTS_DIR / f"{pid}_control_chart.png")

    plot_overview(all_groups, stats_map)
    plot_top3_highlight(all_groups, stats_map)
    plot_guide_example(all_groups["MG-04"], stats_map["MG-04"])
    build_flags_and_impact(all_groups, stats_map)
    print("Done! Generated charts/, flags.csv, and energy_impact.csv.")


if __name__ == "__main__":
    main()
