from pathlib import Path
import json,importlib.util,hashlib
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1];REPO=P.parents[4];D=P/'_internal/jinghu_r1/design'
spec=importlib.util.spec_from_file_location('base',P/'scenes/render_visual_r6.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
source=P/'assets/visual_r4/cr400_vertical.jpg'
frames=json.loads((P/'production/design_frames_r6.json').read_text(encoding='utf-8'))
for lang in ['zh','en']:
 im=base.shade(base.full_photo(source,focus=(.45,.72)));d=ImageDraw.Draw(im);blocks=[]
 def t(x,y,text,size,role='body',amber=False):
  base.wrapped(d,(x,y),text,size,base.AMBER if amber else base.WHITE,amber);blocks.append({'text':text,'px':size,'x':x,'y':y,'cls':role})
 t(65,75,'CR450 / 热点相迎' if lang=='zh' else 'CR450 / IN THE NEWS',26,'eyebrow')
 t(65,153,'京沪，长途更有感' if lang=='zh' else 'Beijing–Shanghai example',66,'h1')
 t(65,300,'CR400资料照' if lang=='zh' else 'CR400 archive photo',40)
 path=[(310,530),(370,630),(450,700),(530,810),(700,935)]
 d.line(path,fill=(5,15,25,230),width=24);d.line(path,fill=(255,204,121,255),width=10)
 for x,y in [path[0],path[-1]]:d.ellipse((x-14,y-14,x+14,y+14),fill=base.WHITE)
 base.wrapped(d,(90,440),'北京' if lang=='zh' else 'Beijing',48)
 base.wrapped(d,(730,910),'上海' if lang=='zh' else 'Shanghai',48)
 base.wrapped(d,(65,1005),'1318公里' if lang=='zh' else '1,318 km',44)
 base.wrapped(d,(65,1070),'350 → 400 km/h',44)
 base.wrapped(d,(65,1150),'约省28分钟' if lang=='zh' else '≈28 min',100,base.AMBER,True)
 blocks.append({'text':'北京 上海 1318公里 350→400 km/h 约省28分钟' if lang=='zh' else 'Beijing Shanghai 1,318 km 350→400 km/h 28 min','px':44,'x':65,'y':440,'cls':'diagram','note':'connected city-position and constant-speed arithmetic graphic; not actual route geometry'})
 t(65,1310,'线路及匀速示意，非时刻表' if lang=='zh' else 'Route and constant-speed illustration, not a timetable',40)
 t(65,1450,'里程：国家铁路局 · N509FZ / CC BY-SA 4.0 / 裁切' if lang=='zh' else 'NRA distance / N509FZ · CC BY-SA 4.0 · cropped',28,'source')
 q=D/lang/'l03.png';q.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(q)
 frames[lang][2]={'line_id':'l03','shot':q.relative_to(REPO).as_posix(),'blocks':blocks,'source_media':[{'path':source.relative_to(REPO).as_posix(),'sha256':base.sha(source)}],'source_rect':[0,0,1080,1920],'canvas_coverage':1.0,'media_role':'CR400_Beijing_archive_photo_with_authored_arithmetic','status':'design_still_no_video'}
q=P/'production/design_frames_jinghu_r1.json';q.write_text(json.dumps(frames,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
board=json.loads((P/'storyboard.json').read_text(encoding='utf-8'));board['revision']=7
board['shots'][2]['frames']={lang:frames[lang][2]['shot'] for lang in ['zh','en']};board['shots'][2]['source_media']=frames['zh'][2]['source_media'];board['shots'][2]['media_role']=frames['zh'][2]['media_role'];board['shots'][2]['motion']='京沪城市位置与理想匀速计算示意；后期数据准确叠加，未来FX02按满屏空间镜头延续'
for n in [2,4]:
 board['shots'][n]['previous_audio_timing']=board['shots'][n].pop('timing',None);board['shots'][n]['timing_status']='changed voice line: actual timing will come from jinghu_r1 audio preview'
board['timing_source']='unchanged shots retain r2 timing; revised l03/l05 use new audio preview timeline when generated'
(P/'storyboard.json').write_text(json.dumps(board,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[P/'storyboard.json',P/'production/seedance_plan.json',Path(__file__),P/'scenes/render_visual_r6.py']+[REPO/x['shot'] for lang in frames for x in frames[lang]]
files+=list({REPO/z['path'] for lang in frames for x in frames[lang] for z in x['source_media']})
(P/'production/design_references.json').write_text(json.dumps({'files':[{'path':q.relative_to(REPO).as_posix(),'sha256':base.sha(q)} for q in dict.fromkeys(files)]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('two new full-frame Jinghu designs; other24 frame entries preserved')
