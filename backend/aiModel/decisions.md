# CoViNAR training decisions

| Date | Decision | Evidence | Status |
|---|---|---|---|
| 2026-11-25 | Treat the XLSX in `data/` as the source dataset; begin with read-only structural inspection. | Workbook has `Text`/`NAR` columns and 14,000 rows. | Active |
| 2026-11-25 | Do not assume `NAR` means “not relevant” or that the labels are limited to medicine availability. | Sampled `NEED` rows include beds/plasma/blood; `Available` includes vaccine/testing content; no dataset documentation has yet been located. | Active |
| 2026-11-25 | Do not claim community-post performance from tweet results. | Dataset examples concern India's COVID response and the production target is Tunisian medicine-availability reports. | Active |
| 2026-11-25 | Delay training until dependencies and a first-pass audit are available. | The original virtual environment points to an unavailable Python 3.12 installation. | Reversed: Python 3.14 packages were installed locally and a research baseline was trained. |
| 2026-11-25 | Select character TF–IDF logistic regression by validation macro F1; calibrate on the validation split. | It beat the word baseline in the saved validation results. | Research baseline only. |
| 2026-11-25 | Scope v2 to English; add a template-generated English medicine corpus; split by template and hold out entities. | v1 handwritten English accuracy 0.558, NEED recall 0.175. The "English diagnostic" was found to contain French sentences only. | Active: v2 handwritten accuracy 0.883. |
| 2026-11-25 | Keep v2 in shadow mode (predict and store, no alerts). | Evaluation sets are author-written, not real posts. | Active until real labeled posts exist. |
| 2026-11-25 | Do not connect the baseline to live community reports or the risk engine. | Held-out tweets score 0.957 macro F1, while the separate synthetic Tunisian probe scores 0.222 macro F1 and zero NEED recall. | Active; needs real target-domain labeled data and adaptation. |
