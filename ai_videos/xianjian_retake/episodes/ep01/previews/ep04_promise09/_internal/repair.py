from base import *
import sys,concurrent.futures
sys.path.insert(0,str(Path.cwd()))
from tools.media_audio import run_manifest
def repair(k):
 old=json.loads((e/f'_internal/arc10_v4/speech/{k}/ticket.json').read_text('utf8'))
 folder=w/'dialogue'/k;folder.mkdir(parents=True,exist_ok=True)
 p=folder/'line.json'
 prompt=old['prompt'].split('「')[0]+'请完整说清末字，语速稍快，最后保留一秒安静的呼吸。只读这句：「'+old['prompt'].split('「')[1]
 save(p,dict(generation=dict(options=old['options']),items=[dict(id=k,text=prompt)]))
 run_manifest(p,[])
with concurrent.futures.ThreadPoolExecutor(2) as pool:list(pool.map(repair,['050_4','051_5']))
