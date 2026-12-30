from pathlib import Path
import sys
root=Path.cwd()
sys.path.insert(0,str(root))
sys.path.insert(0,str(root/'ai_videos/xianjian_retake/episodes/ep01/_internal/input_completion'))
from base import read,sha,save,d,regpath
from tools.asset_registry import Registry,verify_file
from PIL import Image
here=Path(__file__).resolve().parent.relative_to(root)
original=sha(regpath)
data=read(regpath)
subject='bg66'
key='bg66_shuiyue_environment_v2'
src=d/'0_research/game_capture/_internal/_internal/palace_survey_v2/altar'
evidence=[(1,'入口 · 朱红长毯止于门内'),(4,'供台 · 横毯、双垫与铜炉'),(7,'侧廊 · 方石座与木匣'),(24,'纵深 · 两段红毯之间的空地')]
def image(file,id,slot,title):
 with Image.open(file) as pic:
  print(id,pic.size)
  pic.verify()
 return dict(id=id,version='02' if slot=='plate' else '01',subject=subject,category='背景',variant='environment',kind='image',title=title,slot=slot,status='candidate' if slot=='plate' else 'source',path=file.as_posix(),sha256=sha(file),sources=[])
refs=[image(src/f'view{i:03}.png','bg66_survey_'+str(i),'source','游戏实机 · '+title) for i,title in evidence]
master=image(here/'master.png',key,'plate','仙灵岛 · 水月宫前殿')
master['sources']=[{k:v[k] for k in ('id','version','sha256')} for v in refs]
table={a['id']:a for a in data['assets']}
for a in [master,*refs]:
 if a['id'] in table:assert table[a['id']]==a
 else:data['assets'].append(a)
reg=Registry.model_validate(data)
for a in reg.assets:
 if a.subject==subject:verify_file(root,a)
assert sha(regpath)==original
if 'write' in sys.argv:save(regpath,data)
