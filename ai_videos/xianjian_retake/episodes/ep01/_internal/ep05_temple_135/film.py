"""Frame-locked preview exports. The lesson is exactly one uninterrupted 24 Hz series."""
from timeline import *
from stage import T,WORK,U
import subprocess,shutil,math,os,tempfile,itertools
from tools.scene_assets import MotionRecord
from functools import lru_cache
TAKE=WORK/'take1'
CLAY=WORK/'take2'
SUPPORT=WORK/'r9'
SHOT=PARTIAL/HERO
COMPARISON=FOCUS/'teach_dual.mp4'
MIX=Z/'sound'
PREVIZ=FOCUS/'lesson_30.mp4'
FILM=V/'hill_temple.mp4'
PAIR=V/'_internal/paired.mp4'
FOCUSPAIR=FOCUS/'_internal/paired.mp4'
STILLS=FOCUS/'_internal/teach'
HERE=A/'post'
HERE.mkdir(exist_ok=True,parents=True)
def motion(i):return PARTIAL/KEYS[i]/(KEYS[i]+'_unity.mp4')
def probe(file):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,r_frame_rate,width,height,duration,nb_frames,codec_name,start_time:format=duration','-of','json',str(file)]))
def assert_media(file,frames,sound=True,w=1280,h=720):
 report=probe(file);stream=report['streams'][0]
 assert int(stream['nb_frames'])==frames and stream['r_frame_rate']=='24/1',report
 assert (stream['width'],stream['height'])==(w,h),report
 assert len(report['streams'])==int(sound)+1,report
 assert all(abs(float(row['duration'])-frames/FPS)<.026 for row in report['streams']),report
 print('OK',file.name,frames,format(file.stat().st_size/1048576,'.1f'),'MiB',flush=True)
 return report
def ff(args):
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-filter_threads','2','-filter_complex_threads','2',*map(str,args)],check=True)
def video(crf=16,tempo='fast'):
 return ['-c:v','libx264','-pix_fmt','yuv420p','-preset',tempo,'-crf',str(crf),'-threads:v','5','-g','24','-sc_threshold','0','-r','24','-fps_mode','cfr','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000']
def publish(file,frames,args,sound,w,h):
 file.parent.mkdir(parents=True,exist_ok=True)
 temp=HERE/(file.parent.name+'_'+file.name)
 ff([*args,'-movflags','+faststart',temp])
 report=assert_media(temp,frames,sound,w,h)
 temp.replace(file)
 return report
def in_f(p):return ['-threads','2','-i',p]
def sound(p):return [*in_f(MIX/p)]
def encode_audio():return ['-c:a','aac','-ar','48000','-ac','2','-b:a','224k']
def scale(w,h):return f'scale={w}:{h}:flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1'
def raw(p):return ['-framerate','24','-start_number','0','-threads','3','-i',p/'%04d.jpg']
def white():
 docs=get(Z/'sources.json')
 for i in [3,4,12,17,13]:
  key=KEYS[i];paths=SUPPORT/key if i!=IDX else CLAY/'white'
  frames=MOVES[i]*FPS;seq=sorted(paths.glob('*.jpg'))
  assert len(seq)==frames and all(int(p.stem)==k for k,p in enumerate(seq))
  hsh=hashlib.sha256()
  for p in seq:hsh.update(bytes.fromhex(sha(p)))
  report=publish(motion(i),frames,[*raw(paths),'-vf',scale(1280,720),*video(14),'-an'],False,1280,720)
  d=get(PARTIAL/key/'survey.json')
  phase=next(n for n in docs['stage']if n['instance']==d['site'])
  blender=get(Z/'survey/m11'/d['site']/'measured.json')['project']
  assert blender['sha256']==phase['blender']['sha256']
  # The sky plate and lens survey share an eye, with a deliberate initial tilt in the moving camera.
  cam=deepcopy(d['camera'])
  if i==IDX:cam['target']=[.127,-1.96,1.5995]
  rec=dict(engine='Unity',shot=key,instance=d['site'],blender=blender,camera=cam,outputSha256=sha(motion(i)),scene='TempleProduction.TempleRig / '+key,durationMs=MOVES[i]*1000)
  MotionRecord.model_validate(rec);put(PARTIAL/key/'unity.json',rec)
  put(PARTIAL/key/'export.json',dict(render='Unity · NVIDIA RTX 5000 Ada Generation',passName='white',fps=24,frameCount=frames,frameSequenceSHA=hsh.hexdigest(),stream=report,stage=phase['blender'],schema=sha(PARTIAL/key/'unity.json'),sourceSnapshot=sha(Z/'sources.json'),plateSurvey=d['camera'],take=paths.parent.name))
def ctime(t):
 s=round(t*100)
 return f'{s//360000:d}:{s//6000%60:02d}:{s//100%60:02d}.{s%100:02d}'
def subtitle_header(w=1280,h=720,size=35):
 return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Microsoft YaHei,{size},&H00F0F7FA,&H00FFFFFF,&H3016191C,&H8812191E,-1,0,0,0,100,100,1,0,1,1.65,1,2,38,38,42,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def event(a,b,s):return f'Dialogue: 0,{ctime(a)},{ctime(b)},Main,,0,0,0,,{s}\n'
def subs():
 # Line breaks follow the actual voice recording, not beats in the camera prompt.
 split={'058_2':[(1.76,'要不是婶婶看得紧'),(4.868,'晚辈原本还想替老前辈带几壶好酒来。')],
        '058_3':[(1.88,'要不是酒虫闹得凶'),(4.2,'才不稀罕那掺了水的酸酒。')],
        '058_4':[(2.27,'我一生从不亏欠别人'),(4.5,'现在就教你一式剑招'),(6.334,'算是回报你赐酒之恩。')],
        '060_4':[(2.08,'只有一间，就是我家开的。'),(4.74,'不过，已经有客人包下了。')]}
 captions=subtitle_header();source=[]
 for d in CUT:
  for r in d['dialogue']:
   t=d['t']+r['startMs']/1000;end=d['t']+r['endMs']/1000
   seq=split.get(r['track'],[(end-t,r['words'])])
   assert re.sub(r'[。，、 ]','',''.join(x[1] for x in seq))==re.sub(r'[。，、 ]','',r['words'])
   a=t
   for j,(at,words)in enumerate(seq):
    b=t+at if j<len(seq)-1 else min(d['end']-.03,end+.12)
    captions+=event(a,b,words)
    source.append(dict(t=a,end=b,text=words,who=r['actor'],voice=r['track']))
    a=b
 file=Z/'dialogue.ass';file.write_text(captions,encoding='utf-8-sig')
 put(Z/'titles.json',source)
 return file
def color():
 # No concatenation, overlays, time warping or frame interpolation inside the 30 s take.
 assert len(list((TAKE/'color').glob('*.jpg')))==720
 publish(PREVIZ,720,[*raw(TAKE/'color'),*sound('lesson.wav'),'-map','0:v','-map','1:a','-vf',scale(1920,1080),*video(15),*encode_audio()],True,1920,1080)
 still=FOCUS/'_internal/board.jpg';still.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(TAKE/'color/0413.jpg',still)
def pair(left,right,dest):
 frames=720 if dest==FOCUSPAIR else 3030
 publish(dest,frames,[*in_f(left),*in_f(right),'-filter_complex',f'[0:v]{scale(1280,720)}[l];[1:v]{scale(1280,720)}[r];[l][r]hstack=inputs=2:shortest=1[out]','-map','[out]','-map','0:a',*video(16,'veryfast'),'-c:a','copy'],True,2560,720)
def film(geometry):
 args=[];filters=[]
 for i,cut in enumerate(CUT):
  key=KEYS[i];count=cut['frames']
  moving=i in MOVES if geometry else i==IDX
  if geometry:file=motion(i) if moving else PARTIAL/key/'audit.png'
  else:file=PREVIZ if i==IDX else Path(PREV['items'][i]['image'])
  assert file.is_file(),file
  if moving:args+=in_f(file)
  else:args+=['-framerate','24',*in_f(file)]
  hold=''if moving else f'loop=loop={count-1}:size=1:start=0,'
  filters.append(f'[{i}:v]{scale(1280,720)},{hold}trim=end_frame={count},settb=expr=1/24,setpts=N[v{i}]')
 transition=''.join(f'[v{i}]'for i in range(len(CUT)))
 sub=''if geometry else ',ass=filename='+subs().as_posix()
 filters.append(transition+f'concat=n={len(CUT)}:v=1:a=0,settb=expr=1/24,setpts=N{sub}[out]')
 program=HERE/('geometry.txt'if geometry else 'film.txt')
 program.write_text(';\n'.join(filters),encoding='utf8')
 if not geometry:args+=sound('full.wav')
 args+=['-/filter_complex',program,'-map','[out]',*video(16,'veryfast')]
 args+=['-an']if geometry else ['-map',f'{len(CUT)}:a',*encode_audio()]
 publish(HERE/'geometric.mp4' if geometry else FILM,3030,args,not geometry,1280,720)
def sources():
 data=get(Z/'timing.json')
 assert sha(T/'play.mp4')==data['sourceSha256']==get(T/'video.json')['sha256']
 STILLS.mkdir(exist_ok=True,parents=True)
 picks=[math.ceil(m['ms']/20)for m in data['matches']]
 choices='+'.join(f'eq(n\\,{v})'for v in picks)
 ff([*in_f(T/'play.mp4'),'-vf',f"select={choices}",'-fps_mode','vfr','-threads','2',STILLS/'%03d.png'])
 samples=[]
 for i,(x,idx)in enumerate(zip(data['matches'],picks)):
  file=STILLS/f'{i+1:03d}.png'
  assert file.is_file()
  samples.append({**x,'videoFrame':idx,'image':file.as_posix(),'sha256':sha(file)})
 put(STILLS/'source.json',dict(gameClip=data['source'],hash=data['sourceSha256'],sampling=get(T/'video.json')['sampling'],samples=samples))
def inspect_points():
 # At the nearest frame the gourd still overlaps the thumb and the blade has only a pinpoint of light.
 # The next exposure is the first clear silhouette. Retain the unrounded game clock and nominal frame.
 points=get(STILLS/'source.json')['samples']
 for item in points:
  item['inspectFrame']=item['frame']+int(item['capture']in (527,549))
  item['inspectDeltaMs']=round((item['inspectFrame']-1)*1000/24-item['localMs'],3)
  assert abs(item['inspectDeltaMs'])<1000/24
 counts={i:n for a,b,n in get(SHOT/'keyframes.json')['swordCounts']for i in range(a,b+1)}
 assert len(points)==34
 for item in points:
  if item['capture']>=549:assert bool(counts[item['inspectFrame']])==(item['capture'] not in (800,806,814,832)),item
 return points
def compare():
 # An informational split screen, never used as a generation reference.
 cues=subtitle_header(2112,816,34)
 def hdr(x,y,pt,t,c='F1F3EE'):
  return r'{\an7\pos('+str(x)+','+str(y)+r')\bord0\shad0\fs'+str(pt)+r'\1c&H'+c+r'&}'+t
 cues+=event(0,30,hdr(19,8,25,'实机存档   /   11.190 – 41.190 s','D2DAC8'))
 cues+=event(0,30,hdr(1004,8,25,'EP05   /   S58         山神庙   ·   御剑术         28 mm     ·     24 fps     ·     一镜到底','D2DAC8'))
 # Keep action labels above the footage. The player's controls cover the bottom on pause.
 ms=inspect_points()
 ls=[(1,'口令      /      原作淡出切景，联演保持同一机位运动')]
 ls.extend((m['inspectFrame'],f"F{m['capture']}     ·     {m['cue']}             联演定位  {m['inspectFrame']:03d}") for m in ms)
 def start(n):
  # ASS timestamps are centiseconds. Never round up past the display frame.
  return math.floor((n-1)*100/24)/100
 for (i,s),(j,_)in zip(ls,ls[1:]+[(721,'')]):
  cues+=event(start(i),start(j),hdr(18,44,32,s))
 by_frame={f:ct for a,b,ct in get(SHOT/'keyframes.json')['swordCounts'] for f in range(a,b+1)}
 for n in range(1,721):
  count=by_frame[n]
  cues+=event(start(n),start(n+1),hdr(1004,44,32,f"连续联演     {n:03d}  /  720          {(n-1)/24:06.3f} s"))
  cues+=event(start(n),start(n+1),hdr(1768,44,32,f"剑数　{count:02d}",'92E9FF' if count else 'C6CFCF'))
 cues+=event(0,30,hdr(20,732,24,'左侧保留实机切景与原始节奏      /      右侧连拍，保留逍遥在场的反应。云月光线与镜头调度为本版演绎。','D2DAC8'))
 field=HERE/'proof.ass';field.write_text(cues,encoding='utf-8-sig')
 job=('[0:v]trim=start=11.19:duration=30,setpts=PTS-STARTPTS,fps=24,scale=960:600:flags=neighbor,setsar=1,pad=992:816:16:99:color=0x101A25[l];'
      '[1:v]scale=1088:612:flags=lanczos,setsar=1,pad=1120:816:16:93:color=0x101A25[r];'
      '[l][r]hstack=inputs=2,drawbox=x=991:y=93:w=2:h=612:color=0x608481:t=fill,ass=filename='+field.as_posix()+'[out]')
 publish(COMPARISON,720,[*in_f(T/'play.mp4'),*in_f(PREVIZ),'-filter_complex',job,'-map','[out]','-map','1:a',*video(16,'veryfast'),'-c:a','copy'],True,2112,816)
def main():
 jobs={'color':color,'white':white,'sources':sources,'compare':compare,'film':lambda:film(False),'geometry':lambda:film(True),'pair':lambda:pair(FILM,HERE/'geometric.mp4',PAIR),'focuspair':lambda:pair(PREVIZ,motion(IDX),FOCUSPAIR)}
 for arg in sys.argv[1:] or jobs:
  print('Rendering',arg,flush=True)
  jobs[arg]()
if __name__=='__main__':main()
