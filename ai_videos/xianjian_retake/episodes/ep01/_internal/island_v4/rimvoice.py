from islandadr import *
import re
C=I/'rim/finish';G=C/'guests';G.mkdir(parents=True,exist_ok=True)
lines=rd(I/'angles/native/edit.json')['subtitles']
def status():
 f=G/'catalog.json'
 if not f.exists():save(f,invoke('GET /v1/models',dict(purpose='第一集两位随从各锁一条声线，一人一次整场录制'),lambda:mc.request('GET','/v1/models',timeout=30)))
 v=rd(f)
 print([(x['id'],x['available']) for x in v['models'] if 'audio'in x['id']or 'tts'in x['id']or 'voice'in x['id']],v['default_voice_model'])
for k in ['C4','C5']:
 m=rd(E/f'audio/preview/doorstep_v1/_internal/{k}-asset.json')
 print(k,m['source'],(R/m['source']).is_file(),flush=True)
if __name__=='__main__':status()
