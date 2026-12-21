
"""Read-only biomedical research QA helpers."""
import csv
import json
import math
import operator
from collections import defaultdict
from datetime import date
from difflib import SequenceMatcher
from xml.etree import ElementTree as ET
from zipfile import ZipFile

IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.tif', '.tiff'}


def inspect_images(base, files, digest):
    from PIL import Image
    rows = []
    groups = defaultdict(list)
    for path in files(base):
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        row = {'path': path.relative_to(base).as_posix(), 'sha256': digest(path),
               'encoding': None, 'dimensions': None, 'mode': None, 'dpi': None,
               'frames': None, 'decode_ok': False, 'issue': None}
        groups[row['sha256']].append(row['path'])
        try:
            with Image.open(path) as im:
                row.update(encoding=im.format, dimensions=im.size, mode=im.mode,
                           dpi=[float(x) for x in im.info['dpi']] if im.info.get('dpi') else None, frames=getattr(im, 'n_frames', 1))
                for frame in range(row['frames']):
                    im.seek(frame)
                    im.load()
            row['decode_ok'] = True
        except (OSError, TypeError, ValueError, ZeroDivisionError, SyntaxError, Image.DecompressionBombError) as exc:
            row['issue'] = f'{type(exc).__name__}: {str(exc).replace(str(path), row["path"])}'
        row['dpi_missing'] = row['dpi'] is None
        rows.append(row)
    return {'files': rows, 'byte_identical_groups': [paths for paths in groups.values() if len(paths)>1]}


def audit(path, keys, config):
    rules = json.loads(config.read_text(encoding='utf8')) if config else {}
    if not isinstance(rules, dict) or rules.keys() - {'missing_markers', 'fields', 'comparisons'}:
        raise ValueError('invalid rules object')
    markers = rules.get('missing_markers', [])
    field_rules = rules.get('fields', {})
    comparisons = rules.get('comparisons', [])
    if not isinstance(markers, list) or any(not isinstance(x, str) for x in markers):
        raise ValueError('missing_markers must be a list of strings')
    if not isinstance(field_rules, dict) or not isinstance(comparisons, list):
        raise ValueError('invalid fields or comparisons rules')
    missing_markers = {'', *(x.strip() for x in markers)}
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        headings = next(reader, None)
        if not headings or any(not k.strip() for k in headings):
            raise ValueError('nonempty CSV header required')
        if len(set(headings)) != len(headings):
            raise ValueError('duplicate CSV header')
        if len(set(keys)) != len(keys) or set(keys + list(field_rules)) - set(headings):
            raise ValueError('unknown or repeated key or rule column')
        rows = []
        for number, row in enumerate(reader, 2):
            if len(row) != len(headings):
                raise ValueError(f'CSV field count mismatch at record {number}')
            rows.append((number, dict(zip(headings, row))))

    def value(raw, kind):
        if kind == 'number':
            number = float(raw)
            if not math.isfinite(number):
                raise ValueError('non-finite number')
            return number
        if kind == 'date':
            return date.fromisoformat(raw)
        return raw

    problems = {}
    kinds = {'text', 'number', 'date'}
    for column, spec in field_rules.items():
        if not isinstance(spec, dict) or spec.keys() - {'type','min','max','allowed'}:
            raise ValueError(f'invalid rule for {column}')
        kind = spec.get('type','text')
        allowed = spec.get('allowed')
        if kind not in kinds or (allowed is not None and not isinstance(allowed,list)):
            raise ValueError(f'invalid type or allowed list for {column}')
        low,high = (value(spec[k],kind) if k in spec else None for k in ('min','max'))
        if low is not None and high is not None and low > high:
            raise ValueError(f'inverted limits for {column}')
        eligible = None if allowed is None else [value(item,kind) for item in allowed]
        issues = problems[f'field:{column}'] = []
        for number, row in rows:
            raw = row[column].strip()
            if raw in missing_markers:
                continue
            try:
                v = value(raw,kind)
                if (low is not None and v<low) or (high is not None and v>high) or (eligible is not None and v not in eligible):
                    issues.append(number)
            except ValueError:
                issues.append(number)
    operations = {'le':operator.le,'lt':operator.lt,'ge':operator.ge,'gt':operator.gt,'eq':operator.eq}
    for index, spec in enumerate(comparisons,1):
        if not isinstance(spec,dict) or set(spec) != {'left','right','op','type'}:
            raise ValueError('comparison requires left, right, op and type')
        left,right,op,kind = (spec[k] for k in ('left','right','op','type'))
        if left not in headings or right not in headings or op not in operations or kind not in kinds:
            raise ValueError('unknown comparison column, operation or type')
        issues = problems[f'comparison:{index}'] = []
        for number,row in rows:
            x,y = row[left].strip(),row[right].strip()
            if x in missing_markers or y in missing_markers:
                continue
            try:
                if not operations[op](value(x,kind),value(y,kind)):
                    issues.append(number)
            except ValueError:
                issues.append(number)
    groups = defaultdict(list)
    missing_keys = []
    for number,row in rows:
        if not keys:
            break
        key = tuple(row[k] for k in keys)
        if any(x.strip() in missing_markers for x in key):
            missing_keys.append(number)
        else:
            groups[key].append(number)
    duplicates = [v for v in groups.values() if len(v)>1]
    result = {'rows':len(rows),'missing':{k:sum(r[k].strip() in missing_markers for _,r in rows) for k in headings},
              'rules':{k:{'count':len(v),'record_numbers':v} for k,v in problems.items()},
              'rule_anomaly_records': sorted({n for v in problems.values() for n in v})}
    if keys:
        result.update(key_columns=keys,missing_key_records=missing_keys,duplicate_groups=duplicates,
                      duplicate_key_rows=sum(len(v)-1 for v in duplicates))
    return result


W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
LIMIT = 16 * 1024 * 1024


def paragraphs(node):
    return [''.join(run.text or '' for run in para.iter(W+'t'))
            for para in node.findall(W+'p')]


def docx_blocks(path):
    with ZipFile(path) as z:
        try:
            info = z.getinfo('word/document.xml')
        except KeyError as exc:
            raise ValueError('DOCX main document part not found') from exc
        if info.file_size > LIMIT:
            raise ValueError('DOCX main document part exceeds 16 MiB')
        data = z.read(info)
    if b'<!doctype' in data.lower().replace(b'\x00',b''):
        raise ValueError('XML document type is unsupported')
    try:
        body = ET.fromstring(data).find(W+'body')
    except ET.ParseError as exc:
        raise ValueError('invalid DOCX XML') from exc
    if body is None:
        raise ValueError('DOCX body missing')
    blocks = []
    tables = []
    pnum = tnum = 0
    for node in body:
        if node.tag == W+'p':
            pnum += 1
            text = ''.join(run.text or '' for run in node.iter(W+'t'))
            blocks.append((f'P{pnum}', text))
        elif node.tag == W+'tbl':
            tnum += 1
            rows = node.findall(W+'tr')
            tables.append([len(row.findall(W+'tc')) for row in rows])
            for rownum,row in enumerate(rows,1):
                for colnum,cell in enumerate(row.findall(W+'tc'),1):
                    blocks.append((f'T{tnum}R{rownum}C{colnum}', '\n'.join(paragraphs(cell))))
    return blocks,tables


def compare_docx(before, after):
    old,old_tables = docx_blocks(before)
    new,new_tables = docx_blocks(after)
    matcher = SequenceMatcher(None,[v for _,v in old],[v for _,v in new],autojunk=False)
    changes = [{'change':tag,'before':old[i:j],'after':new[k:l]}
               for tag,i,j,k,l in matcher.get_opcodes() if tag!='equal']
    table_changes = []
    for i in range(max(len(old_tables),len(new_tables))):
        previous = old_tables[i] if i<len(old_tables) else None
        current = new_tables[i] if i<len(new_tables) else None
        if previous != current:
            table_changes.append({"table":f'T{i+1}',"before_cells_per_row":previous,
                                  "after_cells_per_row":current})
    relocated = [{"before":old[i+offset][0],"after":new[k+offset][0],"text":old[i+offset][1]}
                 for tag,i,j,k,l in matcher.get_opcodes() if tag=='equal'
                 for offset in range(j-i)
                 if old[i+offset][0].startswith('T') and new[k+offset][0].startswith('T')
                 and old[i+offset][0]!=new[k+offset][0]]
    return {'changes':changes,'table_structure_changes':table_changes,'cell_alignment_changes':relocated,
            'scope':'Main-body text and ordinary tables by ordinal and physical cell positions. Equal text alignments, especially repeated strings, are not proof of cell identity. Review alignment manually. Formatting, merged-cell geometry, headers, footers, revisions, nested tables and embedded objects are outside scope.'}


def docx_markdown(result):
    lines=['# DOCX comparison',result['scope']]
    for record in result['changes']:
        lines.extend(['', '## '+record['change']])
        for key in ('before','after'):
            lines.extend(f'- {key} {loc} {json.dumps(text,ensure_ascii=False)}' for loc,text in record[key])
    for entry in result['table_structure_changes']:
        lines.append(f"- {entry['table']} cells per row: {entry['before_cells_per_row']} → {entry['after_cells_per_row']}")
    for entry in result['cell_alignment_changes']:
        lines.append(f"- Equal text aligned at {entry['before']} → {entry['after']}: {json.dumps(entry['text'],ensure_ascii=False)}")
    return '\n'.join(lines)


def handover(path, artifacts):
    state = json.loads(path.read_text(encoding='utf8'))
    if not isinstance(state,dict):
        raise ValueError('handover state must be a JSON object')
    fields = ('project_identity','research_goal','current_stage','version','confirmed_findings',
              'evidence_locations','frozen_version','completed_tasks','attempted_tasks','author_decisions',
              'unfinished_tasks','blockers','key_files','authorized_scope','next_actions','stop_conditions')
    lines = ['# Research handover','Source-provided status. Independent verification is pending unless evidence is inspected.']
    for field in fields:
        data=state.get(field)
        lines.extend(['', '## '+field.replace('_',' ').title(),
                      'Not provided' if data is None or data=='' else json.dumps(data,ensure_ascii=False,indent=2)])
    if artifacts:
        lines+=['','## Attached tool output summaries']
        for artifact in artifacts:
            data=json.loads(artifact.read_text(encoding='utf8'))
            if isinstance(data,dict):
                counts={k:len(v) if isinstance(v,(dict,list)) else v for k,v in data.items()
                        if isinstance(v,(dict,list,int,bool))}
                summary=json.dumps(counts,ensure_ascii=False)
            elif isinstance(data,list):
                summary=f'{len(data)} entries'
            else:
                raise ValueError('artifact must be a JSON object or list')
            lines.append(f'- {artifact.name} — {summary}')
    return '\n'.join(lines)
