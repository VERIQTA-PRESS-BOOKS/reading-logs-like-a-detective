# Chapter 10 — VERIQTA technical validation record

**Status:** Local execution-validated synthetic lab. No live NGINX or PostgreSQL capture.

- Python 3 compilation: `generate_evidence.py`, `follow_request.py`, and `validate_fixture.py` passed.
- Generator: six structured JSONL files, 17 JSON objects, one additional representative NGINX-style text line.
- Journey: seven direct `edge-1047` matches; one inventory operation key; one separate staging collision flagged; nine deduplicated production records.
- Out-of-scope worker and PostgreSQL records excluded; duplicate client-supplied ID does not merge HTTP requests.
- Negative tests: conflicting same-environment parent request rejected; malformed JSON rejected; disposable working copies only.
- Source checksums: all seven generated files passed `sha256sum -c`.
- NGINX-style error syntax is representative, not captured; normalized error's request ID is synthetic enrichment. Upstream status `502` does not independently prove application-generated HTTP 502.
- Chapter 4 code does not natively emit these synthetic trace/operation fields. Chapters 6–9 techniques are applied rather than re-taught.
- Final publication QA pending: independent cross-platform lab validation and final Word/Kindle/paperback review.
