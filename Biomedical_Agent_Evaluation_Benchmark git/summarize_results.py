import argparse
from collections import Counter,defaultdict
import json
from benchmark_io import read
from validate_scores import DIMENSIONS,validate


def summarize(scores, manifest):
    mapping=manifest['mapping']
    missing=validate(scores,mapping)
    by_arm=defaultdict(Counter)
    errors=Counter()
    severe=Counter()
    by_case=defaultdict(dict)
    per_response=defaultdict(list)
    narrative_by_arm={arm:{dim:[] for dim in DIMENSIONS} for arm in "ABC"}
    matching_strata=defaultdict(dict)
    configurations=defaultdict(lambda:defaultdict(set))
    for row in scores:
        bid=row['blind_id']
        rec=mapping[bid]
        arm=rec['condition']
        by_arm[arm][row['status']]+=1
        per_response[bid].append(row)
        for dim in DIMENSIONS:
            narrative_by_arm[arm][dim].append(row['narrative'][dim])
        for i in row['issues']:
            errors[i['category']]+=1
            if i['severity'] in ('P0','P1'):
                severe[f"{arm}:{i['severity']}"]+=1
        config=json.dumps(rec['configuration'],sort_keys=True)
        key=(rec['case_id'],rec['replicate'],row['grader'],config)
        if arm in by_case[key]:
            raise ValueError('multiple results for same case, replicate, grader, model configuration and arm')
        by_case[key][arm]=row['status']
        matching_strata[key][arm]=row['narrative']
        configurations[key[:3]][arm].add(config)
    narrative_summary={}
    for arm in "ABC":
        narrative_summary[arm]={}
        for dim,values in sorted(narrative_by_arm[arm].items()):
            numeric=[v for v in values if v!='N/A']
            narrative_summary[arm][dim]={'effective_n':len(numeric),'na_n':len(values)-len(numeric),
                'mean':sum(numeric)/len(numeric) if numeric else None,'score_counts':dict(Counter(numeric))}
    pairs={}
    dimension_pairs={}
    for new,old in [('B','A'),('C','A'),('C','B')]:
        label=new+'-'+old
        mismatched=sum(1 for arms in configurations.values()
                       if new in arms and old in arms and arms[new]!=arms[old])
        comparable=[(key,arms) for key,arms in matching_strata.items() if new in arms and old in arms]
        missing_side=sum(1 for arms in configurations.values() if (new in arms)!=(old in arms))
        by_dimension={}
        for dim in sorted(DIMENSIONS):
            deltas=[]
            na=0
            for key,arms in comparable:
                earlier,later=arms[old][dim],arms[new][dim]
                if 'N/A' in (earlier,later):
                    na+=1
                    continue
                deltas.append({'case_id':key[0],'replicate':key[1],'grader':key[2],
                               'configuration':json.loads(key[3]),'old_score':earlier,'new_score':later,
                               'difference':later-earlier})
            by_dimension[dim]={'effective_n':len(deltas),'na_pairs':na,
                               'mean_difference':sum(x['difference'] for x in deltas)/len(deltas) if deltas else None,
                               'paired_observations':deltas}
        dimension_pairs[label]={'matched_grader_pairs':len(comparable),
                                'strata_with_configuration_mismatch':mismatched,
                                'strata_with_missing_scored_arm':missing_side,'dimensions':by_dimension}
        pairs[label]=dict(Counter(
            f'{arms[old]} → {arms[new]}' for arms in by_case.values() if new in arms and old in arms))
    disagreements={bid: sorted({x['grader'] for x in rows}) for bid, rows in per_response.items()
                   if len({json.dumps([x['status'],x['narrative'],x['gates']],sort_keys=True)
                           for x in [{**row,'gates':{k:v['status'] for k,v in row['gates'].items()}} for row in rows]})>1}
    return {'status':'RECORDED_SCORES' if scores else 'NOT_RUN',
            'counts_are_grader_records':True,'arm_verdicts':dict(by_arm),'issue_counts':dict(errors),
            'severe_issue_counts':dict(severe),'paired_verdict_transitions':pairs,
            'narrative_by_arm':narrative_summary,'paired_narrative_differences':dimension_pairs,
            'unscored_responses_by_arm':dict(Counter(mapping[bid]['condition'] for bid in missing)),
            'missing_blind_ids':missing,'excluded_runs':manifest.get('excluded',[]),
            'scoring_disagreements':disagreements}


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Aggregate actual recorded grades by arm and paired task')
    p.add_argument('scores');p.add_argument('mapping');args=p.parse_args()
    try:
        print(json.dumps(summarize(read(args.scores),read(args.mapping)),ensure_ascii=False,indent=2))
    except (KeyError,TypeError,ValueError,OSError) as exc:
        p.error(str(exc))
