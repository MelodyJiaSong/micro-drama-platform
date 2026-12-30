from core import *
from PIL import ImageDraw
J=Path('.audit/adhoc_agents/2026-12-25/lotus124views')
J.mkdir(exist_ok=True)
groups=read(H/'metadata.json')['seedance']['groups']
def run(q):
 if (J/(q+'.txt')).exists():return
 files=sorted(J.glob('pair*.jpg'))if q=='views' else []
 launch=['codex.cmd','exec']
 if q!='views':
  tid=json.loads((J/'views.jsonl').read_text('utf8').splitlines()[0])['thread_id'];launch+=['resume',tid]
 else:launch+=['-s','read-only']
 cmd=launch+['--json','-o',str(J/(q+'.txt'))]
 for file in files:cmd+=['-i',str(file)]
 prompt=(J/(q+'.prompt')).read_text('utf8')
 with (J/(q+'.jsonl')).open('wb')as f,(J/(q+'.err')).open('wb')as e:
  p=subprocess.run(cmd+['-'],input=prompt.encode(),stdout=f,stderr=e,timeout=240)
 print(p.returncode,(J/(q+'.err')).read_text('utf8')[-135:])
if 'next'not in sys.argv:
 for i in range(8):
  montage=Image.new('RGB',(1472,1090),'#142131')
  for k,g in enumerate(groups[i*10:i*10+10]):
   x=(k%2)*736;y=k//2*218
   ImageDraw.Draw(montage).text((x+4,y+2),g['id'])
   for c,f in enumerate([next(a for a in g['inputs']if a['role'].startswith('场景主图')),g['inputs'][0]]):
    assert sha(Path(f['path']))==f['sha256']
    montage.paste(Image.open(f['path']).convert('RGB').resize((360,202)),(x+c*363,y+15))
  montage.save(J/f'pair{i}.jpg',quality=93)
 (J/'views.prompt').write_text('你是独立场景连续性审图人。只看这8张拼图，不使用工具或查文件。共80组，每个编号左图是固定环境的无人主图，排除可变物。右图是相应镜头的实际位置图，可能是特写、异角或空镜，蓝色是人，绿色/铜褐是叶子。仅据可见证据，简短说明各段人物与支撑、站在哪边、道具与固定物的关系。哪些组明显矛盾、画面遮挡、可能误读或无法定位？请分开指出，不能臆测。用中文按分组写，约700字。','utf8')
 run('views')
else:
 rows=read(F/'calibration.json')['shots']
 prompt='仅复审本轮有表演描述更新的M010、M011、M078、M079四镜。以实际声音时间为准，跨叶和读碑的台词分别在M011和M079。同一组机位图和场地，按当前最新文字复查。另已移除M047的石像定妆图。区分当下定格和动作过程。现在核对实际提示词与工程坐标。所有机位同一工程，主图是同工程固定物的干净全景，按区域选取，人物及活动物状态由本机位位置图和提示词负责。对照前一轮，指出有确凿冲突或有歧义的镜头，无证据时请说明，精炼中文。只看以下资料和上一轮的图，不用工具。每行是组号、主图名、相机、人物坐标、动作。\\n'
 for g,m in zip(groups,rows):
  prompt+=' '.join([g['id'],g['space']['master']['view'],str(m['eye']),str(m['view']['p']),g['shots'][0]['text']])+'\n'
 (J/'match3.prompt').write_text(prompt,'utf8')
 run('match3')

