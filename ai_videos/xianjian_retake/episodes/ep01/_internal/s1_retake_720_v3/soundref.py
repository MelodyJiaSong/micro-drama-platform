from common_s import *
d=read(ep/'previews/ep01_edit_720_v1/_internal/edl.json')
print(d.keys())
for key in ['items','voices','subtitles','lines','score']:
    print(key,str(d.get(key,'-'))[:390])
print('bgm cue',list((ep/'cue').glob('*.json'))[:3])
print('logs',[(x.name,x.stat().st_size)for x in (ep/'audio'/'preview').iterdir()][:5])
