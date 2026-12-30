#!/usr/bin/env python3
"""Collect pinned public HF metadata and model cards. Never fetches weights or executes remote code."""
import json, urllib.request, urllib.error, datetime, re, csv, io
from pathlib import Path

ROOT=Path(__file__).parent
EVIDENCE_FIELDS=('license','language','intended_use','limitations','training_data','evaluation','base_model','datasets')
MANIFEST=ROOT/'preregistration.json'
OUT=ROOT/'data'/'snapshot.json'
UA='ModelEvidence/0.1 (metadata-only audit)'

def get_json(url):
    req=urllib.request.Request(url,headers={'User-Agent':UA})
    with urllib.request.urlopen(req,timeout=25) as r: return json.load(r)
def get_text(url):
    req=urllib.request.Request(url,headers={'User-Agent':UA})
    with urllib.request.urlopen(req,timeout=25) as r: return r.read().decode('utf-8','replace')
def status_for(value):
    if value in (None,'',[],{}): return 'not_declared'
    if isinstance(value,str) and value.strip().lower() in {'n/a','na','not applicable','not_applicable'}: return 'not_applicable'
    return 'declared'
def assess(card, readme, mid):
    readme=readme or ''
    lower=readme.lower()
    fields={}
    def record(key,value,source): fields[key]={'status':status_for(value),'value':value if value not in (None,'',[],{}) else None,'source':source}
    license_=card.get('license')
    record('license',license_,'api.cardData.license')
    for key in ('language','base_model','datasets','pipeline_tag','library_name','tags'):
        record(key,card.get(key),'api')
    sections={'intended_use':r'(?im)^#{1,4}\s*(?:intended use|uses|model description|how to use)\b',
      'limitations':r'(?im)^#{1,4}\s*(?:limitations|risks|bias|ethical considerations)\b',
      'training_data':r'(?im)^#{1,4}\s*(?:training data|data|datasets)\b',
      'evaluation':r'(?im)^#{1,4}\s*(?:evaluation|results|metrics|benchmarks)\b'}
    for key,pattern in sections.items():
        match=re.search(pattern,readme)
        record(key,match.group(0).lstrip('# ').strip() if match else None,'README.md@pinned-revision')
    # Relationships are emitted only when exact identifiers are explicitly present in API card data.
    relations=[]
    for kind in ('base_model','datasets'):
        val=card.get(kind)
        for target in (val if isinstance(val,list) else ([val] if isinstance(val,str) else [])):
            if target.strip(): relations.append({'source':mid,'target':target.strip(),'type':kind,'evidence':'api.cardData.'+kind})
    # A cross-source disagreement is reported only for explicit license values, with no legal interpretation.
    conflicts=[]
    for match in re.finditer(r'(?i)\blicense\s*[:=]\s*([A-Za-z0-9.+-]+)',readme):
        textval=match.group(1)
        if license_ and textval.lower()!=str(license_).lower():
            conflicts.append({'field':'license','api_value':license_,'readme_value':textval,'evidence':'API cardData vs explicit README text','interpretation':'Verifiable textual disagreement only; no legal interpretation.'})
    return fields,relations,conflicts

def collect(manifest_path=MANIFEST,out_path=OUT):
    manifest=json.loads(Path(manifest_path).read_text()); records=[]
    for pinned in manifest['models']:
        mid=pinned['id']; rev=pinned['revision']
        detail=get_json(f'https://huggingface.co/api/models/{mid}/revision/{rev}')
        if detail.get('sha')!=rev: raise ValueError(f'revision mismatch for {mid}')
        try: readme=get_text(f'https://huggingface.co/{mid}/resolve/{rev}/README.md?download=true')
        except urllib.error.HTTPError as e:
            readme=''
            if e.code not in (404,): raise
        fields,relations,conflicts=assess(detail.get('cardData') or {},readme,mid)
        # Supplement API identifiers and selected factual metadata; keep source lineage explicit.
        for key in ('id','sha','pipeline_tag','library_name','tags','downloads','likes','lastModified','gated'):
            if key in detail: fields[key]={'status':'declared','value':detail[key],'source':'api@'+rev}
        records.append({'id':mid,'revision':rev,'stratum':pinned['stratum'],'url':f'https://huggingface.co/{mid}/tree/{rev}','fields':fields,'relations':relations,'conflicts':conflicts,'readme_bytes':len(readme.encode()),'collection_status':'ok'})
    snap={'schema_version':'1.0','manifest':manifest,'collected_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':records,'method_note':'Metadata and README only. No weight files downloaded; no remote code executed. Missing fields are unknown, not evidence of insecurity. License values are reported verbatim without legal interpretation.'}
    Path(out_path).parent.mkdir(parents=True,exist_ok=True); Path(out_path).write_text(json.dumps(snap,indent=2,ensure_ascii=False)+'\n'); return snap

def load_snapshot(path=OUT): return json.loads(Path(path).read_text())
def export_csv(snap):
    f=io.StringIO(); w=csv.writer(f); w.writerow(['model_id','revision','stratum','url','field','status','value','source'])
    for r in snap['records']:
        for k,v in r['fields'].items(): w.writerow([r['id'],r['revision'],r['stratum'],r['url'],k,v['status'],json.dumps(v['value'],ensure_ascii=False) if isinstance(v['value'],(dict,list)) else v['value'],v['source']])
    return f.getvalue()
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--manifest',default=str(MANIFEST));p.add_argument('--out',default=str(OUT)); a=p.parse_args()
 s=collect(a.manifest,a.out); print(f"Collected {len(s['records'])} models -> {a.out}")
