from pathlib import Path
import os,sys,json
w=Path(__file__).resolve().parent
root=w.parents[5]
os.chdir(root)
sys.path.insert(0,str(root))
sys.path.insert(0,str(w))
ep=w.parents[1]
d=w.parents[3]
p=ep/'previews'
chars=next(d.glob('2_*/characters'))
from tools.internal_archive import InternalArchive

# 已结束的批次按原路径读取。损坏的回执必须报错，以免按缺失任务重提。
def recorded(path):return InternalArchive.exists(path,strict=True)
def read(path):return json.loads(InternalArchive.read_text(path,encoding='utf-8-sig'))
def save(path,a):InternalArchive.write_text(path,json.dumps(a,ensure_ascii=False,indent=1))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
if __name__=='__main__':
 client=MediaClient()
 a=RequestLog(w).invoke("media_generation_service","GET /v1/models",{},lambda:client.request('GET','/v1/models'))
 save(w/'catalog.json',a)
 print(a.keys(),[(m['id'],m.get('available'))for m in a['models'] if 'seedance' in m['id'] or 'voice' in m['id'] or 'asr' in m['id'] or m['id']==a.get('default_voice_model')])
 print(str(next((i for i in a['models']if i['id']==a.get('default_voice_model')),{}))[:520])
