# Scientific Research Toolkit V0.5.1

Python 3.10+. Install with python -m pip install -r requirements.txt. Run python toolkit.py --help. Redirect JSON using an explicitly UTF-8 shell. Save outputs outside the input tree.

| Module | Subcommand and example arguments |
|---|---|
| C01 | inventory example |
| C02 | hash-create example (save as manifest.json), then hash-check example manifest.json |
| C03 | figure-organize example/figures |
| C04 | figure-atlas example/figures atlas.pdf index.json --per-page 2 |
| C05 | image-inspect example/figures |
| C06 | data-audit example/visits.csv --key subject --key visit --rules example/audit_rules.json |
| C07 | compare-text example/prior.txt example/revised.txt or compare-docx example/prior.docx example/revised.docx --markdown |
| C08 | handover example/state.json --artifact audit-output.json |

File scanning rejects linked ancestors and skips reparse points. It does not guarantee safety under concurrent directory replacement. A matching hash establishes byte identity. Figure classification uses explicit filename and directory tokens. PDF/index output uses exclusive creation and restores ordinary write failures, with filenames in the UTF-8 index. Image dimensions, DPI and byte identity are technical observations.

CSV supports missing_markers, fields (type text/number/date, min, max, allowed) and comparisons (left, right, type, op le/lt/ge/gt/eq). Record numbers include the header and count logical CSV records. DOCX covers main-body paragraphs and ordinary table cells; formatting, merged/complex layouts, embedded objects, headers, footers and Word revision tracking are outside scope. Handover preserves supplied status and summarizes optional tool artifacts. No automatic scientific verification is represented.

Install requirements-test.txt and run python -B demo_and_test.py. Pass a new folder as an argument to retain mock project inputs and actual outputs. No project license has been assigned.

V0.5.1 manifests emit POSIX-separated relative keys. Checks accept Windows separators in legacy manifests, normalize dot/empty components, preserve case and reject duplicate normalized paths or parent traversal. Native filenames containing literal backslashes are outside the portable manifest format. DOCX reports ordinary-table rows and cell counts by table order plus matched-text position changes; repeat text or reordered tables may require manual attribution.
