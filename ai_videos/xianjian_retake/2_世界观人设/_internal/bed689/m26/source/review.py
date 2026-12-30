import json,os,sys,subprocess as sp,shutil,tempfile,hashlib,datetime
from pathlib import Path
root=Path.cwd().resolve()
sys.path.insert(0,str(root))
from tools import review_runtime
w=Path(__file__).resolve().parent
d=w.parents[2];ep=d/'episodes/ep01'
def load(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rev=sys.argv[1];source=w/rev
audit=root/'.audit/adhoc_agents/2026-12-28/room689/spawns'/rev
audit.mkdir(exist_ok=False,parents=True)
manifest={}
with tempfile.TemporaryDirectory(prefix='pal_spatial_review_') as t:
 t=Path(t)
 def put(src,dest):
  dest=t/dest;dest.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(src,dest)
  manifest[str(dest.relative_to(t))]=sha(dest)
 p=root/'Pal98/_capture'
 for f in (p/'run').iterdir():
  if f.suffix.lower() in ['.mkf','.msg'] or f.name.lower()=='word.dat':put(f,'game/run/'+f.name)
 put(p/'pal_rec.exe','game/pal_rec.exe')
 g=d/'0_research/game_capture/_internal/G001/r01/raw'
 for name in ['inputs.txt','1.rpg']:put(g/name,'game/start/'+name)
 text=(w/'walk.py').read_text('utf-8-sig').split("if __name__")[0]
 text=text.replace("p=Path('Pal98/_capture').resolve()","p=w/'game'").replace("g=w.parents[2]/'0_research/game_capture/_internal/G001/r01/raw'","g=p/'start'").replace("out=w/'game'/name","out=w/'own'/name")
 (t/'play.py').write_text(text+"""
if __name__=='__main__':
 import sys
 mode=sys.argv[1]
 if mode=='boot':
  inp=(g/'inputs.txt').read_text().splitlines()
  run('boot',['\\\\n'.join(inp[:26]),*inp[26:-2]],0)
 else:run(mode,sys.argv[2:])
""".replace("'\\\\n'","'\\n'"),'utf8')
 put(ep/'_internal/input_completion/film689.jpg','video.jpg')
 if rev.startswith('baseline'):
  reg=load(d/'_internal/asset_registry.json');assets={a['id']:a for a in reg['assets']}
  for k,v in reg['environments']['bed']['views'].items():put(root/assets[v['id']]['path'],'photos/'+k+'.png')
  put(ep/'_internal/input_completion/bed_view_check.png','room/blender.png')
  b=reg['buildings']['yuhang']
  data=load(root/assets[b['layout']['id']]['path'])['bed']
  (t/'layout.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')
 else:
  for f in (source/'bundle').rglob('*'):
   if f.is_file():put(f,str(f.relative_to(source/'bundle')))
 prompt="""你是唯一的独立 Codex 空间验收审稿人，当前是单独隔离的审稿会话，不是创作会话。任务：主动证伪余杭客栈李逍遥卧室场景，判定该候选能否交给用户看。不接受作者自评。使用中文。
工作区仅为本轮审稿副本。只读候选文件，不访问外部/父级目录，不更改源文件，不查看其他会话，不用网络，不启动其他代理。允许用本工作目录的 play.py 运行本地原游戏 PAL98 副本，生成本轮自己的游戏截帧。必须自己操作游戏；既有游戏录像不算。运行 python play.py boot 从开场进卧房；再自行规划至少两条不同路线，从门口存档执行 python play.py 你自定的英文路线名 222 33 222 等，数字为连续方向键，0左下、1左上、2右上、3右下。每个参数是一次连续移动，空出门口再转向。运行会写 own/路线名/下的编号PNG原帧和walk.json，查看自己的帧，遇障碍时换路线。不要生成新图或视频。请务必用 view_image 真正阅读自己的游戏帧和所有候选图片，video.jpg 是之前试剪的抽帧，只用于质感、光线、剧情连续性。room 是当前建模的检查图。photos 如果存在是另一套多角度照片，分别与游戏和视频相互比对。如果缺少其中一组则限定结论范围，不能用一组推定另一组。核对空间比例、门窗/床/墙/柜/书案/暗板等位置和数量、材质光色、动作通路、跨角度自洽、穿插悬浮。明确原作可证事实与戏剧改编的区别。反向寻找矛盾并给出可复验帧号。只对本轮材料出具 PASS/FAIL 及分项结论和具体改法，有实质不符即 FAIL，不要凭空宣称与原作尺寸相同。未能独立操作游戏必须标明未审并说明错误。直接输出审查报告，不另写脚本或报告，500至1000字。"""
 cmd=[review_runtime.executable('codex'),'--no-daemon','exec','--ignore-user-config','--skip-git-repo-check','--ephemeral','--sandbox','workspace-write','--json','-C',str(t),'-o',str(t/'final.md'),'-']
 (audit/'prompt.md').write_text(prompt,'utf8')
 (audit/'request.json').write_text(json.dumps(dict(runtime='codex',created=datetime.datetime.now().isoformat(),inputs=manifest,argv=cmd),ensure_ascii=False,indent=2),'utf8')
 print('audit',audit,flush=True)
 try:
  with (audit/'events.jsonl').open('wb') as out,(audit/'stderr.txt').open('wb') as err:
   result=sp.run(cmd,cwd=t,input=prompt.encode('utf8'),stdout=out,stderr=err,timeout=1500)
 finally:
  if (t/'own').is_dir():shutil.copytree(t/'own',audit/'own')
  if (t/'final.md').is_file():shutil.copyfile(t/'final.md',audit/'output.md')
 print(result.returncode,(audit/'stderr.txt').read_text('utf8',errors='replace')[-350:])
 print('walks',len(list((audit/'own').glob('*/walk.json'))))
 if (audit/'output.md').is_file():print((audit/'output.md').read_text('utf8')[:550])


