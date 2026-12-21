"""Deterministic filename classification and image-only PDF review atlas."""
import re, json, io
from pathlib import Path
from collections import Counter
from itertools import groupby

def organize(base, files):
 records=[]
 for f in files(base):
  if f.suffix.lower() not in ('.png','.jpg','.jpeg','.tif','.tiff'): continue
  rel=f.relative_to(base); text='/'.join(rel.parts)
  figs=re.findall(r'(?i)(?<![a-z])fig(?:ure)?[_\s-]*(s?\d+)(?!\d)',text)
  panels=re.findall(r'(?i)(?<![a-z])panel[_\s-]*([a-z])(?![a-z])',text)
  versions=re.findall(r'(?i)(?<![a-z0-9])v(\d+)(?!\d)',text)
  labels=re.findall(r'(?i)(?<![a-z])(recommended|current)(?![a-z])',text)
  figs=list(dict.fromkeys(('S' if x.upper().startswith('S') else '')+str(int(x.lstrip('sS'))) for x in figs));panels=list(dict.fromkeys(x.upper() for x in panels));versions=list(dict.fromkeys(str(int(x)) for x in versions));labels=list(dict.fromkeys(x.title() for x in labels))
  ok=len(figs)==1 and len(panels)==1 and len(versions)<=1 and len(labels)<=1
  figure=figs[0] if len(figs)==1 else '';panel=panels[0] if len(panels)==1 else ''
  if ok:
   supp=figure.startswith('S');number=int(figure.lstrip('S'));name=('Figure_S%02d' if supp else 'Figure_%02d')%number
   proposed=str(Path('Supplementary_Figures' if supp else 'Main_Figures',name,f.name))
  else: proposed=str(Path('Unclassified',f.name))
  records.append(dict(source_relative_path=rel.as_posix(),figure_type=('supplementary' if figure.startswith('S') else 'main') if figure else '',figure_number=figure,panel=panel,candidate_version=versions[0] if len(versions)==1 else '',candidate_label=labels[0] if len(labels)==1 else '',proposed_relative_path=proposed.replace('\\','/'),classification_status='classified' if ok else 'needs_review',conflict=False,notes='' if ok else 'ambiguous or missing figure/panel metadata'))
 counts=Counter(r['proposed_relative_path'].casefold() for r in records)
 def identity(r):
  return r['figure_number'],r['panel'],r['candidate_version']
 semantic=Counter(identity(r) for r in records if r['classification_status']=='classified')
 for r in records:
  r['conflict']=counts[r['proposed_relative_path'].casefold()]>1
  r['semantic_conflict']=r['classification_status']=='classified' and semantic[identity(r)]>1
 return sorted(records,key=lambda r:(r['classification_status']!='classified',r['figure_type'],int(r['figure_number'].lstrip('S') or 0),r['panel'],int(r['candidate_version'] or 0),r['source_relative_path']))

def atlas(base,pdf,index,per_page,files):
 from PIL import Image
 from reportlab.pdfgen import canvas
 from reportlab.lib.utils import ImageReader
 records=organize(base,files)
 if not records: raise ValueError('no supported images found')
 if pdf.resolve()==index.resolve(): raise ValueError('PDF and index paths must be distinct')
 for dest in (pdf,index):
  if dest.resolve().is_relative_to(base.resolve()): raise ValueError('outputs must be outside input directory')
  if dest.exists(): raise ValueError('output already exists: '+str(dest))
 for r in records:
  try:
   with Image.open(base/r['source_relative_path']) as im: im.verify()
  except Exception as e: raise ValueError('cannot decode image '+r['source_relative_path']+': '+str(e)) from e
 from reportlab.lib.pagesizes import A4
 w,h=A4
 buffer_pdf=io.BytesIO()
 c=canvas.Canvas(buffer_pdf,pagesize=A4)
 cols=1 if per_page in (1,2) else 2
 rows=per_page//cols
 def panel_group(r):
  if r['classification_status']=='classified':
   return r['figure_number'],r['panel']
  return 'Unclassified',r['source_relative_path']
 pages=[]
 page=[]
 for (fig,panel),group in groupby(records,panel_group):
  items=list(group)
  if page and len(page)+len(items)>per_page:
   pages.append(page);page=[]
  for offset in range(0,len(items),per_page):
   chunk=items[offset:offset+per_page]
   title='Unclassified' if fig=='Unclassified' else f'Figure {fig} / Panel {panel}'
   if offset:
    title+=' (continued)'
   page.extend((r,title) for r in chunk)
   if len(page)==per_page:
    pages.append(page);page=[]
 if page:
  pages.append(page)
 i=0
 for page_number,page in enumerate(pages,1):
  c.setFont('Helvetica',9)
  c.drawString(25,h-20,f'Review preview | Page {page_number} of {len(pages)}')
  for slot,(r,title) in enumerate(page):
   i+=1
   x=25+(slot%cols)*(w-50)/cols
   y=h-40-(slot//cols)*(h-65)/rows
   cw=(w-50)/cols
   ch=(h-65)/rows
   try:
    with Image.open(base/r['source_relative_path']) as im:
     im.load()
     im.thumbnail((int(cw-16),int(ch-40)))
     if im.mode not in ('RGB','L'):
      im=im.convert('RGB')
     image_bytes=io.BytesIO()
     im.save(image_bytes,format='PNG')
     image_bytes.seek(0)
     iw,ih=im.size
     c.drawImage(ImageReader(image_bytes),x+(cw-iw)/2,y-35-ih,width=iw,height=ih)
   except (OSError,ValueError) as exc:
    raise ValueError('cannot render '+r['source_relative_path']) from exc
   r['atlas_id']=f'IMG-{i:04d}'
   r['page']=page_number
   c.setFont('Helvetica',8)
   c.drawString(x+5,y-12,title)
   c.drawString(x+5,y-24,f"{r['atlas_id']}  V{r['candidate_version']} {r['candidate_label']}")
  c.showPage()
 c.save()
 created=[]
 try:
  for dest,data in ((pdf,buffer_pdf.getvalue()),(index,json.dumps(records,ensure_ascii=False,indent=2).encode('utf8'))):
   with dest.open('xb') as stream:
    created.append(dest)
    stream.write(data)
 except OSError:
  for dest in created:
   dest.unlink()
  raise
 return {'images':len(records),'pages':len(pages),'index':index.name,'note':'Review preview with source filenames in the UTF-8 index.'}
