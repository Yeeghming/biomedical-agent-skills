import argparse
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from benchmark_io import case_ids,read,write


def record(args):
    if args.case not in case_ids():
        raise ValueError('unknown case ID')
    config = read(args.config)
    if not isinstance(config, dict) or not isinstance(config.get('model'), str) or not config['model'].strip():
        raise ValueError('config must be an object with a nonempty model')
    raw = Path(args.raw).read_bytes() if args.raw else b''
    if args.status=='COMPLETED' and not raw.strip():
        raise ValueError('completed run requires real raw output')
    if not args.run_id.strip() or not args.replicate.strip():
        raise ValueError('run ID and replicate must be nonempty')
    final_path=getattr(args,'final',None)
    verification_path=getattr(args,'verification',None)
    final=Path(final_path).read_bytes() if final_path else raw
    verification=Path(verification_path).read_bytes() if verification_path else b''
    if final_path and (not final.strip() or final not in raw):
        raise ValueError('final response must be an exact, nonempty byte excerpt of raw output')
    if verification_path and (not verification.strip() or verification not in raw):
        raise ValueError('verification record must be an exact, nonempty byte excerpt of raw output')
    if args.status!='COMPLETED' and (final_path or verification_path):
        raise ValueError('excerpts require a completed run')
    write(args.destination, {'run_id':args.run_id,'case_id':args.case,'condition':args.arm,
          'replicate':args.replicate,'configuration':config,'status':args.status,
          'imported_at':datetime.now(timezone.utc).isoformat(),'raw_utf8':raw.decode('utf8'),
           'final_utf8':final.decode('utf8'),'final_extraction':'verbatim_excerpt' if final_path else 'whole_raw_unsegmented',
          'verification_utf8':verification.decode('utf8') if verification_path else None,
          'verification_capture':'verbatim_excerpt' if verification_path else 'raw_retained_no_separate_excerpt',
          'raw_sha256':sha256(raw).hexdigest(),'prompt_sha256':sha256(Path(args.prompt).read_bytes()).hexdigest()})


if __name__=='__main__':
    p=argparse.ArgumentParser(description='Import one externally generated model run without scoring it')
    p.add_argument('destination');p.add_argument('run_id');p.add_argument('case')
    p.add_argument('arm',choices='ABC');p.add_argument('prompt');p.add_argument('config')
    p.add_argument('--final',help='verbatim final answer excerpt from raw output');p.add_argument('--verification',help='verbatim verification excerpt from raw, if separable')
    p.add_argument('--raw');p.add_argument('--replicate',default='1')
    p.add_argument('--status',choices=['COMPLETED','FAILED','NOT_RUN'],default='COMPLETED')
    try:
        record(p.parse_args())
    except (OSError,ValueError) as exc:
        p.error(str(exc))
