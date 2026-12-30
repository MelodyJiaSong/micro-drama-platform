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
from tools.production_checklist import ProductionChecklist,STATE,PAGE
from tools import seedance_audit
owner=d.parents[1].resolve();c=ProductionChecklist()
final=d/'previews/local_ep03_s8_five104c/audio_preview.json';listen=d/'previews/ep03_listen104';src=read(final)
check=seedance_audit.audit_scene(Path.cwd(),d.resolve(),'ep03_s8')
assert all(x['status']=='passed' for x in check['validation'])
doc=w/'pregen104.json'
notes={
'vision':'EP03 S8 桃林里限定五镜。跟随李逍遥上岸识路、遇阻和循声，暂不让观众先看到水声来源。',
'story':'石路接岸后读字辨路，探掌受阻，水响后转向。以视线接下一场蓝衫，固定刻石位置，未加入观音台或座铭。',
'dialogue':'中文仅 ST2 仙灵洞天？确认地名时尾音轻扬。0.35–2.18 秒的念字动作和话音同步，余镜闭口。',
'audience':'独立观众 Codex five_review 审看 104c 五镜。能理解上岸后想确认地点和能否深入，掌心受阻后转向声源，期待看见林中事物。静态叙事无阻断。需在成片核查四字可读、被挡回的受力和声源区分。',
'truth':'仙灵岛岸边桃林，与游戏走位记录 G038 的桥口受阻为同一事件。前置到辨字后是本批改编，未声称原游戏逐帧镜序。',
'filming':'104c 独立静态复看已核实五镜位置图及提示词。S7 收尾取水阵 140 第 90.94 秒奔向石岸，ST1 收步。ST2 人左碑右，右前侧近景，手不挡字。ST3 掌心受阻后缩肘，ST4 右手由胸前落下，画右水声引动视线，ST5 承接眼神再转肩。S9 起始规划为临水树桩蓝衫。成片接点仍待实拍后核对。',
'assets':'五镜李逍遥整卡 X48B-01；仅 ST2 引用配套声样。桃林晨光石径和刻石位置已核对，反向与侧向粗模只作空间验证。六项机检通过。'}
save(doc,dict(scope='EP03 S8 ST1–ST5',inputs=sha(final),notes=notes,validation=check['validation'],shots=[dict(id=g['id'],prompt=g['promptSha256'],refs=[r['sha256'] for r in g['inputs']],action=g['promptSpec']['shots'][0]['beats'])for g in src['seedance']['groups']],audio='待用户听审',release='未放行'))
backup=w/'before';previous=c.load(owner)
if not final.as_posix() in previous['inputs']:
 assert any('ep01_hall085/' in name for name in previous['inputs'])
 for file in (STATE,PAGE):
  assert not (backup/(file+'.bak')).exists()
  (backup/(file+'.bak')).write_bytes((owner/file).read_bytes())
 c.bind(owner,[x.as_posix() for x in [final,Path(src['audio']),listen/'listen.wav',w/'listen-source.json',w/'r3/layouts/ep03_s8/layout.blend',d/'_internal/scene_shots/local/ep03_s8.json',doc,*[Path(g['promptPath']) for g in src['seedance']['groups']]]])
 print('bound',flush=True)
for item,note in notes.items():
 if c.load(owner)['items'][item]['status']=='complete':continue
 assert final.as_posix() in c.load(owner)['inputs']
 c.complete(owner,item,[doc.as_posix(),final.as_posix()],'Codex · 依据独立观众反馈' if item=='audience' else 'Codex',note)
 print(item,flush=True)

