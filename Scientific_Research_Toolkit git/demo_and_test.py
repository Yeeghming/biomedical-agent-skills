from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
import csv
import hashlib
import json
import os
import runpy
import sys
import tempfile
from zipfile import ZipFile

from PIL import Image,ImageDraw
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
TOOL=ROOT/'toolkit.py'
results=[]


def check(name, condition):
    results.append((name,'PASS' if condition else 'FAIL'))


def invoke(*args):
    old=sys.argv
    sys.argv=[str(TOOL),*(str(x) for x in args)]
    out,err=StringIO(),StringIO()
    code=0
    try:
        with redirect_stdout(out),redirect_stderr(err):
            try:
                runpy.run_path(str(TOOL),run_name='__main__')
            except SystemExit as e:
                code=e.code or 0
    finally:
        sys.argv=old
    return code,out.getvalue(),err.getvalue()


def emit(outputs,name,*args,text=False):
    code,out,err=invoke(*args)
    if code:
        raise AssertionError(f'{name}: {err}')
    (outputs/(name+('.md' if text else '.json'))).write_text(out,encoding='utf8')
    check(name,True)
    return out if text else json.loads(out)


def put(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')


def fixture_docx(path,caption,value):
    namespace='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    xml=f'<w:document xmlns:w="{namespace}"><w:body><w:p><w:r><w:t>{caption}</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>{value}</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>'
    types='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
    rel='<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'
    with ZipFile(path,'w') as z:
        z.writestr('[Content_Types].xml',types)
        z.writestr('_rels/.rels',rel)
        z.writestr('word/document.xml',xml)


def execute(base):
    src=base/'中文 Synthetic study'
    outputs=base/'Actual_Outputs'
    imgs=src/'figures'
    imgs.mkdir(parents=True)
    outputs.mkdir()
    data=src/'visits.csv'
    with data.open('w',newline='',encoding='utf8') as stream:
        w=csv.writer(stream)
        w.writerow(['subject','visit','group','day_start','day_end','marker'])
        for i in range(1,11):
            for v in (1,2):
                w.writerow([f'S{i:02}',v,'A' if i<=5 else 'B','2020-01-01','2020-01-02',i+v])
        w.writerow(['S01',1,'A','2020-01-05','2020-01-02','NA'])
        w.writerow([' ',2,'C','2020-01-01','invalid',200])
    rules=src/'audit_rules.json'
    put(rules,{'missing_markers':['NA'],'fields':{'marker':{'type':'number','min':0,'max':20},
        'group':{'allowed':['A','B']},'day_end':{'type':'date'}},'comparisons':[
        {'left':'day_start','right':'day_end','op':'le','type':'date'}]})
    (src/'prior.txt').write_text('Synthetic: 22 visits intended for audit.\n',encoding='utf8')
    (src/'revised.txt').write_text('Synthetic: 22 records were audited, including one duplicate key group.\n',encoding='utf8')
    fixture_docx(src/'prior.docx','Synthetic preliminary count',22)
    fixture_docx(src/'revised.docx','Synthetic rows with identifiable composite key',21)
    state=src/'state.json'
    put(state,{'project_identity':'Synthetic repeated-visit marker project','research_goal':'Demonstrate data and evidence workflow',
               'current_stage':'Synthetic revision audit','confirmed_findings':['22 CSV records, one missing key and one duplicate observed key group'],
               'evidence_locations':['visits.csv','../Actual_Outputs/data_audit.json'],
               'unfinished_tasks':['Review duplicate source and date anomalies'],'authorized_scope':'Synthetic review only',
               'stop_conditions':'Do not fit a model before data review'})
    files=['Figure_01_Panel_A_V02.png','Figure_1_Panel_A_V2.png','Figure_1_Panel_A_V10.png','Figure_S1_Panel_A_V1.tiff']
    for name in files:
        im=Image.new('RGB',(480,275),'white')
        draw=ImageDraw.Draw(im)
        draw.text((24,20),'SYNTHETIC DESIGN: visits nested within subjects',fill='black')
        for y, text in [(75,'10 simulated subjects'),(130,'20 scheduled observations'),(185,'2 injected audit rows')]:
            draw.rectangle((25,y,450,y+34),outline='navy',width=2)
            draw.text((33,y+8),text,fill='black')
        im.save(imgs/name,dpi=(150,150))
    (imgs/'identical.png').write_bytes((imgs/files[0]).read_bytes())
    corrupt=src/'image_exceptions'
    corrupt.mkdir()
    (corrupt/'broken.png').write_bytes(b'synthetic corrupt image')
    before=emit(outputs,'freeze_manifest','hash-create',src)
    listing=emit(outputs,'inventory','inventory',src)
    check('inventory includes Chinese-path fixtures',len(listing)==len(before) and 'visits.csv' in before)
    audit=emit(outputs,'data_audit','data-audit',data,'--key','subject','--key','visit','--rules',rules)
    check('composite key, marker, date, enum, range and comparison',audit['duplicate_groups']==[[2,22]]
          and audit['missing_key_records']==[23] and audit['missing']['marker']==1
          and audit['rules']['comparison:1']['record_numbers']==[22,23]
          and audit['rule_anomaly_records']==[22,23] and len(audit['rules'])==4)
    legacy=invoke('data-audit',data,'--key','subject')
    check('legacy single key',legacy[0]==0 and json.loads(legacy[1])['duplicate_key_rows']==11)
    organized=emit(outputs,'figure_map','figure-organize',imgs)
    main=[x for x in organized if x['figure_number']=='1']
    check('figure normalization and semantic conflicts', [x['candidate_version'] for x in main]==['2','2','10']
          and [x['semantic_conflict'] for x in main]==[True,True,False]
          and any(x['figure_type']=='supplementary' for x in organized)
          and any(x['classification_status']=='needs_review' for x in organized))
    atlas=emit(outputs,'atlas_summary','figure-atlas',imgs,outputs/'Atlas.pdf',outputs/'atlas_index.json','--per-page','2')
    pdf=PdfReader(outputs/'Atlas.pdf')
    check('atlas PDF and continued grouping',len(pdf.pages)==atlas['pages']==3 and 'continued' in pdf.pages[1].extract_text())
    inspection=emit(outputs,'image_inspection','image-inspect',src)
    check('image properties and bad decode retained',len(inspection['byte_identical_groups'])==1
          and sum(not x['decode_ok'] for x in inspection['files'])==1
          and any(x['encoding']=='TIFF' and x['frames']==1 for x in inspection['files']))
    code,_,_=invoke('figure-atlas',corrupt,outputs/'bad.pdf',outputs/'bad.json')
    check('bad image leaves no atlas outputs',code==2 and not (outputs/'bad.pdf').exists())
    delta=emit(outputs,'text_diff','compare-text',src/'prior.txt',src/'revised.txt')
    check('legacy diff actual text',any('one duplicate' in line for line in delta['diff']))
    dc=emit(outputs,'docx_diff','compare-docx',src/'prior.docx',src/'revised.docx')
    check('DOCX paragraph and cell change', any(['T1R1C1','22'] in ch['before'] and ['T1R1C1','21'] in ch['after'] for ch in dc['changes']))
    docmd=emit(outputs,'docx_diff_markdown','compare-docx',src/'prior.docx',src/'revised.docx','--markdown',text=True)
    check('DOCX Markdown anchors','T1R1C1' in docmd and 'P1' in docmd)
    handover=emit(outputs,'handover','handover',state,'--artifact',outputs/'data_audit.json',text=True)
    check('missing handover fields explicit','Not provided' in handover and 'data_audit.json' in handover)
    code,out,_=invoke('hash-create',src)
    check('all source hashes unchanged',code==0 and json.loads(out)==before)
    manifest=outputs/'invalid_manifest.json'
    for obj in ([],{'../outside':'0'*64},{'x':'bad'}):
        put(manifest,obj)
        check('reject invalid manifest '+repr(obj)[:35],invoke('hash-check',src,manifest)[0]==2)
    manifest.unlink()
    diff=emit(outputs,'freeze_check','hash-check',src,outputs/'freeze_manifest.json')
    check('no added, missing or changed input files',not any(diff.values()))
    alternate=base/'altered_copy'
    alternate.mkdir()
    (alternate/'visits.csv').write_text('changed',encoding='utf8')
    (alternate/'new.txt').write_text('new',encoding='utf8')
    changed=emit(outputs,'simulated_freeze_drift','hash-check',alternate,outputs/'freeze_manifest.json')
    check('freeze drift classes',changed['added']==['new.txt'] and changed['changed']==['visits.csv'] and 'state.json' in changed['missing'])
    malformed=base/'malformed.csv'
    malformed.write_text('a,a\n1,2\n',encoding='utf8')
    check('malformed duplicate header',invoke('data-audit',malformed)[0]==2)
    malformed.write_text('a,b\n1,2,3\n',encoding='utf8')
    check('malformed CSV shape',invoke('data-audit',malformed)[0]==2)
    code,out,_=invoke('--help')
    check('CLI help',code==0 and all(x in out for x in ('inventory','image-inspect','compare-docx','handover')))
    link=base/'linked'
    try:
        if os.name=='nt':
            import _winapi
            _winapi.CreateJunction(str(src),str(link))
        else:
            link.symlink_to(src,target_is_directory=True)
    except (OSError,AttributeError):
        results.append(('link ancestor fixture unavailable','SKIPPED'))
    else:
        check('link or junction ancestor rejected',invoke('inventory',link/'figures')[0]==2)
        if os.name=='nt':
            link.rmdir()
        else:
            link.unlink()


if __name__=='__main__':
    if len(sys.argv)>1:
        execute(Path(sys.argv[1]))
    else:
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            execute(Path(tmp))
    for name,status in results:
        print(f'{status} {name}')
    print('COUNTS',json.dumps({k:sum(s==k for _,s in results) for k in ('PASS','FAIL','SKIPPED')}))
    raise SystemExit(any(s=='FAIL' for _,s in results))
