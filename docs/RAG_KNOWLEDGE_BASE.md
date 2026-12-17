# Knowledge base operations

Only material with a traceable issuer, source URL or controlled original, publication/version metadata, and suitable redistribution/use rights should be considered. Prefer current official Tunisia health/medicine authority publications, WHO shortage guidance and official product information. Do not ingest community posts as medical authority. RxNorm is terminology, not local stock evidence or a clinical interchangeability guide.

Document lifecycle is `pending` → `approved`, `rejected`, or `archived`. Only approved documents with `doctor` or `public` visibility are searchable. New documents remain pending unless an operator explicitly uses `--approve`; updates reset review metadata only when approval is not re-attested. The current script treats `--approve` as an operator attestation and records `operator-cli`; restrict shell/database access accordingly. No admin web workflow exists because the application has no admin role.

Supported inputs are PDF, Markdown and UTF-8 plain text, up to 10 MiB. PDF pages are preserved; paragraphs are grouped into bounded passages and long paragraphs are split. Scanned-only PDF files have no extractable text and are rejected. Current chunk references preserve page number where available; headings are not yet parsed as structured section metadata.

Embedding model/version/dimension must remain consistent. Before changing model, version the configuration, re-embed all approved documents, and do not mix vectors in the same search. For a model/dimension change, add a separately versioned vector column/table and migration rather than altering existing vectors in place. Exact search is used for the current small base; no ANN index is created.

Review and record title, organization, source URL, publication date, version, language, checksum, review status, reviewer and rights before exposing a source. Recheck stale or superseded documents and archive them. Search results show source title, organization/date where provided, excerpts and URL. A missing/failed source does not imply clinical absence of evidence.
