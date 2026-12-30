"""Repair editable spatial pointers and group shots by their current environment.
Historical takes, plates, sources, alternate editions and approval records stay unchanged.
"""
from pathlib import Path
import sys,json,copy,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'episodes/ep01/_internal/input_completion'))
from base import *
from tools import asset_registry as ar, scene_assets as sa
R=Path(__file__).resolve().parent.relative_to(root)
f=ep/'_internal/scene_shots';idx=f/'series.json';data=read(idx)
rows={r['part']+'_'+r['id']:r for r in data['scenes']}
regguard=sha(regpath);writes={};original={};frozen={};owners=[];diff=[];seen=0;repaired=0;changed_refs=0
assert data['numbering']=='local-v1'
def observe(p,obj):
 assert read(p)==obj
 original[p]=copy.deepcopy(obj);frozen[p]=sha(p)
observe(idx,data);observe(sel,doc)
def encode_board(obj):
 return (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def sha_obj(obj):
 return hashlib.sha256(encode_board(obj)).hexdigest()
byshot={}
def aim(key,nums,card,note):
 for n in nums:byshot[(key,'st'+str(n))]=card,note
aim('ep04_s5',[1],'path','G048 take002 岛上石径。第二镜到岸边。')
aim('ep04_s6',[2,3],'bay','G049 take002 岸上见船。按本剧切到船上归航和水上远景，海况须按本镜调整。')
aim('ep05_s8',[1,2],'hill','G060 line001 与 take002，问路在两侧土崖间的坡下。')
aim('ep05_s9',[1,2],'lane','G061 line001 与 take002，小虎在巷口相谈。瓜果铺出现在绕行后。')
aim('ep05_s10',[1],'farm','分镜改在丁家门外，田埂能拍到宅门。G062 take002 原互动在屋内。')
aim('ep05_s11',[2],'hall','G063 take003 在堂内，第一镜留在客栈正门。')
aim('ep06_s2',[1,2],'hall','G068 take001，二人在堂内，第三镜才到码头。')
aim('ep06_s2',[4],'bay','G068 take006 原画面为船身和水面。')
aim('ep06_s7',range(8,15),'tomb','G073 take005，前七镜仍在殿中，从新坟白花起切到墓地。')
aim('ep07_s1',[1,2],'path','本剧改编为岛上林径，G074 take002 至 take007 已经离开墓园。')
aim('ep07_s1',[3],'landing','本镜从仙灵岛水岸遥望归船。')
aim('ep07_s2',[1],'inn','从正门拍跨进客栈。G075 take004 已在大堂。')
aim('ep07_s2',range(2,6),'hall','G075 take004 大堂对峙，当前镜头不含港口。')
aim('ep09_s13',[1,2],'su','剧版将 G108 的开头改到苏州街巷，第三镜才在店内设宴。')
aim('ep10_s6',[4],'map120','G115 take006 与本镜正厅相符。前三镜在擂台。')
for key,sc in scenes.items():
 if key not in rows:continue
 path=f/sc['sheet'];sheet=read(path);assert sha(path)==sc['sha256']
 refs=sa.board_references(sheet)
 if not refs and not any(k==key for k,_ in byshot):continue
 board=sheet['variants'][0];assert board['id']=='board' and not sheet['takes']and not board['reviewed']and not board['adopted']and len(sheet['variants'])==1
 if refs:
  assert len(refs)==len(sc['shots'])
  assert all(set(g)=={'image','shots','name'}for g in board['backgrounds'])
  seen+=len(refs)
  for sid,ref in refs.items():
   matches=[g for g in board['backgrounds']if sid in g['shots']]
   if len(matches)!=1 or matches[0]['image']!=ref['path']:repaired+=1
 old_unit=sc['stage'];last=None;cuts={}
 for q,pick in zip(board['shots'],sc['shots'],strict=True):
  sid=pick['id'];assert sid==q['id'] and not q.get('used')
  old_unit=sc.get('cuts',{}).get(sid,old_unit)
  use=pick['environment'];card=use['home'];inst=old_unit['instance']
  if (key,sid)in byshot:
   replace,note=byshot[(key,sid)]
   assert not use.get('production')
   owners.append(dict(key=key+'_'+sid,first=card,selected=replace,reason=note,plate=use['plate'],source=use.get('source'),master=use['master']))
   card=replace;inst=reg['environments'][card]['instance']
  home=reg['environments'][card];state=home if home['instance']==inst else home['variants'][inst]
  binding=dict(instance=inst,blender=state['blender'])
  if binding!=last:
   if not last:sc['stage']=binding
   else:cuts[sid]=binding
   last=binding
  use.update(home=card,master=state['master'])
  if refs:
   new=assets[state['master']['id']]['path']
   if refs[sid]['path']!=new:
    changed_refs+=1
    diff.append(dict(key=key+'_'+sid,old=refs[sid]['path'],new=new))
    refs[sid].update(name=state['title'],path=new)
 if sc.get('cuts',{})!=cuts:sc['cuts']=cuts
 if refs:board['backgrounds']=sa.board_backgrounds(refs)
 if sheet!=read(path):
  observe(path,read(path))
  sheet['revision']=sa.sheet_revision(sheet);rows[key]['revision']=sheet['revision']
  sc['sha256']=sha_obj(sheet);writes[path]=sheet
print('corrected summary links',repaired,'of',seen,'master substitutions',changed_refs,'new owners',len(owners),'sheets',len(writes))
assert len(owners)==len(byshot)
for key,sc in scenes.items():
 path=f/sc['sheet'];sheet=writes.get(path)or read(path)
 if key in rows:assert rows[key]['revision']==sheet['revision']==sa.sheet_revision(sheet),key
 assert sc['sha256']==(sha_obj(sheet)if path in writes else sha(path))
 assert len(sc['shots'])==len(sheet.get("variants",[sheet])[0]['shots'])
regobj=ar.Registry.model_validate(reg);cat=ar.SpatialCatalog.model_validate(read(d/ar.SPACES))
regobj._spatial=cat;regobj._space_ids=cat.validate_assets(regobj);obj=sa.EpisodeAssets.model_validate(doc)
for key,sc in obj.scenes.items():
 for shot in sc.shots:sa.shot_space(regobj,sc,shot)
report=dict(owners=owners,updated=diff,changedSheets=[a.name for a in writes],staleRows=repaired,boardRefs=seen)
if '--apply'in sys.argv:
 backup=R/'before_board_alignment'
 assert owners
 backup.mkdir(parents=True,exist_ok=True);(backup/'.gitignore').write_text('*\n','utf8')
 for k,v in original.items():
  assert sha(k)==frozen[k]
  if not (backup/k.name).exists():shutil.copyfile(k,backup/k.name)
  assert sha(backup/k.name)==frozen[k]
 save(R/'m9/board_alignment.json',report)
 assert sha(regpath)==regguard and all(sha(p)==h for p,h in frozen.items())
 writes[idx]=data;writes[sel]=doc
 done=[]
 try:
  for path,value in writes.items():
   assert sha(path)==frozen[path]
   if path in (sel,idx):save(path,value)
   else:
    temp=path.with_suffix('.board-alignment-tmp')
    temp.write_bytes(encode_board(value));temp.replace(path)
   done.append(path)
  for key,sc in obj.scenes.items():sa.check_sheet(ep,key,sc)
  sa.check_coverage(ep,obj)
 except Exception:
  for path in done:
   if read(path)==writes[path] and sha(backup/path.name)==frozen[path]:shutil.copyfile(backup/path.name,path)
  raise
 print("Aligned",len(done),"files.")
