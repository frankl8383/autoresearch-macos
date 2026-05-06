| Model | Family | Input | Accuracy | Macro-F1 | Brier | ECE | Note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Majority | baseline | question + context | 0.553 [0.473, 0.633] | 0.237 [0.214, 0.259] | 0.893 | 0.447 | Accuracy reference; no minority-class behavior. |
| Random primary | random | question + context | 0.555 [0.477, 0.632] | 0.257 [0.230, 0.284] | 0.565 | 0.032 | BPB-selected autoresearch control. |
| Agent auxiliary | agent | question + context | 0.496 [0.443, 0.551] | 0.329 [0.295, 0.362] | 0.653 | 0.161 | No-class recovery with worse calibration diagnostics. |
| TF-IDF LR | traditional_baseline | question + context | 0.507 [0.427, 0.587] | 0.377 [0.298, 0.467] | 0.665 | 0.172 | Cheap traditional reference baseline. |
| Frozen BiomedBERT | biomedical_encoder | question + context | 0.527 [0.447, 0.607] | 0.437 [0.356, 0.520] | 0.810 | 0.356 | Domain encoder reference; not compute-matched. |
| TF-IDF LR | context-use check | question only | 0.560 | 0.393 | 0.637 |  | Question-only performance limits abstract-grounding claims. |
| TF-IDF LR | context-use check | question + shuffled context | 0.447 | 0.300 | 0.665 |  | Shuffled context stress test. |
| Frozen BiomedBERT | context-use check | question only | 0.533 | 0.444 | 0.749 |  | Question-only performance limits abstract-grounding claims. |
| Frozen BiomedBERT | context-use check | question + shuffled context | 0.400 | 0.290 | 1.035 |  | Shuffled context stress test. |
