from pathlib import Path
import sys,json,base64,hashlib,subprocess as sp,copy
w=Path(__file__).resolve().parent.relative_to(Path.cwd());d=w.parents[2];a=d/'_internal/input_completion';q=d/'previews/local_ep03_s8_continuous110';old=d/'previews/local_ep03_s8_five104c'
sys.path.insert(0,str(Path.cwd()))
def read(f):return json.loads(f.read_bytes())
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
def sha(f):return hashlib.file_digest(open(f,'rb'),'sha256').hexdigest()
p=d/'previews/ep03_s8_board108';b=read(p/'preview.json');z=read(old/'audio_preview.json');reg=read(d.parents[1]/'_internal/asset_registry.json');db={x['id']:x for x in reg['assets']}
import shutil
src=w.parent/'s8_five104/r3'
rows=read(src/'design.json')['ep03_s8'][:3]
for j,r in enumerate(rows):
 r.update(title=['读碑采果草','双像桥前受阻','水边循声'][j],detail=['李逍遥读碑，摘一枚果子，俯身采止血草。','双像夹道，李逍遥触到屏障，退回桥外，侧耳听水。','沿树桩上的蓝衫和白花簪移向涟漪，木瓢倾水，止于水声。'][j],place=['桃林石径','双像桥口','桃林水边'][j],close=False,speakers=['李逍遥'] if j==0 else [],subtitle='仙灵洞天？' if j==0 else '')
 if j:r.update(props=[]);r.pop('tablet',None);r.pop('letters',None)
rows[0]["actors"][0]["face"]="前方偏右"
rows[0].update(cx=-1.59,dist=4.85,lens=38,eye=1.18)
rows[1].update(source=db['asset_0d3a4dca6daf44f6']['path'],anchors=['左侧石像','右侧石像'],cx=0,dist=5.4,eye=1.22,lens=30)
rows[1]['actors'][0].update(x=-.4,y=0,face='前方偏右')
rows[2].update(actors=[],cx=1.32,eye=1.46,lens=49,dist=4.8)
(w/'layouts/ep03_s8/projection.json').unlink(missing_ok=True)
save(w/'design.json',dict(ep03_s8=rows))
for f in ['layout.py','frame.js']:shutil.copy(src/f,w/f)
(w/'refs.py').write_text(Path(__file__).read_text('utf-8-sig').split('import shutil')[0]+'from playwright.sync_api import sync_playwright\nrows='+ (src.parent/'refs3.py').read_text('utf-8-sig').split("w=w/'r3'\nrows=")[1].replace('tile=3x2','tile=3x1'),'utf8')
print(b['chapters'],reg['environments']['willow']['simulation']);print([(f['slot'],f.get('role')) for f in z['seedance']['groups'][1]['inputs']]);print(z['seedance']['groups'][0]['space'])

