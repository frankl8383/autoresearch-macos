| Comparison | Delta macro-F1 | Delta F1-no | Delta accuracy | Delta Brier | Safe interpretation |
| --- | --- | --- | --- | --- | --- |
| Agent auxiliary vs Random primary | 0.072 [0.032, 0.109] | 0.293 [0.203, 0.372] | -0.059 [-0.119, 0.001] | 0.088 [0.049, 0.129] | Agent improves macro-F1/F1-no but worsens Brier. |
| Agent auxiliary vs Random macro-F1 best | 0.018 [-0.021, 0.055] | 0.090 [0.008, 0.169] | -0.029 [-0.079, 0.019] | 0.030 [-0.013, 0.075] | Macro-F1 advantage is small and uncertain. |
| Agent auxiliary vs Manual baseline | 0.019 [-0.019, 0.056] | 0.088 [0.011, 0.162] | -0.009 [-0.055, 0.036] | 0.018 [-0.027, 0.062] | Macro-F1 advantage is small and uncertain. |
| Agent auxiliary vs TF-IDF LR | -0.048 [-0.140, 0.030] | -0.060 [-0.171, 0.052] | -0.011 [-0.087, 0.064] | -0.012 [-0.073, 0.049] | Reference baseline is not exceeded in macro-F1. |
| Agent auxiliary vs Frozen BiomedBERT | -0.107 [-0.194, -0.023] | -0.181 [-0.288, -0.076] | -0.031 [-0.111, 0.051] | -0.157 [-0.283, -0.032] | Biomedical encoder remains stronger in macro-F1/F1-no. |
