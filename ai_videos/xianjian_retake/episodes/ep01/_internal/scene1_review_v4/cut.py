"""S1 candidate. All intervals use 24fps, lower bound inclusive. No generation calls."""
import sys, json, hashlib, subprocess, os, shutil, math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
here=Path(__file__).resolve().parent
ep=here.parents[1]; show=ep.parents[1]; repo=show.parents[1]
old=ep/'_internal/s1_retake_720_v3'
release=ep/'previews/s1_chase_v4'
pkg=release/'_internal'
cache=here/'work'; cache.mkdir(exist_ok=True)
art=here/'art'
def read(f):return json.loads(f.read_bytes().decode('utf-8-sig'))
def save(f,d):
 f.parent.mkdir(parents=True,exist_ok=True)
 tmp=f.with_suffix('.v4_tmp');tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n');tmp.replace(f)
def rel(p):return p.relative_to(repo).as_posix()
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def call(args):
 return subprocess.check_output([str(k) for k in args],cwd=repo)
def ff(*a):return call(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads',3,'-filter_threads',3,'-y',*a])
def probe(f):return json.loads(call(['ffprobe','-v','error','-show_streams','-of','json',f]))['streams']
ed=read(old/'edit/edl.json')
v8=old/'edit/picture.mp4';mix=old/'edit/mix.wav'
raw={k:repo/v['file'] for k,v in ed['sources'].items()}
raw['g3']=repo/read(old/'ledger/ep1_s1_g3.json')['path']
inputs=dict(v8=v8,**raw,**{key:art/(key+'.png') for key in ('pursuer','look','escape','blindbend','skid','rise')})
fps=24; rate=48000; spf=2000
cue=[]; edl=[]
def now():return edl[-1]['out'] if edl else 0
def segment(key,i,end,why,effects=None):
 start=now()
 edl.append(dict(source=key,src=i,stop=end,at=start,out=start+end-i,why=why,effects=effects or 'null'))
 return start
def panel(k,n,zoom,x,y,why):
 # Editorial framing of a still insert. No deformation of the character.
 z0,z1=zoom
 vf=("scale=3072:1728:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709,crop=3072:1728,format=yuv444p,"
     f"zoompan=z='{z0}+({z1}-{z0})*on/{n-1}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d={n}:s=1280x720:fps=24")
 return segment(k,0,n,why,vf)
def point(no,frame,title,note,still=False):
 cue.append(dict(shot='st'+str(no),t=round(frame/24,5),title='S1 · st'+str(no)+' · '+title,detail=note,chapter='s1',flag='pending',note=note,kind='board' if still else 'edit'))
segment('v8',0,467,'保留林中抬腕、踏剑和云海第一次展开。')
for m in ed['marks'][:3]:cue.append(dict(m,kind='edit',note=m['detail']))
enemy=panel('pursuer',50,(1.01,1.128),.62,.32,'鬼婆从云下掀起长袖，紫气直取背心。')
point(26,enemy,'背后有风','紫袖破云，鬼婆出手。',True)
turn=panel('look',30,(1.01,1.074),.42,.36,'接反打，得意的表情消失，眼神找来路。')
point(27,turn,'回头','逍遥回望，紫光已到眼前。',True)
attack=panel('escape',54,(1.0,1.106),.49,.48,'把追兵、山壁及唯一缺口放在同一幅里。')
point(28,attack,'封路','紫光在山壁上炸开，逍遥向洞口压低了剑尖。',True)
dive=segment('v8',563,688,'从山口外接入洞内逆风。')
point(29,dive,'钻进山腹','他从洞口穿过，外面的光迅速缩成一点。')
bend=panel('blindbend',17,(1.015,1.32),.495,.61,'剑尖视点。裂隙迎面放大。')
point(30,bend,'前面是石壁','剑来不及转，岩缝迎面撞来。',True)
segment('v8',688,700,'回眼睛半秒，在接触前读出失措。')
hit=segment('g3',0,12,'只保留接触点和火星，避免提前看到人已离剑。','crop=658:370:561:241,scale=1280:720:flags=lanczos,eq=brightness=0.008')
point(31,hit,'剑尖咬住岩缝','一点火星，剑身震颤后猛地刹住。')
off=panel('skid',22,(1.075,1.008),.55,.48,'靴底与剑之间露出空隙，人物继续前冲。')
point(32,off,'脚下落空','剑停了，双脚被甩向前。',True)
drop=segment('v8',705,855,'人摔到下方的石台，探手去够悬在上方的剑。')
point(25,drop,'差一寸','指尖够不到红柄，追来的紫袖遮住他的视线。')
wake=segment('v8',855,1249,'紫袖接床边手、铲声与梦话；跌下床，怪床脚。')
shift=wake-855
assert shift==84
wide=segment('g4',429,456,'他从木屑间抬头。左边靠着木剑，右边婶婶仍握铁锅铲。','eq=saturation=0.94:brightness=0.012:contrast=1.015,colorbalance=rm=-0.006:bm=0.009')
lift=panel('rise',17,(2.21,2.12),.306,.645,'撑床沿的手和膝盖受力，给起身一个支点。')
straight=segment('g5',49,82,'切到逍遥压低的脑袋，跟着他抬身。只留起身，画面不带入画左的拾剑素材。',"crop=672:378:'467+116*max(0,1-n/13)':'max(0,40-3.2*n)',scale=1280:720:flags=lanczos,eq=saturation=0.915:brightness=0.003:contrast=1.006,colorbalance=rm=-0.007:bm=0.009")
glance=segment('g5',106,127,'接新的双人机位，先交代站位，再顺婶婶的视线找木剑。','crop=776:436:252:0,scale=1280:720:flags=lanczos,eq=saturation=0.915:brightness=0.003:contrast=1.006,colorbalance=rm=-0.007:bm=0.009')
wood=segment('v8',1844,1873,'顺视线落到柜边的木剑上。','crop=880:495:0:48,scale=1280:720:flags=lanczos')
dust=segment('v8',1376,2896,'掸肩后回到两人对答；再次看到原位木剑，最后他推回木楔，拿起白巾。')
assert dust==1376+shift
for m in ed['marks'][4:]:
 a=dict(m);a['t']=round(a['t']+shift/24,5)
 if a['shot']=='st7':
  point(7,wide,'那你倒是修啊','他仰脸找借口。木剑靠在床头，婶婶右手的锅铲还垂着。')
  point(33,lift,'撑床起身','他一手按床沿，一手撑膝，讪讪地爬起来。',True)
  point(35,straight,'站直身子','逍遥撑起身子，抬头看向婶婶。')
  point(36,glance,'一个眼神','婶婶往柜边看了一眼。')
  point(34,wood,'只会削木剑','木屑旁边是他最用心做的木剑，斜靠在柜边。')
 else:cue.append(dict(a,kind='edit',note=a['detail']))
total=now()
assert total==2980
subs=[[round(a+shift/24,3),round(b+shift/24,3),s] for a,b,s in ed['subs']]
def timecode(x):
 s,ms=divmod(round(1000*x),1000);m,s=divmod(s,60)
 return f'00:{m:02}:{s:02},{ms:03}'
def cut(item):
 f=inputs[item['source']]; n=item['stop']-item['src']
 fid=hashlib.sha256((sha(f)+str(item)+'709').encode()).hexdigest()[:12]
 out=cache/f"{item['at']:04}_{fid}.mp4"
 if not out.exists():
  tmp=out.with_suffix('.part.mp4')
  seek=['-ss',f"{item['src']/24:.7f}"] if item['src'] else []
  ff(*seek,'-i',f,'-an','-sn','-vf',item['effects']+',setsar=1,format=yuv420p','-frames:v',n,'-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf',16,'-preset','veryfast','-threads',3,'-r',24,'-video_track_timescale',24000,'-g',48,'-bf',0,tmp)
  tmp.replace(out)
 info=probe(out)[0]
 assert int(info['nb_frames'])==n and info['width']==1280 and info['height']==720,(item,info['nb_frames'])
 print(f"verified {item['at']} {item['source']} {n}",flush=True);return out
def picture():
 with ThreadPoolExecutor(3) as ex:files=list(ex.map(cut,edl))
 (cache/'edits.txt').write_text(''.join("file '"+f.name+"'\n" for f in files),encoding='ascii')
 ff('-f','concat','-safe',0,'-i',cache/'edits.txt','-c','copy',cache/'v.mp4')
 assert int(probe(cache/'v.mp4')[0]['nb_frames'])==total
if __name__=='__main__':picture()
