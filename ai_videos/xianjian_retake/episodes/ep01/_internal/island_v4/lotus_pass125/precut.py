from core import *
from concurrent.futures import ThreadPoolExecutor
L=H.parent/'lotus_take115/edit35'
folder=H/'conform'
d=read(folder/'plan.json');assert not d['submitted']
retained=[x for x in d['edit']if x['action']=='retain_pending_join_check']
def cmd(args):
 return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','3',*args])
def digest(source,start,end):
 frames=cmd(['-i',str(source),'-filter:v',f'trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS','-an','-f','hash','-'])
 return frames.decode().strip()
def render(x):
 a,b=x['sourceStart'],x['sourceEndExclusive']
 p=folder/(x['id']+'.mkv')
 source=L/'picture.mp4'
 cmd(['-i',str(source),'-i',str(L/'native.wav'),'-map','0:v','-map','1:a','-vf',f'trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS','-af',f'atrim=start_sample={a*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS','-c:v','ffv1','-level','3','-threads','3','-c:a','pcm_f32le','-y',str(p)])
 base=digest(source,a,b)
 assert base==digest(p,0,b-a)==digest(L/'cut.mp4',a,b),x['id']
 audio=cmd(['-i',str(p),'-vn','-f','f32le','-'])
 assert len(audio)==(b-a)*2000*2*4
 assert audio==cmd(['-i',str(L/'native.wav'),'-af',f'atrim=start_sample={a*2000}:end_sample={b*2000}','-f','f32le','-'])
 return dict(id=x['id'],timelineStart=x['inFrame'],timelineEnd=x['outExclusive'],start=a,end=b,frameCount=b-a,path=p.as_posix(),sha=sha(p),decoded=base,pcmSamples=len(audio)//8)
with ThreadPoolExecutor(max_workers=2)as pool:cuts=list(pool.map(render,retained))
write(folder/'precut.json',dict(manifest=sha(folder/'plan.json'),native=sha(L/'native.wav'),picture=sha(L/'picture.mp4'),files=cuts))
print(len(cuts),'cuts,',sum(x['frameCount']for x in cuts),'frames. Exact video and PCM match.')

