"""Static PNG charts for the README, built from the SQL and model result tables."""
from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import config  # noqa: E402

BLUE, RED, GREY = "#257de0", "#d6423f", "#b9c2cc"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 160,
    "font.size": 10,
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": TEXT,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "legend.frameon": False,
})


def _save(fig, out_dir: Path, name: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
    return path


def _rate_bars(ax, labels, rates, overall: float, highlight_max: bool = True) -> None:
    """Vertical attrition-rate bars; the worst bar is red, the rest blue; a dashed line marks the average."""
    worst = max(rates) if highlight_max else None
    colors = [RED if r == worst else BLUE for r in rates]
    ax.bar(labels, rates, color=colors, width=0.6, edgecolor="white", linewidth=2)
    for i, r in enumerate(rates):
        ax.text(i, r + 0.8, f"{r:.1f}%", ha="center", va="bottom", color=TEXT, fontsize=9)
    ax.axhline(overall, color=MUTED, lw=1, ls="--")
    ax.text(len(labels) - 0.5, overall + 0.8, f"all employees {overall:.1f}%", ha="right", color=MUTED, fontsize=8)
    ax.set_ylim(0, max(rates) * 1.18)
    ax.xaxis.grid(False)
    ax.set_ylabel("Attrition rate (%)")


def _hbar_rates(ax, labels, rates, overall: float) -> None:
    """Horizontal attrition-rate bars, highest on top; bars above the average are red."""
    colors = [RED if r > overall else BLUE for r in rates]
    ax.barh(labels, rates, color=colors, height=0.6, edgecolor="white", linewidth=2)
    for i, r in enumerate(rates):
        ax.text(r + 0.5, i, f"{r:.1f}%", va="center", color=TEXT, fontsize=8.5)
    ax.axvline(overall, color=MUTED, lw=1, ls="--")
    ax.text(overall + 0.4, len(labels) - 0.45, f"all employees {overall:.1f}%", color=MUTED, fontsize=8)
    ax.set_xlim(0, max(rates) * 1.15)
    ax.set_xlabel("Attrition rate (%)")
    ax.yaxis.grid(False)


def job_roles(df: pd.DataFrame, overall: float, out_dir: Path) -> Path:
    d = df.sort_values("attrition_rate_pct")
    labels = [f"{r.job_role} (n={r.employees})" for r in d.itertuples()]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    _hbar_rates(ax, labels, list(d["attrition_rate_pct"]), overall)
    top = df.iloc[0]
    ax.set_title(f"{top['job_role']}s leave at {top['attrition_rate_pct']:.0f}%; "
                 f"directors and managers at 2-7%")
    return _save(fig, out_dir, "01_attrition_by_job_role")


def overtime_by_level(df: pd.DataFrame, out_dir: Path) -> Path:
    p = df.pivot(index="job_level", columns="overtime", values="attrition_rate_pct")
    n = df.pivot(index="job_level", columns="overtime", values="employees")
    x = range(len(p))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for off, col, color, label in [(-w / 2, "No", BLUE, "No overtime"), (w / 2, "Yes", RED, "Overtime")]:
        ax.bar([i + off for i in x], p[col], width=w, color=color, edgecolor="white", linewidth=2, label=label)
        for i, (v, c) in enumerate(zip(p[col], n[col])):
            ax.text(i + off, v + 0.8, f"{v:.0f}%\n(n={int(c)})", ha="center", va="bottom", fontsize=7.5, color=TEXT)
    ax.set_xticks(list(x), [f"Level {lv}" for lv in p.index])
    ax.set_ylabel("Attrition rate (%)")
    ax.set_ylim(0, p.to_numpy().max() * 1.25)
    ax.xaxis.grid(False)
    ax.legend(loc="upper right")
    ax.set_title(f"Overtime raises attrition at every job level; at level 1 it reaches "
                 f"{p.loc[1, 'Yes']:.0f}%\n(vs {p.loc[1, 'No']:.0f}% for level-1 staff without overtime)")
    return _save(fig, out_dir, "02_overtime_by_job_level")


def tenure(df: pd.DataFrame, overall: float, out_dir: Path) -> Path:
    fig, ax = plt.subplots(figsize=(7.5, 4))
    labels = [b.split(". ", 1)[1] for b in df["tenure_band"]]
    _rate_bars(ax, labels, list(df["attrition_rate_pct"]), overall)
    ax.set_xlabel("Years at the company")
    first2 = df.iloc[1]["cumulative_leaver_share_pct"]
    ax.set_title(f"A third of employees with 0-1 years at the company left;\n{first2:.0f}% of all leavers "
                 f"had been there 2 years or less")
    return _save(fig, out_dir, "03_attrition_by_tenure")


SCORE_NAMES = {"environment_satisfaction": "Environment satisfaction", "job_satisfaction": "Job satisfaction",
               "relationship_satisfaction": "Relationship satisfaction", "work_life_balance": "Work-life balance",
               "job_involvement": "Job involvement"}


def engagement(df: pd.DataFrame, out_dir: Path) -> Path:
    p = df.pivot(index="score_name", columns="score", values="attrition_rate_pct")
    p = p.assign(gap=p[1] - p[4]).sort_values("gap")
    y = range(len(p))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    for i, (_, r) in enumerate(p.iterrows()):
        ax.plot([r[4], r[1]], [i, i], color=GREY, lw=2, zorder=1)
    ax.scatter(p[1], y, color=RED, s=60, zorder=2, label="Score 1 (lowest)")
    ax.scatter(p[4], y, color=BLUE, s=60, zorder=2, label="Score 4 (highest)")
    ax.set_yticks(list(y), [SCORE_NAMES[s] for s in p.index])
    ax.set_xlabel("Attrition rate (%)")
    ax.set_xlim(0, p[1].max() * 1.15)
    ax.legend(loc="lower right")
    ax.set_title("Low job involvement and bad work-life balance go with\n"
                 "the most leaving; relationship satisfaction matters least")
    return _save(fig, out_dir, "04_engagement_scores")


def factor_strength(df: pd.DataFrame, out_dir: Path) -> Path:
    d = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = [BLUE if s else GREY for s in d["significant_at_1pct"]]
    ax.barh(d["label"], d["cramers_v"], color=colors, height=0.6, edgecolor="white", linewidth=1)
    for i, v in enumerate(d["cramers_v"]):
        ax.text(v + 0.003, i, f"{v:.2f}", va="center", fontsize=8, color=TEXT)
    ax.set_xlabel("Strength of association with leaving (Cramer's V).\n"
                  "Blue = significant at 1% (chi-square test); grey = not")
    ax.set_xlim(0, d["cramers_v"].max() * 1.15)
    ax.yaxis.grid(False)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.set_title("Which factors matter: overtime and job role lead;\ngender and performance rating show no link")
    return _save(fig, out_dir, "05_factor_strength")


def odds_ratios(df: pd.DataFrame, out_dir: Path) -> Path:
    d = df.sort_values("odds_ratio")
    fig, ax = plt.subplots(figsize=(10, 7))
    colors = [RED if v > 1 else BLUE for v in d["odds_ratio"]]
    ax.barh(d["label"], d["odds_ratio"] - 1, left=1, color=colors, height=0.6, edgecolor="white", linewidth=1)
    ax.axvline(1, color=MUTED, lw=1)
    ax.set_xscale("log")
    ticks = [0.3, 0.5, 0.7, 1, 1.5, 2, 3, 5]
    ax.set_xticks(ticks, [f"{t:g}x" for t in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Odds ratio (log scale). Above 1x = higher odds of leaving, below 1x = lower,\n"
                  "holding every other feature in the model fixed")
    ax.yaxis.grid(False)
    ax.tick_params(axis="y", labelsize=8.5)
    ax.set_title("Attrition model: what goes with leaving\n(associations, not causes; age, gender and marital status excluded)")
    return _save(fig, out_dir, "06_model_odds_ratios")


def gains(df: pd.DataFrame, out_dir: Path) -> Path:
    x = [0] + [d * 10 for d in df["risk_decile"]]
    y = [0] + list(df["cumulative_leaver_capture_pct"])
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    ax.plot(x, y, color=BLUE, lw=2, marker="o", ms=5, label="Model (out-of-fold scores)")
    ax.plot([0, 100], [0, 100], color=GREY, lw=1.5, ls="--", label="Random order")
    top2 = df.set_index("risk_decile").loc[2, "cumulative_leaver_capture_pct"]
    ax.annotate(f"top 20% riskiest employees\ninclude {top2:.0f}% of leavers", xy=(20, top2), xytext=(32, top2 - 22),
                arrowprops={"arrowstyle": "-", "color": MUTED}, color=TEXT, fontsize=9)
    ax.set_xlabel("Employees reviewed, riskiest first (%)")
    ax.set_ylabel("Leavers reached (%)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 102)
    ax.legend(loc="lower right")
    ax.set_title("Cumulative gains: the model finds leavers\nfar faster than random")
    return _save(fig, out_dir, "07_model_gains")


def retention_targets(df: pd.DataFrame, out_dir: Path, top: int = 6) -> Path:
    d = df.head(top).iloc[::-1]
    labels = [f"{r.job_role}" for r in d.itertuples()]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.barh(labels, d["active_high_risk_employees"], color=BLUE, height=0.6, edgecolor="white", linewidth=2)
    for i, r in enumerate(d.itertuples()):
        ax.text(r.active_high_risk_employees + 0.4, i,
                f"{r.active_high_risk_employees}  ({r.overtime_share_pct:.0f}% on overtime)",
                va="center", color=TEXT, fontsize=8.5)
    ax.set_xlim(0, d["active_high_risk_employees"].max() * 1.45)
    ax.set_xlabel("Current employees in the top 20% of predicted risk")
    ax.yaxis.grid(False)
    total = int(df["active_high_risk_employees"].sum())
    ax.set_title(f"Where to start: {total} current employees are high risk;\n"
                 f"most are lab technicians, research scientists and sales staff")
    return _save(fig, out_dir, "08_retention_targets")


def make_all(results: dict[str, pd.DataFrame], out_dir: Path = config.FIGURES_DIR) -> list[Path]:
    overall = float(results["01_overall_kpis"]["attrition_rate_pct"].iloc[0])
    return [
        job_roles(results["03_attrition_by_job_role"], overall, out_dir),
        overtime_by_level(results["11_overtime_by_job_level"], out_dir),
        tenure(results["05_attrition_by_tenure"], overall, out_dir),
        engagement(results["08_engagement_scores"], out_dir),
        factor_strength(results["factor_significance"], out_dir),
        odds_ratios(results["model_coefficients"], out_dir),
        gains(results["13_model_lift_by_decile"], out_dir),
        retention_targets(results["14_retention_targets"], out_dir),
    ]
