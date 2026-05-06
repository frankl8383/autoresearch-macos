"""
Create publication-style figures for the PubMedQA prediction-level audit.

Outputs:
  - confusion heatmaps
  - prediction distribution grouped bar plot
  - paired bootstrap forest plot
  - combined multi-panel figure

Usage:
    uv run python analysis/plot_prediction_audit_figures.py \
      --audit-dir outputs/prediction_level_audit \
      --outdir outputs/figures/prediction_audit
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


LABELS = ["yes", "no", "maybe"]
CONFIG_ORDER = ["agent_aux_a20f5b7", "random_primary_best_7147e14", "majority_val"]
CONFIG_LABELS = {
    "agent_aux_a20f5b7": "Agent auxiliary",
    "random_primary_best_7147e14": "Random primary",
    "majority_val": "Majority",
}
CLASS_COLORS = {
    "yes": "#0072B2",
    "no": "#E69F00",
    "maybe": "#CC79A7",
}
MODEL_COLORS = {
    "agent_aux_a20f5b7": "#0072B2",
    "random_primary_best_7147e14": "#E69F00",
    "majority_val": "#7A7A7A",
}


def set_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })


def save_all(fig: plt.Figure, outdir: Path, stem: str) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(outdir / f"{stem}.{ext}", bbox_inches="tight")


def read_table(audit_dir: Path, name: str) -> pd.DataFrame:
    return pd.read_csv(audit_dir / name, sep="\t")


def confusion_arrays(confusion: pd.DataFrame, config: str) -> tuple[np.ndarray, np.ndarray]:
    subset = confusion[confusion["config_name"] == config]
    rates = np.zeros((len(LABELS), len(LABELS)), dtype=float)
    counts = np.zeros((len(LABELS), len(LABELS)), dtype=float)
    for i, truth in enumerate(LABELS):
        for j, pred in enumerate(LABELS):
            row = subset[(subset["truth"] == truth) & (subset["prediction"] == pred)].iloc[0]
            rates[i, j] = float(row["mean_row_rate"])
            counts[i, j] = float(row["mean_count"])
    return rates, counts


def plot_confusion_heatmaps(confusion: pd.DataFrame, outdir: Path) -> plt.Figure:
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.4), constrained_layout=True)
    for ax, config in zip(axes, CONFIG_ORDER):
        rates, counts = confusion_arrays(confusion, config)
        im = ax.imshow(rates, vmin=0, vmax=1, cmap="cividis")
        ax.set_title(CONFIG_LABELS[config])
        ax.set_xticks(range(len(LABELS)), LABELS)
        ax.set_yticks(range(len(LABELS)), LABELS)
        ax.set_xlabel("Predicted")
        if ax is axes[0]:
            ax.set_ylabel("True")
        for i in range(len(LABELS)):
            for j in range(len(LABELS)):
                text_color = "white" if rates[i, j] > 0.55 else "black"
                ax.text(
                    j,
                    i,
                    f"{counts[i, j]:.1f}\n{100 * rates[i, j]:.0f}%",
                    ha="center",
                    va="center",
                    color=text_color,
                    fontsize=8,
                )
        ax.tick_params(length=0)
    cbar = fig.colorbar(im, ax=axes, shrink=0.82, pad=0.02)
    cbar.set_label("Row-normalized rate")
    fig.suptitle("Mean PubMedQA Validation Confusion Patterns Across Five Seeds", y=1.04, fontsize=12)
    save_all(fig, outdir, "confusion_heatmaps")
    return fig


def plot_prediction_distribution(distribution: pd.DataFrame, outdir: Path) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8.8, 4.2))
    x = np.arange(len(CONFIG_ORDER))
    width = 0.22
    offsets = {"yes": -width, "no": 0.0, "maybe": width}
    for label in LABELS:
        rows = []
        for config in CONFIG_ORDER:
            row = distribution[(distribution["config_name"] == config) & (distribution["label"] == label)].iloc[0]
            rows.append(row)
        values = [100 * float(row["predicted_fraction_mean"]) for row in rows]
        errors = [100 * float(row["predicted_fraction_sd"]) for row in rows]
        ax.bar(
            x + offsets[label],
            values,
            width,
            yerr=errors,
            capsize=3,
            color=CLASS_COLORS[label],
            edgecolor="#333333",
            linewidth=0.5,
            label=label,
        )
    truth_fracs = []
    for config in CONFIG_ORDER:
        yes_row = distribution[(distribution["config_name"] == config) & (distribution["label"] == "yes")].iloc[0]
        truth_fracs.append({
            label: 100 * float(distribution[(distribution["config_name"] == config) & (distribution["label"] == label)].iloc[0]["support_fraction_mean"])
            for label in LABELS
        })
    for label in LABELS:
        ax.hlines(
            truth_fracs[0][label],
            x[0] - 0.42,
            x[-1] + 0.42,
            colors=CLASS_COLORS[label],
            linestyles="dashed",
            linewidth=1.1,
            alpha=0.65,
        )
    ax.set_xticks(x, [CONFIG_LABELS[c] for c in CONFIG_ORDER])
    ax.set_ylabel("Predicted label share (%)")
    ax.set_ylim(0, 105)
    ax.set_title("Prediction Distribution on PubMedQA Validation")
    ax.grid(axis="y", color="#DDDDDD", linewidth=0.7)
    ax.legend(
        title="Predicted label",
        loc="upper left",
        bbox_to_anchor=(1.01, 1.0),
        frameon=False,
        borderaxespad=0.0,
    )
    ax.text(
        0.01,
        -0.20,
        "Dashed lines show true validation label prevalence: yes 55.3%, no 34.0%, maybe 10.7%.",
        transform=ax.transAxes,
        fontsize=8,
        color="#444444",
    )
    save_all(fig, outdir, "prediction_distribution")
    return fig


def metric_label(metric: str) -> str:
    return {
        "macro_f1": "Macro-F1",
        "f1_no": "F1-no",
        "f1_yes": "F1-yes",
        "f1_maybe": "F1-maybe",
        "accuracy": "Accuracy",
        "brier": "Brier",
    }.get(metric, metric)


def comparison_label(right: str, metric: str) -> str:
    comparator = {
        "random_primary_best_7147e14": "Random",
        "majority_val": "Majority",
    }.get(right, right)
    return f"vs {comparator}: {metric_label(metric)}"


def plot_forest(diffs: pd.DataFrame, outdir: Path) -> plt.Figure:
    keep = diffs[
        (diffs["left"] == "agent_aux_a20f5b7")
        & (diffs["right"].isin(["random_primary_best_7147e14", "majority_val"]))
        & (diffs["metric"].isin(["macro_f1", "f1_no", "f1_yes", "f1_maybe", "accuracy", "brier"]))
    ].copy()
    order = [
        ("random_primary_best_7147e14", "macro_f1"),
        ("random_primary_best_7147e14", "f1_no"),
        ("random_primary_best_7147e14", "f1_yes"),
        ("random_primary_best_7147e14", "f1_maybe"),
        ("random_primary_best_7147e14", "accuracy"),
        ("random_primary_best_7147e14", "brier"),
        ("majority_val", "macro_f1"),
        ("majority_val", "f1_no"),
        ("majority_val", "accuracy"),
        ("majority_val", "brier"),
    ]
    rows = []
    for right, metric in order:
        row = keep[(keep["right"] == right) & (keep["metric"] == metric)].iloc[0].copy()
        rows.append(row)
    plot_df = pd.DataFrame(rows).reset_index(drop=True)
    y = np.arange(len(plot_df))[::-1]
    x = plot_df["diff_left_minus_right"].astype(float).to_numpy()
    xerr = np.vstack([
        x - plot_df["ci_low"].astype(float).to_numpy(),
        plot_df["ci_high"].astype(float).to_numpy() - x,
    ])
    colors = [MODEL_COLORS[row["right"]] for _, row in plot_df.iterrows()]

    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    for idx, row in plot_df.iterrows():
        ax.errorbar(
            x[idx],
            y[idx],
            xerr=xerr[:, idx:idx + 1],
            fmt="o",
            color=colors[idx],
            ecolor=colors[idx],
            elinewidth=1.5,
            capsize=3,
            markersize=5.5,
        )
    labels = [comparison_label(row["right"], row["metric"]) for _, row in plot_df.iterrows()]
    ax.axvline(0, color="#333333", linewidth=1.0, linestyle="--")
    ax.set_yticks(y, labels)
    ax.set_xlabel("Paired bootstrap difference (agent auxiliary minus comparator)")
    ax.set_title("Prediction-Level Differences With 95% Bootstrap CIs")
    ax.grid(axis="x", color="#DDDDDD", linewidth=0.7)
    ax.set_xlim(-0.18, 0.42)
    ax.text(
        0.01,
        -0.13,
        "For Brier, lower is better; positive Brier differences favor the comparator.",
        transform=ax.transAxes,
        fontsize=8,
        color="#444444",
    )
    save_all(fig, outdir, "paired_bootstrap_forest")
    return fig


def add_panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.12,
        1.06,
        label,
        transform=ax.transAxes,
        fontsize=13,
        fontweight="bold",
        va="top",
        ha="left",
    )


def plot_combined(audit_dir: Path, outdir: Path) -> plt.Figure:
    confusion = read_table(audit_dir, "confusion_mean.tsv")
    distribution = read_table(audit_dir, "prediction_distribution_summary.tsv")
    diffs = read_table(audit_dir, "paired_bootstrap_diffs.tsv")

    fig = plt.figure(figsize=(12.0, 10.3), constrained_layout=True)
    subfigs = fig.subfigures(3, 1, height_ratios=[1.12, 1.12, 1.55])

    axes = subfigs[0].subplots(1, 3)
    for ax, config in zip(axes, CONFIG_ORDER):
        rates, counts = confusion_arrays(confusion, config)
        im = ax.imshow(rates, vmin=0, vmax=1, cmap="cividis")
        ax.set_title(CONFIG_LABELS[config])
        ax.set_xticks(range(len(LABELS)), LABELS)
        ax.set_yticks(range(len(LABELS)), LABELS)
        ax.set_xlabel("Predicted")
        if ax is axes[0]:
            ax.set_ylabel("True")
        for i in range(len(LABELS)):
            for j in range(len(LABELS)):
                text_color = "white" if rates[i, j] > 0.55 else "black"
                ax.text(j, i, f"{counts[i, j]:.1f}\n{100 * rates[i, j]:.0f}%",
                        ha="center", va="center", color=text_color, fontsize=8)
        ax.tick_params(length=0)
    subfigs[0].colorbar(im, ax=axes, shrink=0.8, pad=0.01, label="Row-normalized rate")
    axes[0].text(-0.24, 1.15, "A", transform=axes[0].transAxes, fontsize=13, fontweight="bold")

    ax_dist = subfigs[1].subplots(1, 1)
    x_pos = np.arange(len(CONFIG_ORDER))
    width = 0.22
    for label, offset in {"yes": -width, "no": 0.0, "maybe": width}.items():
        rows = [distribution[(distribution["config_name"] == config) & (distribution["label"] == label)].iloc[0]
                for config in CONFIG_ORDER]
        ax_dist.bar(
            x_pos + offset,
            [100 * float(row["predicted_fraction_mean"]) for row in rows],
            width,
            yerr=[100 * float(row["predicted_fraction_sd"]) for row in rows],
            capsize=3,
            color=CLASS_COLORS[label],
            edgecolor="#333333",
            linewidth=0.5,
            label=label,
        )
    for label in LABELS:
        truth = 100 * float(distribution[(distribution["config_name"] == "agent_aux_a20f5b7") & (distribution["label"] == label)].iloc[0]["support_fraction_mean"])
        ax_dist.hlines(truth, x_pos[0] - 0.42, x_pos[-1] + 0.42,
                       colors=CLASS_COLORS[label], linestyles="dashed", linewidth=1.1, alpha=0.65)
    ax_dist.set_xticks(x_pos, [CONFIG_LABELS[c] for c in CONFIG_ORDER])
    ax_dist.set_ylabel("Predicted label share (%)")
    ax_dist.set_ylim(0, 105)
    ax_dist.set_title("Prediction Distribution", pad=8)
    ax_dist.grid(axis="y", color="#DDDDDD", linewidth=0.7)
    ax_dist.legend(
        title="Predicted label",
        loc="upper left",
        bbox_to_anchor=(1.005, 1.0),
        frameon=False,
        borderaxespad=0.0,
    )
    add_panel_label(ax_dist, "B")

    ax_forest = subfigs[2].subplots(1, 1)
    keep = diffs[
        (diffs["left"] == "agent_aux_a20f5b7")
        & (diffs["right"].isin(["random_primary_best_7147e14", "majority_val"]))
        & (diffs["metric"].isin(["macro_f1", "f1_no", "f1_yes", "accuracy", "brier"]))
    ].copy()
    order = [
        ("random_primary_best_7147e14", "macro_f1"),
        ("random_primary_best_7147e14", "f1_no"),
        ("random_primary_best_7147e14", "f1_yes"),
        ("random_primary_best_7147e14", "accuracy"),
        ("random_primary_best_7147e14", "brier"),
        ("majority_val", "macro_f1"),
        ("majority_val", "f1_no"),
        ("majority_val", "accuracy"),
        ("majority_val", "brier"),
    ]
    rows = [keep[(keep["right"] == right) & (keep["metric"] == metric)].iloc[0].copy()
            for right, metric in order]
    plot_df = pd.DataFrame(rows).reset_index(drop=True)
    y = np.arange(len(plot_df))[::-1]
    vals = plot_df["diff_left_minus_right"].astype(float).to_numpy()
    errs = np.vstack([
        vals - plot_df["ci_low"].astype(float).to_numpy(),
        plot_df["ci_high"].astype(float).to_numpy() - vals,
    ])
    for idx, row in plot_df.iterrows():
        color = MODEL_COLORS[row["right"]]
        ax_forest.errorbar(vals[idx], y[idx], xerr=errs[:, idx:idx + 1], fmt="o",
                           color=color, ecolor=color, elinewidth=1.5, capsize=3, markersize=5.5)
    ax_forest.axvline(0, color="#333333", linewidth=1.0, linestyle="--")
    ax_forest.set_yticks(y, [comparison_label(row["right"], row["metric"]) for _, row in plot_df.iterrows()])
    ax_forest.set_xlim(-0.18, 0.42)
    ax_forest.set_xlabel("Difference with 95% bootstrap CI")
    ax_forest.set_title("Paired Bootstrap Differences")
    ax_forest.grid(axis="x", color="#DDDDDD", linewidth=0.7)
    add_panel_label(ax_forest, "C")

    fig.suptitle("PubMedQA Prediction-Level Audit", fontsize=14, y=1.01)
    save_all(fig, outdir, "prediction_audit_figure_package")
    return fig


def write_manifest(outdir: Path) -> None:
    files = sorted(path.name for path in outdir.glob("*") if path.is_file())
    lines = [
        "# Prediction Audit Figure Package",
        "",
        "Generated by `analysis/plot_prediction_audit_figures.py`.",
        "",
        "## Files",
        "",
    ]
    lines.extend(f"- `{name}`" for name in files)
    lines.extend([
        "",
        "## Notes",
        "",
        "- Confusion heatmaps show mean counts and row-normalized percentages across five seeds.",
        "- Prediction distribution bars show mean predicted label share; error bars are seed SD.",
        "- Forest plots show paired example-level bootstrap differences with 95% intervals.",
        "- For Brier differences, lower is better, so positive agent-minus-comparator values favor the comparator.",
    ])
    (outdir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot prediction audit figures")
    parser.add_argument("--audit-dir", required=True)
    parser.add_argument("--outdir", required=True)
    args = parser.parse_args()

    set_style()
    audit_dir = Path(args.audit_dir)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    confusion = read_table(audit_dir, "confusion_mean.tsv")
    distribution = read_table(audit_dir, "prediction_distribution_summary.tsv")
    diffs = read_table(audit_dir, "paired_bootstrap_diffs.tsv")

    figs = [
        plot_confusion_heatmaps(confusion, outdir),
        plot_prediction_distribution(distribution, outdir),
        plot_forest(diffs, outdir),
        plot_combined(audit_dir, outdir),
    ]
    for fig in figs:
        plt.close(fig)
    write_manifest(outdir)
    print(f"wrote figures to {outdir}")


if __name__ == "__main__":
    main()
