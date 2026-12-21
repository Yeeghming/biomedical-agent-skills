
"""Reconcile preregistered runs with actual, compatible completion records."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

from benchmark_io import case_ids, read

CONFIG_FIELDS={'model','model_snapshot','system_configuration','decoding_parameters',
               'tools','output_budget','context_protocol'}


def key(row):
    return tuple(row[field] for field in ('case_id','condition','replicate'))


def reconcile(plan,records):
    config=plan['configuration']
    if config is not None and (not isinstance(config,dict) or CONFIG_FIELDS-config.keys()
                               or any(config[k] is None for k in CONFIG_FIELDS)):
        raise ValueError('lock all required model configuration fields before collecting runs')
    slots=plan['slots']
    keys=[key(row) for row in slots]
    if not keys or len(keys)!=len(set(keys)) or any(
            c not in case_ids() or a not in ('A','B','C') or not isinstance(rep,str) or not rep.strip()
            for c,a,rep in keys):
        raise ValueError('unknown, empty or duplicate plan slot')
    observed=defaultdict(list)
    seen=set()
    unexpected=[]
    for row in records:
        rid=row['run_id']
        if not rid or rid in seen:
            raise ValueError('run ID must be unique')
        seen.add(rid)
        k=key(row)
        if k not in keys:
            unexpected.append({'run_id':rid,'slot':k})
        else:
            observed[k].append(row)
    observations=[]
    for slot in slots:
        runs=observed[key(slot)]
        eligible=[]
        rejected=[]
        for row in runs:
            if row['status']!='COMPLETED':
                rejected.append({'run_id':row['run_id'],'reason':row['status']})
                continue
            if config is None or row['configuration']!=config:
                reason='CONFIGURATION_UNLOCKED_OR_MISMATCH'
            elif not row.get('raw_utf8','').strip() or sha256(row['raw_utf8'].encode('utf8')).hexdigest()!=row.get('raw_sha256'):
                reason='MISSING_OR_INCONSISTENT_RAW'
            elif row.get('final_extraction')!='verbatim_excerpt' or not row.get('final_utf8','').strip() or row['final_utf8'] not in row['raw_utf8']:
                reason='FINAL_EXCERPT_NOT_CONFIRMED'
            else:
                eligible.append(row['run_id'])
                continue
            rejected.append({'run_id':row['run_id'],'reason':reason})
        status='COMPLETE' if len(eligible)==1 else 'DUPLICATE_COMPLETIONS' if eligible else 'MISSING'
        observations.append({**slot,'status':status,'eligible_run_ids':eligible,'other_attempts':rejected})
    complete=sum(row['status']=='COMPLETE' for row in observations)
    return {'plan_id':plan['plan_id'],'configuration_locked':config is not None,
            'state':'NOT_RUN' if not any(observed.values()) and not unexpected else
                    'COMPLETE' if complete==len(slots) and not unexpected else 'INCOMPLETE',
            'expected_runs':len(slots),'recorded_attempts':len(seen),
            'slot_counts':dict(Counter(x['status'] for x in observations)),
            'by_condition':{arm:dict(Counter(x['status'] for x in observations if x['condition']==arm)) for arm in 'ABC'},
            'slots':observations,'unexpected_runs':unexpected}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    parser.add_argument('runs',type=Path,nargs='?')
    args=parser.parse_args()
    try:
        runs=[] if args.runs is None else [read(p) for p in sorted(args.runs.glob('*.json'))]
        if args.runs is not None and not args.runs.is_dir():
            raise ValueError('runs directory does not exist')
        print(json.dumps(reconcile(read(args.plan),runs),indent=2,ensure_ascii=False))
    except (OSError,TypeError,KeyError,ValueError) as exc:
        parser.error(str(exc))
