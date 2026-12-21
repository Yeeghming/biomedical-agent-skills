---
name: scientific-figure-qa
description: "Inspect technical properties, legends and traceability of biomedical figures and panels."
---

# scientific-figure-qa

Use for final technical and scientific consistency review, with figure originals, legends, accepted version ledger and cited results. S05 organizes candidates and author selection.
1. Match expected figure/panel identifiers, version and file inventory. Run C05 image-inspect for encoding, dimensions, DPI, frame count, decode status and identical bytes. Missing DPI is an observation whose significance depends on output requirements. Byte identity may be legitimate and is not proof of misconduct.
2. Check labels, unit/group names, scale, sample denominator, uncertainty bars and statistical annotations against legend and evidence. Record exact locations. Inspect content separately from the technical file properties.
3. Classify technical defects, scientific discrepancies and open human decisions. Ask for missing originals or evidence. Freeze only after appropriate confirmation. Never alter originals or infer scientific fraud from technical output.
Normal: TIFF opens and the measured pixel dimensions meet the supplied requirement.
Exception: Missing legend leaves panel inference unverified.
Do not trigger: Sorting candidates for author selection.

Record the result in [template.json](template.json).
