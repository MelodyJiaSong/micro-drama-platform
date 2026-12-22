from cut15 import *
y=base();cur=sf.read(prior/'dialogue.wav',dtype='float32',stop=start*2000)[0]
for x in y['chapters']:
 t=x['t'];nx=next((j['t']for j in original['chapters']if j['t']>t),start/24);sub=cur[round(t*48000):round(nx*48000)]
 print(x['id'],loud(sub),rms(sub))
print('first',sha(prior/'town_raw.mp4')[:10],start)
for name,s in [('wood',3),('aunt',2)]:
 path=read(b/'mix.json')['tracks'][s]['file'];part=dec(path,158 if s==3 else 181.85,61 if s==3 else 23)
 sf.write(out/(name+'.wav'),part,48000)
print('done')
