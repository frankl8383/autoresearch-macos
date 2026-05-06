| Configuration | Group | Seeds | lm_val_bpb | Accuracy | Macro-F1 | Brier | Interpretation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Manual baseline | manual | 42,43,44,45,46 | 2.382 +/- 0.041 | 0.505 +/- 0.029 | 0.310 +/- 0.028 | 0.636 +/- 0.022 | Manual reference |
| Random primary (BPB-selected) | random | 42,43,44,45,46 | 2.140 +/- 0.224 | 0.555 +/- 0.012 | 0.257 +/- 0.022 | 0.565 +/- 0.006 | Lowest BPB among search controls |
| Random macro-F1 best | random | 42,43,44,45,46 | 2.532 +/- 0.096 | 0.525 +/- 0.038 | 0.311 +/- 0.030 | 0.623 +/- 0.029 | Strongest random macro-F1 control |
| Random Brier best | random | 42,43,44,45,46 | 2.319 +/- 0.100 | 0.555 +/- 0.012 | 0.285 +/- 0.020 | 0.568 +/- 0.004 | Calibration-oriented random control |
| Random accuracy best | random | 42,43,44,45,46 | 2.281 +/- 0.088 | 0.547 +/- 0.007 | 0.248 +/- 0.016 | 0.572 +/- 0.008 | Accuracy-oriented random control |
| Agent auxiliary | agent | 42,43,44,45,46 | 2.377 +/- 0.232 | 0.496 +/- 0.051 | 0.329 +/- 0.042 | 0.653 +/- 0.034 | Class-balanced auxiliary objective |
