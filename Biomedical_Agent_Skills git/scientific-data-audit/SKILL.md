---
name: scientific-data-audit
description: "Audit biomedical tabular data for missingness, duplicate identifiers and sample accounting."
---

# scientific-data-audit

## Scope
Use when checking the integrity of a specified dataset before analysis. Do not use to choose a statistical model or claim clinical findings.

## Inputs
Authorized dataset or aggregate audit, data dictionary, row unit, identifier columns, missing-value conventions, inclusion/exclusion steps and expected counts. Do not request patient identifiers when aggregates suffice.

## Procedure and decisions
1. Record source, extraction date, version, unit of analysis and authorized scope. State whether identifiers should be unique per person, visit or composite key.
2. Count rows and distinct keys; separate missing keys from duplicate nonempty keys. A repeated person ID is not automatically an error in longitudinal data. List duplicate groups for review without deleting rows.
3. For each field count missing values and denominator; distinguish blank, explicit missing codes and genuine zero using the dictionary. Report unmapped codes as unresolved.
4. Compare values with supplied permissible ranges and types. Flag violations, not automatic exclusions.
5. Construct sample accounting: starting rows minus each mutually exclusive exclusion equals final rows; separately report persons and rows when units differ. If reasons overlap, reconcile before subtraction.
6. Return counts, denominators, examples only where authorized, provenance, unresolved items and recommended verification. Do not alter source data.

## Exceptions and tests
- Synthetic normal: three unique visits, one blank age; expect three rows, one missing age and no duplicate visit key.
- Synthetic exception: two visits share a person ID but have distinct visit IDs; do not label them duplicate visits. Missing dictionary or inconsistent counts: flag blocked decisions and do not invent explanations.

## Output
Complete template.json and include limitations and unresolved questions. Do not fabricate data, references, or execution results.

C06 `data-audit` counts blank cells and duplicate nonempty single keys; it does not calculate ranges, composite keys or sample conservation. Use other validated computation or human review for unsupported checks.
Do not trigger: Choosing a statistical model.

## Integrated tool handoff
C06 data-audit accepts repeated --key flags and optional --rules for explicit markers, field rules and comparisons. Rule record numbers are logical CSV records including the header. Review analysis-unit assumptions with S12.
