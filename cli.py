#!/usr/bin/env python3
"""ModelEvidence command line."""
import argparse,json
from pathlib import Path
from collect import collect,load_snapshot,export_csv,OUT,MANIFEST,EVIDENCE_FIELDS
p=argparse.ArgumentParser(description='Pinned, metadata-only model-card audit')
p.add_argument('command',choices=['collect','export-json','export-csv','summary'])
p.add_argument('--manifest',default=str(MANIFEST));p.add_argument('--input',default=str(OUT));p.add_argument('--output')
a=p.parse_args()
if a.command=='collect':
 s=collect(a.manifest,a.output or str(OUT));print('Collected',len(s['records']),'pinned models')
else:
 s=load_snapshot(a.input)
 if a.command=='summary':
  fields=[r['fields'].get(k,{'status':'not_declared'}) for r in s['records'] for k in EVIDENCE_FIELDS];d=sum(x['status']=='declared' for x in fields)
  print(json.dumps({'models':len(s['records']),'strata':len(set(r['stratum'] for r in s['records'])),'declared':d,'audited_fields':len(fields),'coverage_percent':round(100*d/len(fields),2) if fields else None,'conflicts':sum(len(r.get('conflicts',[])) for r in s['records'])},indent=2))
 else:
  data=json.dumps(s,indent=2,ensure_ascii=False)+'\n' if a.command=='export-json' else export_csv(s)
  if a.output:Path(a.output).write_text(data)
  else:print(data,end='')
