---
name: scientific-freeze-manager
description: "Manage scientific version freezes and review authorized and unexpected file changes."
---

# scientific-freeze-manager

## Scope and workflow
Use for scientific freezes, revision comparisons and authorized change review; not for asserting scientific correctness or restoring files.
1. Identify frozen scope and exclusions, including which text or formatting may change.
2. Use C01 inventory and C02 hash-create; save manifest outside the frozen directory. Record version, time and authorization.
3. Compare using hash-check and classify additions, missing and modifications against an explicit authorized-change list.
4. Pause dependent work for unexplained changes and ask an authorized person to decide whether to restore or re-freeze. Never automatically modify source files.
5. A matching SHA-256 establishes matching bytes, not statistical validity.
Normal: A listed authorized change is reported as expected.
Exception: An unapproved modified analysis file triggers a pause and review.
Do not trigger: General statistical model selection.

## Inputs and outputs
Use authorized project materials and record unknown inputs. Produce the task-specific template.json with evidence, decisions, limitations and unresolved questions; do not invent facts.

## Wording-only authorization
Record editable sections, author authorization, permitted changes and excluded content. Lock results, design, methodology, strength of inference, relevant nulls and material limitations unless separately authorized. Ask S08 to check both drafts. Escalate changes to locked content or unclear scope to the author before acceptance.
