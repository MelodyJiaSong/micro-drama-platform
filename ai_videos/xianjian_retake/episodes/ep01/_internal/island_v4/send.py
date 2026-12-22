import sys
from scout import I
sys.path.insert(0,str(I.parent/'market_review/recut'))
from river11 import *
import shoot3 as shoot
auth=read(I/'listen.json')['authorization']
battle='act' in sys.argv
run11=I/('battle' if battle else 'drama')
keys=read(run11/'keys.json')
assert len(keys)==(14 if battle else 24)
def package(verify=False):
 c=ProductionChecklist();pre=read(run11/'cold.json');v=pre['report']
 assert v['conclusion'].lstrip('*').startswith('通过') and v['source']==sha(root/v['evidence'])
 proof=read(root/v['evidence'])
 assert hashlib.sha256(proof['question'].encode()).hexdigest()[:12]==pre['brief']
 for f,h in proof['refs'].items():assert h==sha(root/f)
 problems=shot_take.filming_checks(ep,keys);assert not problems,problems
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 materials=[run11/'cold.json',run11/'timeline.json',I/'models.json',root/v['evidence'],ep/'story.json',ep/'filming.json',pp,reg,run11/'keys.json',I/'index.json',I/'direction.py',*[root/f for f in pre['images']]]
 packs={}
 for k in keys:
  p=pack6(k);m=read(p/'manifest.json');job,sd=shot_take.shot_info(ep,k)
  assert p.parent==sd and sha(p/'manifest.json')==pre['packs'][k] and shot_pack.state(p,job)=='ok' and not reference_use.inspect_pack(root,ep,p,m)
  assert (p/'prompt.txt').read_text('utf8').strip()==shot_pack.filled(job['text'],job['refs']).strip()
  for x in m['refs']:
   assert sha(p/x['file'])==sha(root/x['src'])==x['sha256'] and x['sha256'] not in read(reg)['review']
   assert x['kind']in ('image','audio','video')
   materials.extend([root/x['src'],p/x['upload']])
  materials.extend([p/'manifest.json',p/'prompt.txt'])
  packs[k]=dict(manifest=pre['packs'][k],duration=job['duration'],uploads=[sha(p/r['upload'])for r in m['refs']],prompt=m['prompt_sha256'])
  print(k,job['duration'],len(m['refs']),'ok',flush=True)
 assert all(p.is_file()for p in materials)
 if verify:return
 listen=read(I/'listen.json')
 assert listen['approved']and listen['reply'].strip() and listen['authorization']==auth
 pg=root/listen['source'];au=root/read(pg)['audio']
 assert pg.parent.name =='ep03_arc_v4' and listen['sheet']==sha(pg) and listen['audio']==sha(au)
 materials.extend([pg,au,I/'listen.json'])
 save(run11/'scope.json',dict(authorization=auth,review=sha(run11/'cold.json'),only='第三集 S32至S37 动作段落，按用户要求不传白模。另含前次明确失败或未提交的七组镜头。' if battle else '第三集 S23至S31和S38至S43，24组，720p，16:9。',packs=packs,primary=keys))
 materials.append(run11/'scope.json')
 for p in (drama/'production_checklist.json',drama/'production_checklist.md'):back6(run11,p)
 if battle:
  materials.extend([I/'motion/decision.json',I/'round.py',I/'recover3.json'])
  assert all(x['kind']!='video'for k in keys for x in read(pack6(k)/'manifest.json')['refs'])
 c.bind(drama,list(dict.fromkeys(map(rel,materials))))
 def mark(k,why,files,by='Codex · EP03 仙灵岛'):
  c.complete(drama,k,[rel(f)for f in files],by,why)
 ev=[run11/'cold.json',root/v['evidence']]
 mark('vision','逍遥第一次不得不独自做决定，观众跟随他从束手无策到冒险求药。',[drama/'README.md',*ev])
 mark('story','上集奔入客栈，接病床、问路、求渡、闯阵、求丹与相约。',ev)
 mark('dialogue','沿用有声第四版。六次破阵的画面提示只用于剪辑，不让人物念出来。',[pg,I/'listen.json',*ev])
 mark('audience','独立审查本批拍摄提示、参考图及前后剧情。',ev,'独立 Codex '+v['thread'])
 mark('truth','红果衔接上市集，锤与药各有来历。门口黑丸与丹室紫金丹分开绑定。',[run11/'scope.json',reg])
 mark('filming','锁定人物相望方向、登船后去向、宫门空间与药物交接。',[run11/'timeline.json',*ev])
 mark('assets','定妆、声音、净景、独立道具分别核对。本轮按用户要求不传白模，审片图不随包。',[I/'index.json',run11/'scope.json',*ev])
 mark('audio','用户已听过并认可第三集有声预览第四版。',[I/'listen.json',pg,au],'用户听审记录')
 mark('release','按本批清单逐组生成一次，仅第三集。',[run11/'scope.json',*ev])
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',run11/'ready.json')
if __name__=='__main__':
 if 'submit' not in sys.argv:package(True);sys.exit()
 if not (run11/'ready.json').exists():package()
 assert sha(run11/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=run11;shoot.groups=keys;shoot.pack=pack6;shoot.auth=auth;shoot.scope=read(run11/'scope.json')
 for k in keys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 shoot.main(keys)
