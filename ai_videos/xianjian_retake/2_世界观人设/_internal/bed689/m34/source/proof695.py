"""Bind empty insert photos to their exact receipts, the used edit and the two temporary cameras."""
from pathlib import Path
from PIL import Image
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar
from tools.service_request import RequestLog
p=Path(__file__).resolve().parent
d=p.parents[2]
root=Path.cwd()
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def ref(q):return dict(path=q.resolve().relative_to(root).as_posix(),sha256=sha(q))
def load(p):return json.loads(p.read_bytes())
def receipt(path,expected):
 events=ar.photo_events(RequestLog(path.resolve()).path)
 rows=[(i,j['request']['request']) for i,j in events.items()
       if Path(j.get('request',{}).get('target',''))==path.resolve()
       and j.get('result',{}).get('response',{}).get('returncode')==0]
 assert len(rows)==1
 tag,row=rows[0]
 assert [Path(f['path'])for f in row['references']]==[a.resolve()for a in expected]
 with Image.open(path)as im:w,h=im.size
 assert w>=1280 and h>=720
 ar.check_photo_receipt(path,'接戏近景',sha(path),tag,w,h,[sha(a)for a in expected])
 return dict(file=ref(path),requestId=tag,width=w,height=h,refs=[ref(a)for a in expected])
if __name__=='__main__':
 m=p/sys.argv[1];dossier=m/'inspection/insert_yuhang';film=p/'film';photos=p/'photos'
 plate=photos/'hatch1/closed.png';opened=photos/'hatch1/open.png';shut=photos/'hatch2/closed.png'
 refs=[receipt(plate,[film/'hatch_2752.png',p/load(m/'selection.json')['bed'][0]]),
       receipt(opened,[plate,film/'hatch_2820.png',film/'hatch_3008.png']),
       receipt(shut,[opened])]
 shots=d/'episodes/ep01/_internal/scene_shots/local/ep01_s1.json'
 table=load(shots)
 filmmeta=load(film/'hatch.json')
 assert table['sha']==filmmeta['source']['sha256']
 cut=[dict(id=q['id'],start=q['start'],end=q['end'])for q in table['shots'][41:46]]
 files={name:ref(p/q.replace('%',m.name))for name,q in [["接戏近景 · 合板","%/inspection/insert_yuhang/cut.jpg"],["接戏近景 · 开板","%/inspection/insert_yuhang/cut_open.jpg"],["游戏同向 · 合板","%/inspection/insert_yuhang/story.jpg"],["游戏同向 · 开板","%/inspection/insert_yuhang/story_open.jpg"],["写实空镜 · 合板","photos/hatch2/closed.png"],["写实空镜 · 开板","photos/hatch1/open.png"],["实机 · 触发前","game/hatch695/00.png"],["实机 · 开启","game/hatch695/03.png"],["实机 · 人物退开","game/hatch695/20.png"]]}
 report=dict(rays=ref(dossier/'rays.json'),edit=ref(shots),shots=cut,photos=refs,
    trace=ref(p/'game/hatch695/walk.json'),alignment=ref(film/'hatch.json'),details=files)
 path=m/'yuhang_insert.json'
 data=(json.dumps(report,indent=2,ensure_ascii=False)+'\n').encode('utf8')
 if path.exists():assert path.read_bytes()==data
 else:path.write_bytes(data)
 print('INSERT',sha(path),cut)

