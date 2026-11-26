# MediRadar English community-post classifier (v2)

- **Task:** classify one English community post as `NEED` (shortage / cannot obtain a medicine), `Available` (medicine obtainable, including low stock and restocks) or `NR` (no availability information). See `../LABEL_POLICY.md`.
- **Model:** word 1–2 gram + character (word-bounded) 2–5 gram TF-IDF, class-balanced linear SVM, sigmoid calibration on the validation split. File: `mediradar_english_v2.joblib`, metadata `metadata_v2.json`.
- **Training data:** CoViNAR tweets (8,898 train rows, real) + 3,585 English community posts generated from MediRadar templates (`../generate_community_data.py`).
- **Selection:** mean of tweet and community validation macro F1, compared against character-LR and word+char-LR candidates. No test data was used for selection.

## Results (each test set evaluated once)

| Test set | n | Accuracy | Macro F1 | v1 accuracy |
|---|---:|---:|---:|---:|
| Handwritten English posts (independent) | 120 | **0.883** (95% CI 0.817–0.933) | 0.883 | 0.558 |
| Community posts, unseen templates + unseen medicines/cities | 371 | 0.892 (95% CI 0.860–0.925) | 0.901 | 0.544 |
| CoViNAR tweets (real, held out) | 1,907 | 0.966 | 0.963 | 0.961 |

Handwritten per class: NEED P 0.892 / R 0.825; Available P 0.921 / R 0.875; NR P 0.844 / R 0.950. ECE 0.032 (tweets 0.008). Majority-class baseline: 0.333.

## Limitations

- English only. The 12-sentence French probe scores 0.50.
- The community and handwritten sets are author-written, not real user posts. Real-world accuracy must be re-measured on labeled MediRadar posts.
- NEED recall on unseen community templates is 0.698. Implicit phrasing and negation ("no shortage anymore") are the main error modes.
- Intended for **shadow mode**: store predictions; never trigger an alert from the community signal alone (`risk_signals/aggregation.py::confirmed_critical`).
