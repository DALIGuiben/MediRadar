# CoViNAR dataset: initial forensic report

## Inventory

- Source: `data/CoViNAR_Dataset (1).xlsx` (1,249,928 bytes).
- Workbook: one worksheet, `Sheet1`, with 14,000 data rows plus a header (`A1:B14001`).
- Columns: `Text` and `NAR`.
- The workbook stores its cells as Excel shared strings. The row count and values below were read directly from the XLSX XML; no preprocessing or training has been performed.

## Label counts

| Label as stored | Rows | Share |
|---|---:|---:|
| NEED | 5,396 | 38.54% |
| NR | 4,833 | 34.52% |
| Available | 3,771 | 26.94% |
| **Total** | **14,000** | **100%** |

These are the exact three label spellings observed in a first pass. Full whitespace/blank checks and cross-tabulations remain to be run.

## What the sampled examples show

Eight reproducibly sampled rows per class were inspected. `NEED` includes urgent requests for beds, oxygen, plasma, blood, and contacts. `Available` includes vaccine/testing notices and posts about medicine or resource availability. `NR` includes general COVID case/death news and unrelated pandemic commentary. This establishes that the label task is broader than medicine availability alone: the examples cover many COVID resources. It does not establish that all rows follow these patterns; a stratified review of at least 30 rows per label is still required.

At least one `Available` sample is a directory/advertisement for a service that includes medicine and beds, rather than a direct report of medicine stock. Some `NEED` examples contain personal phone numbers. Raw tweet text should therefore not be copied into committed reports, experiment logs, or service logs.

## Encoding and language observations

The inspected tweets are written in English. A full-workbook script scan found Latin letters in all 14,000 rows and Arabic-script characters in zero rows. This does not prove that every row is English: a Latin-script language detector or manual review would be needed for that claim. Several decoded cells visibly contain mojibake in emoji and punctuation (for example repeated `Ã`/`Â` sequences), and HTML entities such as `&amp;`. This is an observed data-quality issue, not a cleaning rule: transformations must be measured and preserve original source data.

## Target-domain assessment

The workbook is a collection of tweets about India's COVID-19 emergency, including non-medicine resources. MediRadar's target is structured community reports about medicine availability in Tunisia. This is a substantial, directly evidenced domain/task mismatch. Tweet evaluation cannot establish performance on Tunisian community posts. No real target-domain labeled sample has been identified in the inspected repository. Any future synthetic target set must be labeled synthetic and reported separately; it cannot replace a real held-out community set.

## Limits and next audit steps

- A research baseline has since been trained. See `analysis.md` for measured results and the target-domain failure.
- No null text or label cells were found. There are 880 exact duplicate text rows, 1,288 duplicates under URL/mention/whitespace normalization, and zero conflicting labels under that normalization. Median length is 235 characters; the 99th percentile is 493 characters and the maximum is 2,758.
- This first pass did not inspect 30 examples per class, audit near-duplicates or user/time leakage, quantify language mix, or establish the dataset's written definition of `NAR`.
- The [CoViNAR paper](https://doi.org/10.3389/frai.2025.1623090) expands NAR as “Need and Available Resources” and describes the three classes as Need, Available, and Not Relevant.
- Before modeling: finish row-level data audit and provenance/label semantics review; then use user/thread/time grouping if those metadata can be obtained. The current two-column sheet exposes no IDs, user, timestamp, or source metadata.
- A target-domain data collection and evaluation plan is required before making deployment claims.
