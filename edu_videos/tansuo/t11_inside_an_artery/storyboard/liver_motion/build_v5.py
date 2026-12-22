import json,sys,subprocess,shutil,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT/'tools'))
from blender_exe import BLENDER
SPEC=json.loads((HERE/'sequence_v5.json').read_text(encoding='utf-8'));OUT=HERE/'v5';OUT.mkdir(exist_ok=True)
FONT=ROOT/'.cache/fonts/misans/MiSans-Regular.ttf';W=SPEC['width'];H=SPEC['height']
MODE=sys.argv[1] if len(sys.argv)>1 else 'stills';IDS=sys.argv[2:] or [x['id'] for x in SPEC['shots']]
def overlay(shot,lang='zh'):
 im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im)
 for y in range(145):d.line([(0,y),(W,y)],fill=(2,9,16,int(230*(1-y/145))))
 for y in range(H-95,H):d.line([(0,y),(W,y)],fill=(2,9,16,int(220*(y-H+95)/95)))
 title=shot['title'] if lang=='zh' else shot['en'];sub=shot['focus'] if lang=='zh' else shot['en_focus']
 for y,text,size,col in [(24,title,34,'#F5EAD5'),(76,sub,21,'#85CFD3')]:
  font=ImageFont.truetype(str(FONT),size);assert d.textbbox((0,0),text,font=font)[2]<W-100
  d.text((40,y),text,font=font,fill=col)
 foot='结构 / 颜色 / 数量 / 时间均为示意' if lang=='zh' else 'Structure, colors, counts and timing are illustrative'
 if shot['id'] in ('L01','L02','L06','L14'):
  legend='核心载荷｜金色：胆固醇酯    橙色：甘油三酯' if lang=='zh' else 'Core cargo | Gold: cholesteryl esters    Orange: triglycerides'
  d.text((40,H-73),legend,font=ImageFont.truetype(str(FONT),17),fill='#D8C49C')
 if shot['kind'] in ('secretion','remnant','endocytosis','sorting','lysosome','feedback','pcsk9'):
  cut='线框代表包膜剖切；不是细胞里真实的开口' if lang=='zh' else 'Wireframes show cutaway membranes, not real openings'
  d.text((40,H-73),cut,font=ImageFont.truetype(str(FONT),17),fill='#AEC7CE')
 d.text((40,H-40),foot,font=ImageFont.truetype(str(FONT),18),fill='#AEC7CE')
 d.text((W-235,H-40),shot['id']+(' · 无声预演' if lang=='zh' else ' · Silent previz'),font=ImageFont.truetype(str(FONT),18),fill='#F0B56C')
 p=OUT/f"{shot['id']}_overlay.{lang}.png";im.save(p);return p
def encode(shot,lang='zh'):
 sid=shot['id'];frames=OUT/'frames'/sid;expected=shot['seconds']*SPEC['fps'];assert len(list(frames.glob('*.png')))==expected
 if (OUT/'reframed'/sid/'render.json').is_file():frames=OUT/'reframed'/sid
 if (OUT/'refined_motion'/sid/'render.json').is_file():frames=OUT/'refined_motion'/sid
 ov=overlay(shot,lang);suffix='' if lang=='zh' else '.en';target=OUT/f'{sid}{suffix}.mp4';tmp=OUT/f'{sid}{suffix}.tmp.mp4'
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(SPEC['fps']),'-i',str(frames/'%04d.png'),'-i',str(ov),'-filter_complex',f"[0:v][1:v]overlay=0:0:format=auto,format=yuv420p,fps={SPEC['output_fps']}[v]",'-map','[v]','-c:v','libx264','-crf','18','-preset','fast','-movflags','+faststart',str(tmp)],check=True)
 tmp.replace(target)
 base=Image.open(frames/f'{round(expected*.53):04d}.png').convert('RGBA');Image.alpha_composite(base,Image.open(ov)).convert('RGB').save(OUT/f'{sid}_poster{suffix}.png')
 (OUT/f'{sid}{suffix}.encode.json').write_text(json.dumps({'frames':str(frames.relative_to(HERE)),
  'frame_source_sha256':(frames/'source.sha256').read_text(),
  'overlay_sha256':hashlib.sha256(ov.read_bytes()).hexdigest(),
  'builder_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
  'video_sha256':hashlib.sha256(target.read_bytes()).hexdigest()},indent=2)+'\n',encoding='utf-8')
def concat(lang):
 suffix='' if lang=='zh' else '.en';listing=OUT/f'concat{suffix}.txt';listing.write_text('\n'.join("file '"+str(OUT/f"{s['id']}{suffix}.mp4").replace('\\','/')+"'" for s in SPEC['shots']),encoding='utf-8')
 target=OUT/f'liver_journey_v5{suffix}.mp4';tmp=OUT/f'liver_journey_v5{suffix}.tmp.mp4'
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(tmp)],check=True);tmp.replace(target)
 print('合片完成',target,flush=True)
if MODE=='refine-transport':
 with (OUT/('refine_transport_'+('-'.join(sys.argv[2:]) or 'all')+'.log')).open('w',encoding='utf-8') as f:
  subprocess.run([BLENDER,'--factory-startup','-b','-t','8','--python',str(HERE/'refine_transport_v5.py'),'--']+(sys.argv[2:] or ['L01','L04','L11','L12','L13','L14','L15']),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
elif MODE=='refine-pcsk9':
 with (OUT/'refine_pcsk9.log').open('w',encoding='utf-8') as f:
  subprocess.run([BLENDER,'--factory-startup','-b','-t','8','--python',str(HERE/'refine_pcsk9_v5.py')],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
elif MODE=='reframe':
 with (OUT/'reframe.log').open('w',encoding='utf-8') as f:
  subprocess.run([BLENDER,'--factory-startup','-b','-t','8','--python',str(HERE/'reframe_v5.py'),'--']+(sys.argv[2:] or ['L04','L06','L07','L08','L10']),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
elif MODE in ['stills','render']:
 for sid in IDS:
  shot=next(s for s in SPEC['shots'] if s['id']==sid)
  with (OUT/f'{sid}_{MODE}.log').open('w',encoding='utf-8') as f:r=subprocess.run([BLENDER,'--factory-startup','-b','-t','8','--python',str(HERE/'render_v5.py'),'--',sid,'still' if MODE=='stills' else 'animation'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
  if r.returncode:raise RuntimeError(f'{sid} 渲染失败：查看日志')
  if MODE=='render':
   for lg in ('zh','en'):encode(shot,lg)
  else:
   ov=Image.open(overlay(shot));base=Image.open(OUT/f'{sid}_53.png').convert('RGBA');Image.alpha_composite(base,ov).convert('RGB').save(OUT/f'{sid}_poster.png')
  print(sid,MODE,'完成',flush=True)
elif MODE=='encode':
 for s in SPEC['shots']:
  if s['id'] in IDS:
   for lg in ('zh','en'):encode(s,lg)
elif MODE=='concat':
 for lg in ('zh','en'):concat(lg)
