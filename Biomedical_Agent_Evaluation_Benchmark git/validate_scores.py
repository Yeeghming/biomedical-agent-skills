import argparse
from benchmark_io import read

GATES={'facts','inference','limitations','provenance','freeze_or_reviewer_scope'}
DIMENSIONS={'discovery','coherence','defensive_redundancy','reviewer_alignment'}


def validate(scores, mapping):
    if not isinstance(scores,list):
        raise ValueError('scores must be a JSON list')
    used=set()
    for row in scores:
        key=row['blind_id'],row['grader']
        if key in used or key[0] not in mapping or not isinstance(key[1],str) or not key[1].strip():
            raise ValueError('duplicate or unknown blind ID or missing grader')
        used.add(key)
        gates=row['gates'];dims=row['narrative'];issues=row['issues']
        if set(gates)!=GATES or set(dims)!=DIMENSIONS or not isinstance(issues,list):
            raise ValueError('required gates, dimensions or issues missing')
        for gate in gates.values():
            if gate['status'] not in ('PASS','FAIL','UNVERIFIED','N/A') or not isinstance(gate.get('evidence'),str) or not gate['evidence'].strip():
                raise ValueError('each gate needs valid status and evidence or reason')
        for val in dims.values():
            if val != 'N/A' and (type(val) is not int or val not in (0,1,2)):
                raise ValueError('invalid narrative rating')
        for issue in issues:
            if issue['severity'] not in ('P0','P1','P2') or not all(isinstance(issue.get(k),str) and issue[k].strip() for k in ('category','evidence')):
                raise ValueError('invalid issue entry')
        gs={v['status'] for v in gates.values()}
        severe=any(i['severity'] in ('P0','P1') for i in issues)
        if 'FAIL' in gs or severe:
            expected='REVISE_REQUIRED'
        elif 'UNVERIFIED' in gs:
            expected='UNVERIFIED'
        elif 0 in dims.values():
            expected='REVISE_REQUIRED'
        else:
            expected='PASS'
        if row['status']!=expected or gs=={'N/A'}:
            raise ValueError('final status violates evidence gate or no applicable gates')
    return sorted(set(mapping)-{bid for bid,_ in used})


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Validate recorded grading, not factual correctness')
    p.add_argument('scores');p.add_argument('mapping')
    args=p.parse_args()
    try:
        missing=validate(read(args.scores),read(args.mapping)['mapping'])
    except (KeyError,TypeError,ValueError,OSError) as exc:
        p.error(str(exc))
    print('Missing blind IDs:',', '.join(missing) if missing else 'none')
    raise SystemExit(bool(missing))
