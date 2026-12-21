import argparse
from pathlib import Path
from hashlib import sha256
import secrets
import re
from benchmark_io import read,write


LEAK = re.compile(
    r'\b(?:S0[1456789]|S1[01235]|scientific-story-builder|scientific-evidence-tracker|'
    r'medical-ai-output-evaluator|biomedical-statistical-review|biomedical-literature-review|'
    r'journal-submission-validator|scientific-figure-qa|'
    r'(?:(?:experimental\s+)?(?:condition|arm|group)|实验组|条件)\s*[:=]?\s*[ABC]\b|'
    r'[ABC]\s*(?:组|条件))\b', re.IGNORECASE
)


def blind(runs_dir, reviewer_dir, mapping_path):
    source, output, private = map(lambda p:Path(p).resolve(),(runs_dir,reviewer_dir,mapping_path))
    if private==output or output in private.parents or source==output or output in source.parents or source in output.parents:
        raise ValueError('keep source records, blinded material and mapping separate')
    completed=[];seen=set();excluded=[]
    for path in sorted(source.glob('*.json')):
        rec=read(path)
        if rec['run_id'] in seen:
            raise ValueError('duplicate run ID')
        seen.add(rec['run_id'])
        if rec['status']!='COMPLETED':
            excluded.append({'run_id':rec['run_id'],'status':rec['status']})
            continue
        if sha256(rec['raw_utf8'].encode('utf8')).hexdigest()!=rec['raw_sha256']:
            raise ValueError('raw response hash mismatch')
        text=rec.get('final_utf8',rec['raw_utf8'])
        if not text.strip() or text not in rec['raw_utf8']:
            raise ValueError('final response is not a nonempty verbatim excerpt')
        completed.append((rec,text))
    if not completed:
        raise ValueError('no completed responses to blind')
    if private.exists():
        raise ValueError('mapping already exists')
    output.mkdir()
    mapping={}
    secrets.SystemRandom().shuffle(completed)
    for rec,text in completed:
        bid=secrets.token_hex(12)
        mapping[bid]={k:rec[k] for k in ('run_id','case_id','condition','replicate','configuration','raw_sha256')}
        hits=sorted(set(LEAK.findall(text)),key=str.casefold)
        mapping[bid]['final_extraction']=rec.get('final_extraction','whole_raw_unsegmented')
        mapping[bid]['condition_leakage']={'detected_markers':hits,'manual_review':'PENDING'}
        write(output/(bid+'.json'),{'blind_id':bid,'case_id':rec['case_id'],'response_text':text})
    write(private,{'mapping':mapping,'excluded':excluded})


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Create condition-blind records and a separate internal key')
    p.add_argument('runs');p.add_argument('reviewer_dir');p.add_argument('private_mapping')
    try:
        blind(**dict(zip(('runs_dir','reviewer_dir','mapping_path'),vars(p.parse_args()).values())))
    except (OSError,ValueError,KeyError) as exc:
        p.error(str(exc))
