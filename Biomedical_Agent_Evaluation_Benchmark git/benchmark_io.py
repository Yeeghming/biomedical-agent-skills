import json
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def write(path, data):
    with Path(path).open('x', encoding='utf8') as output:
        json.dump(data, output, indent=2, ensure_ascii=False)
        output.write('\n')


def case_ids():
    base = Path(__file__).resolve().parent / 'agent_inputs'
    return {c['case_id'] for p in base.glob('*.json') for c in read(p)}
