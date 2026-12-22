from pathlib import Path
import json,sys,subprocess,hashlib,os,re,shutil,time,uuid
from datetime import datetime
work=Path(__file__).resolve().parent
ep=work.parents[1]
lastcut=ep/'_internal/s1_x48_final'
drama=ep.parents[1]
root=drama.parents[1]
sys.path.insert(0,str(root))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.production_checklist import ProductionChecklist
from tools import shot_pack,shot_take
def stamp():return datetime.now().isoformat(timespec='seconds')
def read(f):return json.loads(Path(f).read_text(encoding='utf-8-sig'))
def save(f,obj):
    p=Path(f);p.parent.mkdir(parents=True,exist_ok=True)
    temp=p.with_suffix('.tmp.'+uuid.uuid4().hex)
    temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    temp.replace(p)
def rel(f):return Path(f).relative_to(root).as_posix()
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def invoke(op,params,fn):return RequestLog(ep).invoke("media-generation",op,params,fn)
def run(args,cwd=root):subprocess.run([str(k) for k in args],cwd=cwd,check=True)
origin=ep/'_internal/ep01_720_review'
old=origin/'release_720'
v3=ep/'_internal/blocking_v3'
prev=ep/'previews/ep01_blocking_v3'
scene=ep/'scenes/s1'
s1list=read(ep/'prompts.json')['content']['scenes'][0]
groups=[x['id'] for x in s1list['groups']]
def pack(key):
    assert re.fullmatch(r'ep1_s1_(g|st)\d+',key)
    return scene/('groups' if '_g' in key else 'shots')/key.split('_')[-1]/'资料包'
auth="就按你推荐来，然后重新生成scene1，踩上剑节奏稍微快一点，真实大气的仙侠，增加背后的妖怪攻击。"
def probe(f):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,duration,nb_frames','-of','json',str(f)]))

