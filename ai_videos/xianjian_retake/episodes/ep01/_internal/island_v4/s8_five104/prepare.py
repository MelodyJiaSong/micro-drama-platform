from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_five104';old=d/'previews/local_ep03_s8'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
q.mkdir(exist_ok=True)
z=read(old/'audio_preview.json')
assert sha(old/'audio_preview.json')=='b691ee82e95d77754c9e0dae6e00af6ff83ab65f5670078cdb04623fae35fc26'
rows=read(a/'layouts/s38/projection.json')
new=copy.deepcopy(rows[2]);new.update(cx=-.57,eye=1.26,lens=49,dist=4.14,title='伸手试路',detail='李逍遥试探前路，掌心被无形屏障挡住，收手稳住。')
rows.insert(2,new)
for j,r in enumerate(rows,1):
 r['actors'][0]['x']=-2.0
 r.update(source=r['source'].replace('peach2','peach1'),cx=-2+[.28,.36,-.33,.13,-.05][j-1],id=f'st{j}',key=f's8_st{j}',num=j,anchors=['岸边桃树','临水树桩'])
save(w/'design.json',dict(ep03_s8=rows))
(w/'layout.py').write_text((a/'layout.py').read_text('utf-8-sig'),'utf8')
print(z['seedance']['groups'][0]['inputs'][0]);print(z['items'][1]);print(str(read(d/'audio_preview.json'))[:280])



