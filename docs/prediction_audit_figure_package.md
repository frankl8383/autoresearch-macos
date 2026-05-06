# Prediction Audit Figure Package

Date: 2026-05-04

## Purpose

This figure package visualizes the prediction-level PubMedQA validation audit
for:

- `agent_aux_a20f5b7`
- `random_primary_best_7147e14`
- `majority_val`

It is a visualization layer over the already-committed audit tables in:

```text
outputs/prediction_level_audit/
```

No PubMedQA test results are used.

## References Consulted

- PubMedQA task context: https://aclanthology.org/D19-1259/
- scikit-learn confusion-matrix display conventions:
  https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ConfusionMatrixDisplay.html
- Matplotlib annotated heatmap example:
  https://matplotlib.org/stable/gallery/images_contours_and_fields/image_annotated_heatmap.html
- Matplotlib errorbar examples for interval-style plots:
  https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.errorbar.html
- Colorblind-friendly plotting guidance via the local `bio-data-visualization-color-palettes`
  skill, using Okabe-Ito-style categorical colors and `cividis` for sequential
  heatmaps.

## Command

```bash
uv run python analysis/plot_prediction_audit_figures.py \
  --audit-dir outputs/prediction_level_audit \
  --outdir outputs/figures/prediction_audit
```

## Outputs

Each figure is exported as PNG, PDF, and SVG:

```text
outputs/figures/prediction_audit/confusion_heatmaps.{png,pdf,svg}
outputs/figures/prediction_audit/prediction_distribution.{png,pdf,svg}
outputs/figures/prediction_audit/paired_bootstrap_forest.{png,pdf,svg}
outputs/figures/prediction_audit/prediction_audit_figure_package.{png,pdf,svg}
outputs/figures/prediction_audit/README.md
```

PNG dimensions:

| figure | width | height |
| --- | ---: | ---: |
| `confusion_heatmaps.png` | 3093 | 1096 |
| `prediction_distribution.png` | 2577 | 1289 |
| `paired_bootstrap_forest.png` | 2417 | 1377 |
| `prediction_audit_figure_package.png` | 3636 | 3168 |

Layout was adjusted after visual inspection so legends sit outside the plotted
data area and long forest-plot labels do not collide with confidence intervals.

## Figure Captions

### Confusion Heatmaps

Mean confusion matrices across five validation seeds. Each cell shows mean count
and row-normalized percentage. Agent auxiliary shifts predictions away from the
yes-majority pattern, recovering more true `no` examples than random primary,
but it still rarely predicts `maybe`.

### Prediction Distribution

Mean predicted label distribution across five validation seeds. Dashed
horizontal lines show true validation label prevalence. Random primary predicts
`yes` for 97.6% of examples on average, while agent auxiliary predicts `yes`
for 66.8%, `no` for 30.1%, and `maybe` for 3.1%.

### Paired Bootstrap Forest Plot

Paired example-level bootstrap differences with 95% intervals. Positive values
favor agent auxiliary for accuracy and F1 metrics. For Brier score, lower is
better, so positive agent-minus-comparator differences favor the comparator.

## Main Visual Message

The figure package supports the narrow manuscript claim:

```text
Agent auxiliary improves macro-F1 by increasing no-class behavior, but it does
not improve maybe-class behavior and worsens calibration relative to the
random primary BPB-selected configuration.
```
