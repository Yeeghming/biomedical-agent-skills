---
name: biomedical-literature-review
description: "Plan reproducible biomedical literature searches, verify citation identity and extract design-aware evidence from accessible sources."
---

# biomedical-literature-review

Define question, population, concepts, eligibility, source databases, date range and review scope. Record exact query, filters, run time, hits and export/screening decisions. If search cannot run, label the strategy proposed.
1. Verify title, authors, year, journal and DOI/PMID against inspected authoritative source records. Record correction/retraction checks and date separately. Distinguish verified metadata, inspected abstract, read full text and unverified candidates. Do not infer supplied citation authenticity from formatting.
2. Label evidence type (primary, review, guideline, preprint or other). Extract design, methods, population, effect metric, estimate/uncertainty, limitations and evidence location from the inspected level only. Record author conclusions separately from synthesis.
3. Build a question-to-evidence matrix. Compare divergent results in view of populations, design, outcome, methods, bias and precision. Do not invent citations or call an informal search a systematic review.
Normal: Supplied accessible record and full text support an extract with page and table.
Exception: Only an unverified citation is available; do not report a verified source or extracted result.
Do not trigger: Auditing a project CSV or picking an analysis model.

Record the result in [template.json](template.json).
