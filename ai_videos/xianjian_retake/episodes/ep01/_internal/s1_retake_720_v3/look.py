from common_s import *
base=ep/'previews/ep01_seedance_720_v1/_internal'
doc=read(base/'edl.json')
print(doc.keys())
print(str(doc.get('score',''))[:1227])
print(str(read(base/'effects.json'))[:510])
print('asr file',list(read(ep/'_internal/g001_soundtrack_asr.json')))
print('nav',[(x['id'],x['title']) for x in read(drama/'2_世界观人设/_internal/continuity.json')['sceneCuts']][:7])
print([x.name for x in (ep/'audio/music').iterdir()])
