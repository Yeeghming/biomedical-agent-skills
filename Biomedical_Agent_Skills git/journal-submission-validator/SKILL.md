---
name: journal-submission-validator
description: "Check an actual editorial submission inventory against supplied, dated requirements for a specified journal and article type."
---

# journal-submission-validator

Require target journal, article type, submission stage, actual files and dated official instructions. Record rule source, version, retrieval date and specific requirement text or locator. If current requirements are unavailable, distinguish internal checks from journal compliance and mark the latter unverified.
1. Inventory manuscript, title page, required statements, word counts and formats. Map main and supplemental figures/tables and legends, citations/references, Clean/Marked documents and point-by-point responses.
2. Check anonymization against the applicable stage and review model, author consistency across authorized sources, ethics/data availability/COI and other applicable declarations. Do not invent approvals or author decisions.
3. Record one status per requirement (PASS, FAIL, UNVERIFIED, N/A), file and location, corrective action and author decision needs. Never change authorship, scientific content or submit files.
Normal: Supplied rule requires separate title page and manifest contains it.
Exception: Policy currency unknown, so journal-specific compliance remains unverified.
Do not trigger: Scientific rewriting, interpretation or actual submission.

Record the result in [template.json](template.json).
