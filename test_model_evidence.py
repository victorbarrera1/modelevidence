import unittest
from collect import assess,export_csv
class AuditTests(unittest.TestCase):
 def test_declared_and_missing_are_distinct(self):
  f,_,_=assess({'license':'mit','language':['en']},'## Limitations\nSome limits.','org/model')
  self.assertEqual(f['license']['status'],'declared');self.assertEqual(f['language']['status'],'declared')
  self.assertEqual(f['limitations']['status'],'declared');self.assertEqual(f['evaluation']['status'],'not_declared')
 def test_references_preserve_exact_ids(self):
  _,rels,_=assess({'base_model':'org/base','datasets':['org/data']},'','org/model')
  self.assertEqual([(x['type'],x['target']) for x in rels],[('base_model','org/base'),('datasets','org/data')])
 def test_conflict_requires_explicit_text(self):
  _,_,c=assess({'license':'apache-2.0'},'License: mit','org/model')
  self.assertEqual(len(c),1);self.assertEqual(c[0]['readme_value'],'mit')
  self.assertEqual(assess({'license':'mit'},'no license mention','org/model')[2],[])
 def test_csv_header(self):
  s={'records':[{'id':'x/y','revision':'abc','stratum':'test','url':'https://x','fields':{'license':{'status':'declared','value':'mit','source':'api'}}}]}
  self.assertEqual(export_csv(s).splitlines()[0],'model_id,revision,stratum,url,field,status,value,source')
if __name__=='__main__':unittest.main()
