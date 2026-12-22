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
from tools.edu_video import Topic, voice_config

def batch(task):
    lang,index=task
    base=Topic(topic,lang).lines_dir
    spec=json.loads((base/'gen.json').read_text('utf8'))
    already=json.loads((base/'reused.json').read_text('utf8'))
    pool=[i for i in spec['items'] if i['id'] not in already]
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
            if lang=='zh' and ln.id=='l01' and '--opening-card' in sys.argv and not (base/'l01_s1.wav').exists():
                print('l01 opening card only (voice task pending)')
                continue
            assert receipts.get(ln.id+'_s1.json').get('text')==ln.say,ln.id

if __name__=='__main__':
    if sys.argv[1]=='prepare':
        from tools.character_dialogue import CharacterDialogueReview
        from tools.hotspot_review_gate import HotspotReviewGate
        HotspotReviewGate().check(topic,'pre_audio')
        CharacterDialogueReview(topic).require_pass()
        for lang in ('zh','en'):
            t=Topic(topic,lang)
            base=t.lines_dir
            voice=voice_config(t)
            old=topic/'_internal/v1/audio'/('' if lang=='zh' else lang)/'lines'
            previous,current=LineRecords(old),LineRecords(base)
            entries=[]
            reused=[]
            for seg in t.segments():
                for line in seg.lines:
                    entries.append(dict(id=line.id,text=line.say,seeds=[1]))
                    key=line.id+'_s1.json'
                    rec=previous.get(key)
                    if rec.get('text')!=line.say or rec.get('voice_id')!=voice['voice_id']:
                        continue
                    src=old/rec['audio']
                    assert hashlib.sha256(src.read_bytes()).hexdigest()==rec['sha256']
                    shutil.copy2(src,base/src.name)
                    current.put(key,rec)
                    reused.append(line.id)
            spec={'voice':{'voice_id':voice['voice_id']},'items':entries}
            if voice.get('generation'):spec['generation']=voice['generation']
            (base/'gen.json').write_text(json.dumps(spec,ensure_ascii=False,indent=1),encoding='utf8')
            (base/'reused.json').write_text(json.dumps(reused),encoding='utf8')
            (base/'takes.json').write_text('{}',encoding='utf8')
            print(lang,'reused',reused)
    elif sys.argv[1]=='generate':
        with ThreadPoolExecutor(max_workers=6) as jobs:
            list(jobs.map(batch,[(lang,i) for i in range(3) for lang in ('zh','en')]))
    else:
        collect(sys.argv[2])
