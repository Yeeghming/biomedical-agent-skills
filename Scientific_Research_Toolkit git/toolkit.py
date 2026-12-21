import argparse,csv,hashlib,json,sys,difflib,os,re,ntpath
from zipfile import BadZipFile
from pathlib import Path

def files(path):
 p=Path(path)
 def reparse(q):
  v=q.lstat()
  return q.is_symlink() or bool(getattr(v, 'st_file_attributes', 0) & 0x400)
 if not p.is_dir(): raise ValueError('input must be a directory')
 absolute=p.absolute()
 for q in (*reversed(absolute.parents),absolute):
  if reparse(q): raise ValueError('input path traverses a link or reparse point')
 found=[]
 def walk_error(e): raise e
 for root,dirs,names in os.walk(p,followlinks=False,onerror=walk_error):
  dirs[:]=[d for d in dirs if not reparse(Path(root,d))]
  for name in names:
   q=Path(root,name)
   if not reparse(q) and q.is_file(): found.append(q)
 return sorted(found)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''): h.update(chunk)
 return h.hexdigest()
def manifest_key(key):
 if not key or ntpath.splitdrive(key)[0] or key.startswith(('/', '\\')) or '\x00' in key:
  raise ValueError('manifest paths must be relative')
 parts = re.split(r'[/\\]+',key)
 if '..' in parts:
  raise ValueError('manifest paths cannot contain parent traversal')
 normalized = '/'.join(part for part in parts if part and part!='.')
 if not normalized:
  raise ValueError('manifest path is empty after normalization')
 return normalized

def manifest_pairs(pairs):
 normalized={}
 for key,value in pairs:
  key=manifest_key(key)
  if key in normalized:
   raise ValueError(f'duplicate manifest path after normalization: {key}')
  if not isinstance(value,str) or not re.fullmatch(r'[0-9a-fA-F]{64}',value):
   raise ValueError('manifest values must be SHA-256 hex')
  normalized[key]=value.lower()
 return normalized

def current_manifest(base, paths):
 pairs=[]
 for path in paths:
  key=path.relative_to(base).as_posix()
  if '\\' in key:
   raise ValueError(f'literal backslash in a filename is not portable: {key}')
  pairs.append((key,digest(path)))
 return manifest_pairs(pairs)

def main():
 a=argparse.ArgumentParser(description='Lightweight research utilities; outputs are written to stdout.')
 sub=a.add_subparsers(dest='command',required=True)
 for n in ('inventory','hash-create'):
  q=sub.add_parser(n);q.add_argument('directory')
 q=sub.add_parser('hash-check');q.add_argument('directory');q.add_argument('manifest')
 q=sub.add_parser('data-audit');q.add_argument('csv_file');q.add_argument('--key',action='append');q.add_argument('--rules')
 q=sub.add_parser('compare-text');q.add_argument('before');q.add_argument('after')
 q=sub.add_parser('figure-organize');q.add_argument('directory')
 q=sub.add_parser('figure-atlas');q.add_argument('directory');q.add_argument('output_pdf');q.add_argument('output_index');q.add_argument('--per-page',type=int,choices=[1,2,4],default=2)
 q=sub.add_parser('image-inspect');q.add_argument('directory')
 q=sub.add_parser('compare-docx');q.add_argument('before');q.add_argument('after');q.add_argument('--markdown',action='store_true')
 q=sub.add_parser('handover');q.add_argument('state');q.add_argument('--artifact',action='append',default=[])
 x=a.parse_args()
 if x.command in ('figure-organize','figure-atlas'):
  import figure_tools
  result=figure_tools.organize(Path(x.directory),files) if x.command=='figure-organize' else figure_tools.atlas(Path(x.directory),Path(x.output_pdf),Path(x.output_index),x.per_page,files)
 elif x.command in ('inventory','hash-create','hash-check'):
  base=Path(x.directory); fs=files(base)
  if x.command=='inventory': result=[{'path':str(f.relative_to(base)),'bytes':f.stat().st_size,'modified_ns':f.stat().st_mtime_ns} for f in fs]
  else:
   current=current_manifest(base,fs)
   if x.command=='hash-create': result=current
   else:
    old=json.loads(Path(x.manifest).read_text(encoding='utf-8-sig'),object_pairs_hook=manifest_pairs)
    if not isinstance(old,dict): raise ValueError('manifest must map relative paths to SHA-256 hex')
    result={'added':sorted(current.keys()-old.keys()),'missing':sorted(old.keys()-current.keys()),'changed':sorted(k for k in current.keys() & old.keys() if current[k]!=old[k])}
 elif x.command=='data-audit':
  from research_checks import audit
  result=audit(Path(x.csv_file),x.key or [],Path(x.rules) if x.rules else None)
 elif x.command=='image-inspect':
  from research_checks import inspect_images
  result=inspect_images(Path(x.directory),files,digest)
 elif x.command=='compare-docx':
  from research_checks import compare_docx, docx_markdown
  result=compare_docx(Path(x.before),Path(x.after))
  if x.markdown:
   print(docx_markdown(result));return
 elif x.command=='handover':
  from research_checks import handover
  print(handover(Path(x.state),[Path(y) for y in x.artifact]));return
 elif x.command=='compare-text':
  before=Path(x.before).read_text(encoding='utf-8').splitlines();after=Path(x.after).read_text(encoding='utf-8').splitlines()
  result={'warning':'Text comparison does not replace scientific review. DOCX is not supported.','diff':list(difflib.unified_diff(before,after,fromfile=Path(x.before).name,tofile=Path(x.after).name,lineterm=''))}
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':
 try: main()
 except (OSError,ValueError,csv.Error,ImportError,BadZipFile) as e: print('Error: '+str(e),file=sys.stderr);sys.exit(2)
