---
name: scientific-evidence-tracker
description: "Map scientific claims to traceable evidence and identify unsupported conclusions."
---

# scientific-evidence-tracker

## Scope
Use when building or reviewing a claim-to-evidence register. Do not independently validate statistical methods or perform a literature review.

## Inputs
Claim list, supplied data and analysis outputs, figure/table references, code versions, and source locations. Ask for missing provenance; never invent citations or results.

## Procedure and decisions
1. Give each atomic claim a stable ID and specify population, comparison, outcome and direction where applicable. Split compound claims.
2. Map each claim to exact source file and location, analysis/version, relevant output and figure panel. Record whether source was actually inspected.
3. Classify support: supported only when inspected evidence directly matches claim scope; partial when only part matches; contradicted when reliable supplied evidence conflicts; unverified when source is unavailable or uninspected. Record rationale and uncertainty.
4. Check numerical consistency, units, denominators, direction and population between claim and source. An association alone does not support a causal claim.
5. List missing or conflicting evidence and the responsible next verification action; preserve the original result rather than editing it silently.

## Exceptions and tests
- Synthetic normal: claim says 20/100; inspected table says 20/100 in the same population. Mark supported with file and row.
- Synthetic exception: claim says treatment caused improvement, source is observational association. Mark partial or unsupported and request a justified causal analysis; absent source is unverified.

## Output
Complete template.json and include limitations and unresolved questions. Do not fabricate data, references, or execution results.

Revision mapping: reviewer comment ID → response location → manuscript change location → supporting evidence → verification status. Supported, partial, contradicted, unsupported and unverified are distinct; absence of inspected source is unverified. Never generate an unverified reply.
Do not trigger: Comprehensive statistical model validation.

## S13 rewrite verification
Use stable IDs to map before/after claims, including additions and deletions. Record source inspection, design, numbers, units, denominators, direction, uncertainty, inference strength and material nulls/limitations at their point of interpretation. Classify unchanged, justified narrower wording, authorized evidence-backed expansion, or material drift. Drift yields REVISE_REQUIRED and unresolved material sources yield UNVERIFIED. PASS requires inspected evidence and agreement with applicable freeze boundaries.
