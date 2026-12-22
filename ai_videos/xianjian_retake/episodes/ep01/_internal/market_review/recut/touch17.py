from research16 import *
from pathlib import Path
base16=out;out=rd/'touch17';out.mkdir(exist_ok=True)
master16=base16/'all.mp4';cut16=read(base16/'edit.json');record16=read(base16/'verified_all.json')
pieces=read(base16/'picture.json')['cuts'];src16=cut16['clips']
# First transition frame belongs to the incoming beat. At 24 fps all ramps
# are shorter than a second, and every dialogue frame stays at its source time.
ramps=[
 (4,456,13,0,'sun','s7_st10','出门的晨光接到镇子上空的薄雾。'),
 (9,1052,9,0,'linen','s13_st1','秀兰的手离开竹匾，院门边传来香兰的招呼。'),
 (14,1690,10,2,'lane','s8_st2','水声先到，逆光的石路逐渐让出井边的两位妇人。'),
 (30,3582,0,13,'water','s14_st2','船桨划过水面，鱼摊的空篓浮现在岸边。'),
 (38,5215,5,6,'quay','s22_st1','码头逐渐远去，逍遥沿河岸回城。')]
def plan():
 assert sha(master16)==record16['sha'];o=copy.deepcopy(cut16)
 for j,at,pre,tail,style,key,note in ramps:
  assert sum(k['frames']for k in pieces[:j+1])==at
  idx=next(i for i,v in enumerate(o['items'])if v['shot']==key)
  it=o['items'][idx];assert round(it['t']*24)==at
  it.update(t=(at-pre)/24,detail=note,note=note)
  o['bridges'].append(dict(style=style,at=at,incoming=key,first=at-pre,stop=at+tail,description=note))
 for k,z in enumerate(o['items']):
  t=o['items'][k+1]['t'] if k+1<len(o['items'])else o['frames']/24
  z.update(end=t,badge='%.2f 秒'%(t-z['t']))
 for c in o['chapters']:c['t']=next(z['t']for z in o['items']if z['chapter']==c['id'])
 assert o['cues']==cut16['cues']and o['audio']==cut16['audio']
 check(o);save(out/'edit.json',o);return o
def build(pair):
 j,at,pre,tail,style,key,note=pair
 x,y=pieces[j:j+2];n=x['frames'];m=y['frames'];length=pre+tail
 files=[Path(z['src']) for z in [x,y]]
 assert [sha(f)for f in files]==[x['sha'],y['sha']]
 clip_index=j if j<28 else j+2
 z,w=src16[clip_index:clip_index+2];assert z['at']+n==w['at']==at
 if tail:
  a,b=z['frames'];files[0]=part(dict(z,frames=[a,b+tail],count=n+tail))
 if pre and style!='sun':
  a,b=w['frames'];assert a>=pre
  files[1]=part(dict(w,frames=[a-pre,b],count=m+pre))
 # Only the landscape is interpolated to provide the overlap at the door.
 v='[0:v]settb=1/24,setpts=N,format=yuv444p[a];[1:v]'
 if style=='sun':
  v+=f"settb=1/24000,setpts=PTS*{m+pre-1}/{m-1},tpad=stop_mode=clone:stop_duration=0.13,framerate=fps=24:interp_start=0:interp_end=255:flags=0,trim=end_frame={m+pre},"
 v+='settb=1/24,setpts=N,format=yuv444p[b];'
 # Curved handoff, with a restrained lift in existing highlights in the sunlight.
 t='(P*P*(3-2*P))'
 expr=f'A*{t}+B*(1-{t})'
 if style in ('sun','lane','water'):
  boost={'sun':24,'lane':13,'water':10}[style]
  expr+=f'+if(eq(PLANE,0),{boost}*4*P*(1-P)*clip((max(A,B)-52)/140,0,1),0)'
 v+=f"[a][b]xfade=transition=custom:expr='{expr}':duration={length/24:.9f}:offset={(n-pre)/24:.9f},format=yuv420p[v]"
 file=out/(style+'.mp4')
 ff('-threads',2,'-i',files[0],'-threads',2,'-i',files[1],'-filter_complex_threads',3,'-filter_complex',v,'-map','[v]','-an','-c:v','libx264','-crf',13,'-preset','veryfast','-threads',3,'-g',24,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-video_track_timescale',24000,file)
 got=int(probe(file)[0]['nb_frames']);assert got==n+m,(style,n+m,got)
 print(style,got,flush=True)
 return dict(src=rel(file),sha=sha(file),frames=got,handles=[dict(file=rel(f.resolve()),sha=sha(f))for f in files],fx=v)
def render(o):
 with ThreadPoolExecutor(3)as pool:changes=list(pool.map(build,ramps))
 media=copy.deepcopy(pieces)
 for r,z in reversed(list(zip(ramps,changes))):media[r[0]:r[0]+2]=[z]
 assert sum(z['frames']for z in media)==5680
 txt=out/'all.txt';txt.write_text(''.join("file '%s'\nduration %.9f\n"%(Path(z['src']).resolve().as_posix(),z['frames']/24)for z in media),'utf8')
 f=out/'all_raw.mp4'
 ff('-f','concat','-safe',0,'-i',txt,'-map','0:v','-an','-c','copy','-video_track_timescale',24000,f)
 assert int(probe(f)[0]['nb_frames'])==o['frames'];save(out/'picture.json',dict(edl=sha(out/'edit.json'),all=sha(f),parent=sha(base16/'picture.json'),cuts=media))
def shots():
 pts=[]
 for _,at,pre,tail,name,_,_ in ramps:
  left=at-pre;right=at+tail;pts.extend([(p,name+str(p))for p in [left-3,left+1,left+(pre+tail)//3,left+(pre+tail)*2//3,right-1,right+3]])
 sheet('ramp17',take(out/'all_raw.mp4',[x for x,_ in pts]),pts,6,210)
if __name__=='__main__':render(plan());shots()
