---
name: research-context-migrator
description: "Transfer a research project state and authorized next steps to another agent or conversation."
---

# research-context-migrator

## Scope and workflow
Use for cross-agent handover, interruptions and project resumption; not to initiate new analyses or infer missing scientific findings.
1. Confirm project identity, question, stage and authorized scope.
2. Extract confirmed scientific findings first, then linked evidence; separate facts, hypotheses and unverified claims.
3. Record freeze version, manifest, author decisions, completed and attempted tasks.
4. List remaining tasks, dependencies, blockers and clear next actions.
5. Specify authorization boundaries and stop conditions. Mark absent evidence and unresolved decisions as unknown.
Normal: Transfer confirmed finding with source, current freeze, completed work and next action.
Exception: Freeze version missing: mark unknown, ask for verification and do not claim frozen status.
Do not trigger: A request to run a new statistical analysis.

## Inputs and outputs
Use authorized project materials and record unknown inputs. Produce the task-specific template.json with evidence, decisions, limitations and unresolved questions; do not invent facts.

## Integrated tool handoff
C08 handover renders supplied state and optional tool artifacts. Verify source status before representing a finding as confirmed.
