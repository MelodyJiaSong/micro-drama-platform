"""Run disjoint batches of already reviewed lines. Keep each worker's receipts separate."""
from pathlib import Path
import sys
import json
import hashlib
import shutil
from concurrent.futures import ThreadPoolExecutor

topic=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(topic.parents[2]))
from tools.media_audio import LineRecords, run_manifest
from tools.edu_video import Topic

def batch(task):
    lang,index=task
    base=Topic(topic,lang).lines_dir
    spec=json.loads((base/'gen.json').read_text('utf8'))
    pool=[i for i in spec['items'] if i['id'] not in ('l04','l13','l24')]
    spec['items']=pool[index::3]
    manifest=base/'batches'/str(index)/'gen.json'
    manifest.parent.mkdir(parents=True,exist_ok=True)
    if manifest.exists():
        previous=json.loads(manifest.read_text('utf8'))
        previous.pop('retry_by_line',None)
        if previous!=spec:
            raise ValueError(manifest)
    else:
        manifest.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf8')
    run_manifest(manifest,[])

def collect(lang):
    base=Topic(topic,lang).lines_dir
    receipts=LineRecords(base)
    for folder in sorted((base/'batches').glob('*')):
        lines=LineRecords(folder)
        for name,record in lines.records.items():
            src=folder/record['audio']
            dst=base/src.name
            if dst.exists() and dst.read_bytes()!=src.read_bytes():
                raise ValueError(dst)
            assert hashlib.sha256(src.read_bytes()).hexdigest()==record['sha256']
            if not dst.exists():
                shutil.copy2(src,dst)
            receipts.put(name,record)
    for s in Topic(topic,lang).segments():
        for ln in s.lines:
            assert receipts.get(ln.id+'_s1.json').get('text')==ln.say,ln.id

if __name__=='__main__':
    if sys.argv[1]=='generate':
        with ThreadPoolExecutor(max_workers=6) as jobs:
            list(jobs.map(batch,[(lang,i) for i in range(3) for lang in ('zh','en')]))
    else:
        collect(sys.argv[2])
