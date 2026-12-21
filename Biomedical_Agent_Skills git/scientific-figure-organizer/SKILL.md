---
name: scientific-figure-organizer
description: "Organize biomedical figures, panels and candidate versions for author review."
---

# scientific-figure-organizer

## Scope and workflow
Use for Figure/Panel planning, candidates and author selection. Do not use for image manipulation, fraud detection, image diagnosis or unsupported automatic selection.
1. Identify the scientific question, evidence and narrative purpose of each panel.
2. Build figure and panel plan, distinguishing main and supplementary figures.
3. Run toolkit `figure-organize` on authorized images and `figure-atlas` for review; group alternatives to the same panel together. If tools are unavailable, request a verified inventory.
4. Separate confirmed, candidate and unclassified files; ask an author to select and record their rationale. Filename labels are descriptions, not scientific recommendations.
5. Check the final mapping and legend against source evidence. Escalate scientific, statistical and image-integrity decisions to qualified humans.
Normal: Two alternatives for one panel are adjacent and await author selection.
Exception: Ambiguous filename remains unclassified; do not infer identity.
Do not trigger: A request to alter a biomedical image or diagnose a patient.

## Inputs and outputs
Use authorized project materials and record unknown inputs. Produce the task-specific template.json with evidence, decisions, limitations and unresolved questions; do not invent facts.

## Integrated tool handoff
Use C03 semantic_conflict for same normalized Figure/Panel/version candidates. C04 groups candidates for review. Use S06 for technical file and legend consistency checks.
