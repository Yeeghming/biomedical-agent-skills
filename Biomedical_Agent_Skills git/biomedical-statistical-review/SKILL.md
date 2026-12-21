---
name: biomedical-statistical-review
description: "Review whether biomedical statistical methods, diagnostics and interpretation support the stated estimand and conclusions."
---

# biomedical-statistical-review

Require design, population, unit, exposure/intervention, comparator, outcome, time horizon, target estimand and analysis/diagnostic sources. State missing data, assumptions and authorization before reviewing. S07 owns data integrity, S08 claim provenance and S13 narrative.
1. Map method and identifying assumptions to the actual design and data structure. Check repeats/clusters, confounding, selection, missingness and multiplicity. Mark diagnostics as supported, needs materials, or unverified. Do not infer that assumptions hold from a model name or a nonsignificant diagnostic.
2. Use the relevant frame: observational studies need confounder rationale and selection assessment; experiments need independent biological replicates, randomization and batch handling; environmental time series need seasonality, lag, autocorrelation and exposure specification; MR needs instrument strength, relevance, independence, exclusion restriction, harmonization and pleiotropy review; survival needs time zero, censoring, competing risks and proportionality where relevant; prediction needs split integrity, calibration/discrimination, external population and uncertainty.
3. Compare effect metric, units, interval, denominator, direction and P value to primary output. Separate associational, causal, predictive and mechanistic claims. Ask which threat each sensitivity analysis addresses and examine material divergence.
4. Prioritize scientific defects, give source locations and propose review or analysis only within authorized scope. Never pick a model for stronger significance or edit frozen values.
Normal: Cluster-aware analysis accounts for repeated visits with inspected diagnostics.
Exception: Missing proportional hazards diagnostics leaves proportionality unverified.
Do not trigger: Editing the narrative or deduplicating source files.

Record the result in [template.json](template.json).
