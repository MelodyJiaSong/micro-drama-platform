from common_s import *
s=read(ep/'previews/ep01_seedance_720_v1/_internal/edl.json')['score']
for f in [s['dream']['path'],s['music'][0]['file'],s['music'][1]['file']]:
 print(f,probe(root/f)['streams'])
print('s1 subtitle:',[(x['t'],x['end'],x['text']) for x in read(ep/'previews/ep01_blocking_v3_s1/audio_preview.json')['cues']][:13])
print([(x['shot'],round(x['t'],1),round(x['end'],2))for x in read(ep/'previews/ep01_blocking_v3_s1/audio_preview.json')['items']])
print('historic cut',[a for a in read(drama/'2_世界观人设/_internal/review_navigation.json')['sceneCuts']][:2])
