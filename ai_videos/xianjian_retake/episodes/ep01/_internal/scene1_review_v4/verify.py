"""Local checks of this preview edit and its actual decoded material, independent of the common dataset."""
from cut import *
import re,copy,datetime
movie=cache/'s1_v4.mp4'
def validate(plan,marks,lines):
 assert len(marks)==36 and len(set(m['shot'] for m in marks))==36
 times=[round(m['t']*fps) for m in marks]+[total]
 assert times[0]==0 and all(a<b for a,b in zip(times,times[1:]))
 assert plan[0]['at']==0 and plan[-1]['out']==total
 assert all(x['out']==y['at'] for x,y in zip(plan,plan[1:]))
 assert all(x['out']-x['at']==x['stop']-x['src']>0 for x in plan)
 assert len(lines)==45 and all(a<b<=c for (a,b,t),c in zip(lines,[l[0] for l in lines[1:]]+[total/fps]))
 assert lines==[[round(a+3.5,3),round(b+3.5,3),s] for a,b,s in ed['subs']]
 # These ranges belong only to the rejected local take. Not a universal rule about props.
 assert all(x['source']!='st7' and not (x['source']=='v8' and x['src']<1376 and x['stop']>1249) for x in plan)
 assert all(x['source']!='g5' or ((x['src'],x['stop']) in ((49,82),(106,127)) and x['effects'].startswith('crop=')) for x in plan)
 stills={x['at'] for x in plan if inputs[x['source']].suffix=='.png'}
 assert len(stills)==6 and stills=={round(m['t']*fps) for m in marks if m['kind']=='board'}
validate(edl,cue,subs)
rejections=[]
for k in ['误用旧拾剑片段','错一帧','审看图漏标','台词错移','少一项','起身裁切失效']:
 plan,marks,lines=copy.deepcopy((edl,cue,subs))
 if k=='误用旧拾剑片段':plan[-2].update(src=1249,stop=1278)
 if k=='错一帧':plan[2]['at']+=1
 if k=='审看图漏标':marks[3]['kind']='edit'
 if k=='台词错移':lines[30][0]+=.05
 if k=='少一项':marks.pop()
 if k=='起身裁切失效':plan[-4]['effects']='null'
 try:validate(plan,marks,lines)
 except AssertionError:rejections.append(k)
 else:raise ValueError(k)
streams=probe(movie)
v,a,sub=streams
assert [v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'],a['sample_rate'],a['channels'],sub['codec_name']]==[1280,720,'24/1',str(total),'48000',2,'mov_text']
assert all(abs(float(s['duration'])-total/fps)<.005 for s in (v,a))
def srt(s):return s.replace('\r','').strip().splitlines()
assert srt(ff('-i',movie,'-map','0:s:0','-f','srt','-').decode('utf8'))==srt((cache/'zh.srt').read_text(encoding='utf8'))
for name,d in ed['sources'].items():assert sha(raw[name])==d['sha256'],name
assert sha(raw['g3'])==read(old/'ledger/ep1_s1_g3.json')['sha']
for x in read(cache/'mix.json')['edits']:assert sha(repo/x['path'])==x['hash']
for name in ('s1_v4.mp4',):
 log=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-xerror','-threads','4','-filter_threads','3','-i',str(movie),'-map','0:v:0','-map','0:a:0','-vf','blackdetect=d=0.18:pix_th=0.06,freezedetect=n=-50dB:d=0.42','-af','silencedetect=noise=-62dB:d=0.22,ebur128=peak=true:framelog=verbose','-nostats','-f','null','-'],capture_output=True,check=True).stderr.decode('utf8','replace')
 (cache/'qc.log').write_text(log,encoding='utf8')
lufs=float(re.findall(r'I:\s+([-.\d]+) LUFS',log)[-1])
peak=float(re.findall(r'Peak:\s+([-.\d]+) dBFS',log)[-1])
issues=[s for s in log.splitlines() if any(q in s for q in ('black_start','freeze_start','silence_start','non monoton','corrupt'))]
print('loudness',lufs,peak,issues[:5],flush=True)
assert not issues and peak<=-1 and -20<lufs<-14
def pcm(f):return np.frombuffer(ff('-i',f,'-map','0:a:0','-ar',rate,'-ac',2,'-f','f32le','-'),np.float32).reshape(-1,2)
orig=pcm(mix)[spf*855:]
new=pcm(cache/'mix.wav')[spf*wake:]
assert len(new)==len(orig) and np.max(abs(orig-new))<.000001
act=pcm(movie)[:spf*total]
assert len(act)==spf*total
c=np.corrcoef(orig.ravel()[::6],act[spf*wake:].ravel()[::6])[0,1]
assert c>.99,c
def frames(f):
 out=ff('-i',f,'-map','0:v','-fps_mode','passthrough','-an','-sn','-pix_fmt','yuv420p','-f','framemd5','-')
 return [k.split(',')[-1].strip() for k in out.decode().splitlines() if not k.startswith('#')]
expected=frames(cache/'v.mp4')
actual=frames(movie)
reviewed=cache/'reviewed.mp4'
assert sha(reviewed)==read(cache/'audience.json')['sha']
assert len(actual)==total and actual==expected==frames(reviewed)
def track_raw(f):return ff('-i',f,'-map','0:a','-c','copy','-f','adts','-')
assert track_raw(reviewed)==track_raw(movie)

files=[cache/s.split("'")[1] for s in (cache/'edits.txt').read_text().splitlines()]
assert len(files)==len(edl)
def segment_check(pair):
 f,it=pair
 sig=hashlib.sha256((sha(inputs[it['source']])+str(it)+'709').encode()).hexdigest()[:12]
 assert f.stem.endswith(sig)
 assert frames(f)==actual[it['at']:it['out']],it
with ThreadPoolExecutor(3) as ex:list(ex.map(segment_check,zip(files,edl)))
metadata=call(['ffprobe','-v','error','-select_streams','v','-show_entries','frame=color_space,color_primaries,color_transfer,color_range','-of','csv=p=0',movie]).decode().splitlines()
assert len([i for i in metadata if i.rstrip(',')=='tv,bt709,bt709,bt709'])==total,set(metadata)
facts=dict(sha=sha(movie),lufs=lufs,peak=peak,decode_issues=issues,reviewed_sha=sha(reviewed),reviewed_decoded_identical=True,matched_frames=total,bt709_frames=total,edits=len(edl),marks=len(cue),captions=len(subs),dialogue_correlation=round(c,6),same_room_mix=True,asr='本版未重跑 ASR',rejected_invalid_variants=rejections,time=datetime.datetime.now().isoformat(timespec='seconds'))
print(facts)
save(cache/'qc.json',facts)

