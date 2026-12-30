"""剪辑室四路画面比较。保留时码、台词字幕和同起点的 E 版节目声。"""
from reelsO import *
from pathlib import Path
import os,sys
def four(name,first,last,layer=None):
 assert re.fullmatch('[a-z0-9_-]+',name)
 a=next(i for i,q in enumerate(tl)if q['sid']==first)
 b=next(i for i,q in enumerate(tl)if q['sid']==last)
 assert b>=a
 shots=tl[a:b+1];st=shots[0]['frame'];frames=sum(x['frames']for x in shots)
 out=V/'qc/compares'/name;out.mkdir(exist_ok=True,parents=True)
 board=fp('board');mix=E/'cue/_internal/v3/mixE/mix.wav'
 data1=[sha(board),sha(mix)]
 assert data1[0]=='0e22d5e69e307fe71271d8d1803880823d96d0ec82c88a7d9aa3e7f543d30ea6'
 streams=[];links=[]
 for mode in ('negatives','prints','spatial'):
  instruction=['ffconcat version 1.0']
  for q in shots:
   sid=q['sid'];p=V/'photography'/mode/('%03d_'%q['n']+sid)
   if mode=='spatial':
    file=qclip(q['n']);r=get(file.with_suffix('.json'))
    assert r['binding']['key']==q['key'] and r['file']['sha256']==sha(file)
   else:
    if layer and mode=='negatives'and (V/'photography'/layer/p.name/'receipt.json').exists():p=V/'photography'/layer/p.name
    r=get(p/'receipt.json');file=p/'grade.mp4';assert r['binding']['key']==q['key'] and sha(file)==r['grade']['sha256']
   links.append(dict(sid=sid,method=mode,clip=rel(file),hash=sha(file)))
   instruction+=["file '"+Path(os.path.relpath(file,out)).as_posix()+"'",'duration %.9f'%(q['frames']/24.)]
  src=out/(mode+'.ffconcat');write(src,'\n'.join(instruction)+'\n')
  streams+=['-threads','2','-f','concat','-safe','0','-i',src.name]
 ass=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','ScaledBorderAndShadow: yes','[V4+ Styles]',
      'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
      'Style: label,Microsoft YaHei,20,&H00E9EFF1,&H00FFFFFF,&H78262822,&H9F171411,1,0,0,0,100,100,1.2,0,3,4,0,9,20,20,18,1',
      '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 for i,t in enumerate(['故事板','Blender · 彩色','Python · 水墨','白模']):
  ass.append(r'Dialogue: 0,0:00:00.00,0:40:00.00,label,,0,0,0,,{\pos(%d,%d)}%s'%(940+(i%2)*960,19+(i//2)*540,t))
 write(out/'label.ass','\n'.join(ass)+'\n')
 px=['-filter_complex_threads','3','-threads','3','-ss','%.8f'%(st/24.),'-i',str(board),*streams,'-i',str(mix)]
 first=';'.join('[%d:v]trim=end_frame=%d,settb=1/24,setpts=N,scale=960:540:flags=lanczos,setsar=1[l%d]'%(j,frames,j)for j in range(4))
 fg=first+';[l0][l1][l2][l3]xstack=inputs=4:layout=0_0|960_0|0_540|960_540:shortest=1,ass=label.ass[all];'+f'[4:a]atrim=start_sample={st*2000}:end_sample={(st+frames)*2000},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={(frames-5)/24}:d=0.19[snd]'
 cmd=px+['-filter_complex',fg,'-map','[all]','-map','[snd]','-c:a','aac','-b:a','224k',*base_opts,'-threads','6','-x264-params','scenecut=0:keyint=48','-preset','fast','-crf','16','-fps_mode','passthrough','writing.mp4']
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin','-xerror',*cmd],check=True,cwd=out)
 path=out/'projection.mp4';(out/'writing.mp4').replace(path)
 record=check(path,frames,full=True)
 dump(out/'comparison.json',dict(inputs=data1,clips=links,first=shots[0]['sid'],last=last,start=st,report=record))
 print(name,frames,record,flush=True)
if __name__=='__main__':four(*sys.argv[1:])
