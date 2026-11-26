# CoViNAR character TF–IDF baseline

- **Purpose:** reproducible research baseline for the supplied CoViNAR tweets.
- **Labels:** `NEED`, `Available`, `NR`, exactly as supplied in the XLSX. The [CoViNAR paper](https://doi.org/10.3389/frai.2025.1623090) identifies NR as Not Relevant.
- **Training:** deduplicated CoViNAR tweets; character 3–5 gram TF–IDF, class-balanced logistic regression, sigmoid calibration on validation data.
- **Tweet evaluation:** held-out macro F1 0.9573, 10-bin ECE 0.0122.
- **Community-style probe:** 24 hand-written synthetic Tunisian examples, macro F1 0.2222, NEED recall 0.0.
- **English community-style diagnostic:** 12 hand-written examples, macro F1 0.1667; all were predicted `NR`.
- **Deployment status:** unsuitable for automatic classification of live MediRadar posts or shortage alerts.
- **Known limitations:** severe domain shift; absent user/time metadata; possible residual near-duplicate leakage; unverified source label semantics; no real labeled target-domain evaluation.
- **Privacy:** raw tweets contain handles and phone numbers. Training outputs save aggregate metrics and split IDs, not raw text. Do not log inference text or export example tweets.
