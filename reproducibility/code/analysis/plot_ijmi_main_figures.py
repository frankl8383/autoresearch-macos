"""
Create IJMI-facing combined main figures.

Figure 4 combines prediction-label distribution and confusion heatmaps.
Figure 5 combines context-use and calibration sanity diagnostics.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "figures" / "ijmi_main"

LABELS = ["yes", "no", "maybe"]
LABEL_COLORS = {
    "yes": "#7895B2",
    "no": "#82A284",
    "maybe": "#D6A76C",
}
MODEL_COLORS = {
    "Random primary": "#7E8DA6",
    "Agent auxiliary": "#C98686",
    "TF-IDF LR": "#93A889",
    "Frozen BiomedBERT": "#B79B73",
}


def setup_rc() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "svg.fonttype": "none",
        "font.size": 9,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.linewidth": 1.0,
        "legend.frameon": False,
        "figure.dpi": 160,
        "savefig.dpi": 300,
    })


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.08,
        1.06,
        label,
        transform=ax.transAxes,
        fontsize=12,
        fontweight="bold",
        va="bottom",
        ha="right",
    )


def save(fig: plt.Figure, stem: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ["png", "pdf", "svg"]:
        fig.savefig(OUT / f"{stem}.{ext}", bbox_inches="tight")
    print(f"wrote {OUT / (stem + '.png')}")


def plot_stacked_prediction_distribution(ax: plt.Axes) -> None:
    pred = pd.read_csv(ROOT / "outputs/reference_baseline_audit/prediction_distribution.tsv", sep="\t")
    pred = pred[(pred["task"].eq("pubmedqa")) & (pred["split"].eq("val"))]
    rows = []
    support = pred[pred["model"].eq("agent_aux_a20f5b7")]
    rows.append({
        "display_name": "Gold labels",
        **{label: float(support[support["label"].eq(label)]["support_fraction_mean"].iloc[0]) for label in LABELS},
    })
    for model in ["random_primary_best_7147e14", "agent_aux_a20f5b7"]:
        sub = pred[pred["model"].eq(model)]
        rows.append({
            "display_name": sub["display_name"].iloc[0],
            **{label: float(sub[sub["label"].eq(label)]["predicted_fraction_mean"].iloc[0]) for label in LABELS},
        })
    df = pd.DataFrame(rows)
    y = np.arange(len(df))
    left = np.zeros(len(df))
    for label in LABELS:
        vals = df[label].to_numpy()
        ax.barh(y, vals, left=left, color=LABEL_COLORS[label], edgecolor="white", height=0.56, label=label)
        for i, v in enumerate(vals):
            if v >= 0.08:
                ax.text(left[i] + v / 2, i, f"{v:.2f}", ha="center", va="center", fontsize=8, color="white")
        left += vals
    ax.set_yticks(y)
    ax.set_yticklabels(df["display_name"])
    ax.set_xlim(0, 1)
    ax.set_xlabel("Fraction of validation examples")
    ax.set_title("Prediction distribution")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.36), handlelength=1.1)
    ax.invert_yaxis()
    panel_label(ax, "A")


def confusion_matrix(model: str) -> pd.DataFrame:
    conf = pd.read_csv(ROOT / "outputs/reference_baseline_audit/confusion_summary.tsv", sep="\t")
    sub = conf[(conf["task"].eq("pubmedqa")) & (conf["split"].eq("val")) & (conf["model"].eq(model))]
    mat = pd.DataFrame(index=LABELS, columns=LABELS, dtype=float)
    for truth in LABELS:
        for pred in LABELS:
            row = sub[(sub["truth"].eq(truth)) & (sub["prediction"].eq(pred))]
            mat.loc[truth, pred] = float(row["row_rate_mean"].iloc[0]) if not row.empty else 0.0
    return mat


def plot_confusion(ax: plt.Axes, model: str, title: str, label: str) -> None:
    mat = confusion_matrix(model)
    im = ax.imshow(mat.values, vmin=0, vmax=1, cmap="Blues")
    ax.set_xticks(np.arange(len(LABELS)))
    ax.set_yticks(np.arange(len(LABELS)))
    ax.set_xticklabels(LABELS)
    ax.set_yticklabels(LABELS)
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("Gold label")
    ax.set_title(title)
    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            val = mat.values[i, j]
            color = "white" if val > 0.55 else "#1F2933"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", fontsize=8, color=color)
    panel_label(ax, label)
    return im


def figure4() -> None:
    setup_rc()
    fig = plt.figure(figsize=(9.0, 3.35))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 1, 1], wspace=0.52)
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[0, 2])
    plot_stacked_prediction_distribution(ax0)
    im = plot_confusion(ax1, "random_primary_best_7147e14", "Random primary", "B")
    plot_confusion(ax2, "agent_aux_a20f5b7", "Agent auxiliary", "C")
    cbar = fig.colorbar(im, ax=[ax1, ax2], fraction=0.035, pad=0.03)
    cbar.set_label("Row-normalized rate")
    fig.suptitle("Class-behavior audit: agent auxiliary shifts predictions away from yes-collapse", y=1.03, fontsize=11)
    save(fig, "figure4_prediction_distribution_confusion")
    plt.close(fig)


def context_rows() -> pd.DataFrame:
    src = pd.read_csv(ROOT / "outputs/context_use_sanity/pubmedqa_context_use_summary.tsv", sep="\t")
    rows = []
    for model, display in [("tfidf_lr", "TF-IDF LR"), ("frozen_biomedbert", "Frozen BiomedBERT")]:
        sub = src[src["model"].eq(model)]
        qc = sub.iloc[0]["question_context_macro_f1"]
        rows.append({"Model": display, "Input": "Q+C", "Macro-F1": float(qc)})
        mapping = {
            "question_only": "Q only",
            "context_only": "C only",
            "question_shuffled_context_eval": "Q+shuffled C",
        }
        for key, label in mapping.items():
            row = sub[sub["comparison"].str.startswith(key)].iloc[0]
            rows.append({"Model": display, "Input": label, "Macro-F1": float(row["comparison_macro_f1"])})
    return pd.DataFrame(rows)


def plot_context(ax: plt.Axes) -> None:
    df = context_rows()
    inputs = ["Q+C", "Q only", "C only", "Q+shuffled C"]
    x = np.arange(len(inputs))
    width = 0.35
    for offset, model in [(-width / 2, "TF-IDF LR"), (width / 2, "Frozen BiomedBERT")]:
        vals = [df[(df["Model"].eq(model)) & (df["Input"].eq(inp))]["Macro-F1"].iloc[0] for inp in inputs]
        ax.bar(x + offset, vals, width=width, color=MODEL_COLORS[model], label=model)
        for xi, v in zip(x + offset, vals):
            ax.text(xi, v + 0.012, f"{v:.2f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x)
    ax.set_xticklabels(inputs)
    ax.set_ylim(0, 0.56)
    ax.set_ylabel("Macro-F1")
    ax.set_title("Context-use sanity check")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.02), ncol=2, fontsize=8, handlelength=1.2)
    panel_label(ax, "A")


def plot_calibration(ax: plt.Axes, metric: str, title: str, label: str) -> None:
    cal = pd.read_csv(ROOT / "outputs/calibration_sanity/pubmedqa_calibration_metrics.tsv", sep="\t")
    models = ["random_primary_best_7147e14", "agent_aux_a20f5b7", "tfidf_lr_selected", "frozen_biomedbert"]
    sub = cal.set_index("model").loc[models].reset_index()
    x = np.arange(len(sub))
    colors = [MODEL_COLORS.get(name, "#9AA0A6") for name in sub["display_name"]]
    vals = sub[metric].astype(float).to_numpy()
    ax.bar(x, vals, color=colors, edgecolor="white", width=0.68)
    for xi, v in zip(x, vals):
        ax.text(xi, v + max(vals) * 0.035, f"{v:.2f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(["RP", "Aux", "TF-IDF", "BERT"])
    ax.tick_params(axis="x", labelrotation=0, labelsize=8)
    ax.set_title(title)
    ax.set_ylabel(metric.upper() if metric == "ece" else "Brier score")
    ax.set_ylim(0, max(vals) * 1.22)
    panel_label(ax, label)


def figure5() -> None:
    setup_rc()
    fig = plt.figure(figsize=(10.4, 4.25))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.55, 1.08, 1.08], wspace=0.42)
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax2 = fig.add_subplot(gs[0, 2])
    plot_context(ax0)
    plot_calibration(ax1, "brier", "Brier score", "B")
    plot_calibration(ax2, "ece", "Expected calibration error", "C")
    fig.suptitle("Sanity diagnostics limit abstract-grounding and calibration claims", y=0.97, fontsize=11)
    fig.text(
        0.64,
        0.035,
        "Calibration panels: RP = BPB-selected random primary; Aux = agent auxiliary; "
        "BERT = frozen BiomedBERT. Lower is better for Brier and ECE; validation sanity diagnostics only.",
        ha="center",
        fontsize=8,
    )
    fig.subplots_adjust(bottom=0.24, top=0.84)
    save(fig, "figure5_context_calibration_sanity")
    plt.close(fig)


def main() -> None:
    figure4()
    figure5()


if __name__ == "__main__":
    main()
