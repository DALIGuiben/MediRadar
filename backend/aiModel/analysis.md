# Baseline results and deployment decision

## Method

`train.py` loaded the original XLSX with explicit columns, excluded empty and conflicting normalized texts, collapsed normalized duplicates, and saved deterministic row-index splits. It compared word and character TF–IDF with class-balanced logistic regression on validation macro F1. The selected character model was sigmoid calibrated on the validation split. The held-out tweet split was evaluated once after selection.

| Set | Size | Macro F1 | NEED F1 | Available F1 | NR F1 | ECE (10 bins) |
|---|---:|---:|---:|---:|---:|---:|
| Held-out CoViNAR tweets | 1,907 | 0.9573 | 0.9649 | 0.9317 | 0.9751 | 0.0122 |
| Synthetic Tunisian community probe | 24 | 0.2222 | 0.0000 | 0.2000 | 0.4667 | Not measured |
| Synthetic English community-style diagnostic | 12 | 0.1667 | 0.0000 | 0.0000 | 0.5000 | Not measured |

The synthetic probe has eight hand-written examples per label across French, Arabic script, and Arabizi. It is a small diagnostic set, not a reliable performance estimate for real users. The model classified all eight synthetic NEED reports as NR. This is strong evidence against deployment to MediRadar's community pipeline, despite the high tweet score.

The later "English-only diagnostic" uses four hand-written examples per label. The classifier labeled all 12 as NR. **Correction (v2 work):** the indices that `evaluate_english.py` selects are all French sentences, so this probe never tested English. The English mismatch was measured properly in v2: v1 scores 55.8% accuracy and 0.175 NEED recall on 120 handwritten English posts.

## v2: English domain adaptation

`train_v2.py` adds 3,585 generated English medicine-availability posts (`generate_community_data.py`, template-level split, unseen medicines/cities in test) to the CoViNAR training split. Word+char TF-IDF with a linear SVM was selected on validation and sigmoid-calibrated.

| Set | n | v1 acc | v2 acc | v2 macro F1 |
|---|---:|---:|---:|---:|
| Handwritten English posts | 120 | 0.558 | 0.883 | 0.883 |
| Community, unseen templates | 371 | 0.544 | 0.892 | 0.901 |
| CoViNAR tweets | 1,907 | 0.961 | 0.966 | 0.963 |

Remaining errors are implicit shortage phrasing and negation. The handwritten set was not used for any change after its errors were inspected.

## Data limits

The workbook contains only text and labels. User, thread, time, and source identifiers are unavailable, so leakage beyond normalized duplicates cannot be excluded. The source covers COVID resources in India, including beds, oxygen, blood, vaccines, and testing. The target covers medicine availability in Tunisia. Language, geography, resource type, and posting style all change together.

## Next evidence needed

For the current English-only scope, collect and label English MediRadar community posts with the exact production label policy, including negation and medicine price/dosage questions. Hold out a target-domain test set before adaptation. Train and select on separate target-domain training/validation data, then reassess calibration, class recall, and false negatives before connecting predictions to risk scoring. The synthetic probes must not be used as final target tests after model changes inspired by their failures.

Full machine-readable audit and metrics are in `experiments/baseline/`. The model artifact is a research checkpoint only.
