"""Conform the source mix and existing production effects to the new edit. No new voices or generated audio."""
from cut import *
from scipy.ndimage import maximum_filter1d,uniform_filter1d
ledger=[]
def decode(f):
 return np.frombuffer(ff('-i',f,'-map','0:a:0','-ar',rate,'-ac',2,'-f','f32le','-'),np.float32).reshape(-1,2)
bus=np.zeros((total*spf,2),np.float32)
def layer(k,a,b,i,db=0,fi=.08,fo=.12):
 a,b=round(a*spf),round(b*spf)
 src=mix if k=='v8' else raw[k]
 j=round(i*rate)
 data=decode(src)[j:j+b-a].copy()
 assert len(data)==b-a
 data*=10**(db/20)
 for v,s in [(data,fi),(data[::-1],fo)]:
  n=round(s*rate)
  if n:v[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
 bus[a:b]+=data
 ledger.append(dict(path=rel(src),hash=sha(src),src=j,start=a,end=b,gain_db=db,fade_s=[fi,fo]))
# Reverse cut across the wind. The cloud passage is longer by 38 frames.
layer('v8',0,enemy+8,0,fi=0,fo=.53)
layer('g2',enemy-8,enemy+49,8.43,db=-4.2,fi=.36,fo=.50)
layer('v8',enemy+30,bend+10,(enemy+30-38)/24,fi=.47,fo=.41)
# Two natural transients already in the rushes. No repeated dialogue.
layer('g1',attack-3,attack+30,5.56,db=-6,fi=.085,fo=.5)
layer('g2',bend-5,hit+1,13.7,db=-1.3,fi=.24,fo=.18)
layer('v8',hit-11,hit,(700-11)/24,db=-4.7,fi=.24,fo=.04)
layer('g3',hit,hit+42,0,db=-2.8,fi=.002,fo=.50)
layer('v8',hit+31,total,(hit+31-shift)/24,fi=.38,fo=0)
peak=maximum_filter1d(np.max(np.abs(bus[:wake*spf]),axis=1),size=3501)
bus[:wake*spf]*=uniform_filter1d(np.minimum(1.,.755/np.maximum(1e-8,peak)),size=2701)[:,None]
assert np.isfinite(bus).all()
assert np.array_equal(bus[wake*spf:],decode(mix)[855*spf:])
tmp=cache/'temp.f32';bus.tofile(tmp)
ff('-f','f32le','-ar',rate,'-ac',2,'-i',tmp,'-c:a','pcm_s24le',cache/'mix.wav')
tmp.unlink()
save(cache/'mix.json',dict(rate=rate,edits=ledger,dialogue_offset=shift/24,game_and_score=read(old/'edit/mix.json')['tracks']))
(cache/'zh.srt').write_text(''.join(f'{i+1}\n{timecode(a)} --> {timecode(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(subs)),encoding='utf8',newline='\n')
ff('-i',cache/'v.mp4','-i',cache/'mix.wav','-i',cache/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',cache/'s1_v4.mp4')
print('video',sha(cache/'s1_v4.mp4'),total/24)
