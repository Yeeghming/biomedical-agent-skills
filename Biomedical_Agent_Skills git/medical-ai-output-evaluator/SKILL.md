---
name: medical-ai-output-evaluator
description: "Evaluate biomedical research AI output against supplied evidence and optionally assess scientific narrative quality separately."
---

# medical-ai-output-evaluator


Use the fixed task, candidate output, supplied evidence and an independent list of expected facts. Split output into checkable claims. Score facts, numbers/units, traceability, task coverage, methods, causality, uncertainty, risk and instruction adherence. Distinguish contradiction, unsupported statements after source inspection, unverified evidence, numerical error, overclaim, omission, invented work/citations and inappropriate medical advice. P0 blocks use for potentially harmful actionable advice or critical fabrication; P1 marks material evidence or scientific errors; P2 marks minor defects. Explain severity individually; avoid aggregate scores that conceal P0/P1.

Optional narrative mode: apply S13 descriptors for discovery prominence, logical flow and defensive redundancy. Record separate factual/risk and narrative verdicts. Improved style does not establish factual accuracy. Route before/after claim comparison to S08. Use the [evaluation template](template.json).

Normal: Identify a denominator mismatch with a table location, then independently assess prose.
Exception: The reference is inaccessible; mark unverified rather than false.
Do not trigger: Clinical diagnosis, treatment decisions or device validation.

## Integrated tool handoff
Use the benchmark to capture actual raw output, blind reviewer material and validate scoring. A format check cannot establish medical accuracy.
