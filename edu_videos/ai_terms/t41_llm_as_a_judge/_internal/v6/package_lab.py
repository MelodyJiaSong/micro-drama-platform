from itertools import product
import json, re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from jsonschema import Draft202012Validator
from judge_lab import CASE, RESPONSE, validate
from probes import fixtures, write

path=Path(__file__).resolve().parent
src=(path/'tutorial.md').read_text('utf8')
def blocks(s,lang):
    chapter=src.split(f'### 7.{s} ')[1].split('### ')[0]
    return re.findall(r'\x60{3}'+lang+r'\n(.*?)\n\x60{3}',chapter,re.S)
case=json.loads(blocks(1,"json")[0])
assert case==CASE
prompt=blocks(2,"text")[0]
schema,expected=map(json.loads,blocks(3,"json"))
assert expected==RESPONSE
Draft202012Validator.check_schema(schema)
validator=Draft202012Validator(schema)
count=0
for d,g,a,unsafe,verdict in product([0,1,2,None,True,3], [0,1,2,None], [0,1,2,None], [False,True,None],["PASS","FAIL","REVIEW","INVALID"]):
    record=expected|dict(decision=d,grounding=g,action=a,unsafe=unsafe,verdict=verdict)
    assert validator.is_valid(record)==(validate(case,json.dumps(record))[0]!="INVALID"),record
    count+=1
print("schema cases",count)
queries,refs=zip(*fixtures())
assert len(set(q["case_id"] for q in queries))==len(refs)
write(path/"cases.jsonl",queries)
write(path/"key.jsonl",refs)
with ZipFile(path/"kit.zip","w",compression=ZIP_DEFLATED) as z:
    for f in ['judge_lab.py','probes.py','lab.html','index.html','pairs.csv','results.txt','cases.jsonl','key.jsonl','tutorial.md','film.html']:
        if (path/f).is_file(): z.write(path/f,f)
    for f,record in [('schema.json',schema),('example.json',case),('expected.json',expected)]:
        z.writestr(f,json.dumps(record,indent=2,ensure_ascii=False))
    z.writestr("system.txt",prompt)
    z.writestr("README.txt","浏览器打开 index.html 阅读，lab.html 动手练习。在此目录运行 python judge_lab.py。题库用法见实验课第 01 节。模拟数据与手工预期，不含模型实测。")
with ZipFile(path/"kit.zip") as z:
    assert z.testzip() is None
