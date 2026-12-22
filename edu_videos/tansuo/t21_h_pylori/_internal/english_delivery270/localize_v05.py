import hashlib
import json
import subprocess
from pathlib import Path

TOPIC=Path(__file__).resolve().parents[2]
ROOT=TOPIC.parents[2]
WORK=TOPIC/'_internal/english_delivery270'
source=TOPIC/'renders/production720p/V05/en/segment_01/video.mp4'
out=TOPIC/'renders/english270/localized/V05.v2.mp4'
out.parent.mkdir(parents=True,exist_ok=True)
header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Label,MiSans,38,&H00FFFFFF,&H00FFFFFF,&H00212A30,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
events=[]
def label(start,end,text,x,y,w,h,font=38,move=None):
    pos=f'\\move({x},{y},{move[0]},{move[1]})' if move else f'\\pos({x},{y})'
    center=(x+w/2,y+h/2)
    text_pos=f'\\move({center[0]},{center[1]},{move[0]+w/2},{move[1]+h/2})' if move else f'\\pos({center[0]},{center[1]})'
    events.append(f'Dialogue: 0,{start},{end},Label,,0,0,0,,{{\\an7{pos}\\p1\\bord0\\shad0\\1c&H212A30&}}m 0 0 l {w} 0 {w} {h} 0 {h}')
    events.append(f'Dialogue: 1,{start},{end},Label,,0,0,0,,{{\\an5{text_pos}\\fs{font}}}{text}')
label('0:00:00.00','0:00:05.05','Mucus',554,214,190,80,42,move=(562,156))
label('0:00:11.00','0:00:15.08','Cell repair',802,32,228,90,move=(802,8))
label('0:00:11.00','0:00:15.08','Blood flow',84,236,194,82,36)
label('0:00:11.00','0:00:15.08','Blood flow',811,391,212,104,36,move=(811,287))
ass=WORK/'v05_labels.v2.ass'
ass.write_text(header+'\n'.join(events)+'\n',encoding='utf-8-sig')
fonts=(ROOT/'.cache/fonts/misans').as_posix().replace(':','\\:')
subprocess.run(['ffmpeg','-y','-v','error','-i',str(source),'-vf',f'ass={ass.name}:fontsdir=../../../../../.cache/fonts/misans','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],cwd=WORK,check=True)
def audio_sha(path):return subprocess.run(['ffmpeg','-v','error','-i',str(path),'-vn','-f','hash','-hash','sha256','-'],capture_output=True,text=True,check=True).stdout.strip()
assert audio_sha(source)==audio_sha(out)
record={'source':source.relative_to(TOPIC).as_posix(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'video':out.relative_to(TOPIC).as_posix(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'decoded_audio_identical':True,'audio_generation':False,'labels':['Mucus','Cell repair','Blood flow'],'visual_review':'pending'}
(WORK/'V05_localized.v2.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
