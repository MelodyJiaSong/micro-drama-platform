"""Local media/source checks and contact sheets; not independent scientific review."""
import json,hashlib,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
HERE=Path(__file__).resolve().parent;TOPIC=HERE.parents[1];ROOT=HERE.parents[4]
SPEC=json.loads((HERE/'sequence_v5.json').read_text(encoding='utf-8'));OUT=HERE/'v5'
REVIEW=TOPIC/'reviews/liver_v5';REVIEW.mkdir(parents=True,exist_ok=True)
FONT=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),18)
FP=hashlib.sha256((HERE/'render_v5.py').read_bytes()+(HERE/'sequence_v5.json').read_bytes()).hexdigest()

def framefolder(sid):
 motion=OUT/'refined_motion'/sid
 if (motion/'render.json').is_file():return motion
 corrected=OUT/'reframed'/sid
 return corrected if (corrected/'render.json').is_file() else OUT/'frames'/sid

def probe(path):
 r=subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)],capture_output=True,check=True)
 return json.loads(r.stdout)

def sheets(ids):
 for start in range(0,len(ids),3):
  batch=ids[start:start+3];im=Image.new('RGB',(1440,310*len(batch)),(9,19,27));d=ImageDraw.Draw(im)
  for row,sid in enumerate(batch):
   shot=next(s for s in SPEC['shots'] if s['id']==sid);n=shot['seconds']*SPEC['fps']
   for col,t in enumerate((.08,.53,.94)):
    frame=1+round((n-1)*t);p=framefolder(sid)/f'{frame:04d}.png'
    if not p.is_file():raise FileNotFoundError(p)
    base=Image.open(p).convert('RGBA');ov=OUT/f'{sid}_overlay.zh.png'
    if ov.is_file():base=Image.alpha_composite(base,Image.open(ov))
    base.convert('RGB').resize((480,270)).save(REVIEW/f'{sid}_{frame:04d}_qc.jpg',quality=88)
    im.paste(base.convert('RGB').resize((480,270)),(col*480,row*310))
    d.text((col*480+10,row*310+276),f'{sid} · frame {frame}/{n}',font=FONT,fill='#EAE5D3')
  path=REVIEW/f'contact_{batch[0]}_{batch[-1]}.jpg';im.save(path,quality=93);print(path)

def verify():
 results=[]
 for s in SPEC['shots']:
  sid=s['id'];n=s['seconds']*SPEC['fps'];folder=framefolder(sid)
  expected_fp=FP
  if (folder/'render.json').is_file():
   fixed=json.loads((folder/'render.json').read_text(encoding='utf-8'))
   fix_source=fixed.get('reframe_source_file','reframe_v5.py')
   assert fix_source in ('reframe_v5.py','refine_pcsk9_v5.py','refine_transport_v5.py')
   fix_sha=hashlib.sha256((HERE/fix_source).read_bytes()).hexdigest()
   assert fixed['source_sha256']==FP and fixed['reframe_source_sha256']==fix_sha
   expected_fp=hashlib.sha256((FP+fix_sha+str(fixed['camera_lens'])).encode()).hexdigest()
   assert fixed['reframe_fingerprint']==expected_fp
  assert (folder/'source.sha256').read_text()==expected_fp,sid+' frame source mismatch'
  assert {p.name for p in folder.glob('*.png')}=={f'{i:04d}.png' for i in range(1,n+1)},sid+' frame sequence'
  meta=json.loads((OUT/f'{sid}_render.json').read_text());assert meta['source_sha256']==FP
  samples=[Image.open(folder/f'{i:04d}.png').convert('RGB') for i in (1,round(n*.53),n)]
  changes=[sum(ImageStat.Stat(ImageChops.difference(a,b)).mean) for a,b in zip(samples,samples[1:])]
  assert min(changes)>.1,sid+' no observable sampled movement'
  for suffix in ('','.en'):
   path=OUT/f'{sid}{suffix}.mp4';data=probe(path);streams=data['streams'];v=[x for x in streams if x['codec_type']=='video']
   encoded=json.loads((OUT/f'{sid}{suffix}.encode.json').read_text())
   assert encoded['frame_source_sha256']==expected_fp
   assert encoded['builder_sha256']==hashlib.sha256((HERE/'build_v5.py').read_bytes()).hexdigest()
   assert encoded['video_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
   ov=OUT/f"{sid}_overlay.{'en' if suffix else 'zh'}.png"
   assert encoded['overlay_sha256']==hashlib.sha256(ov.read_bytes()).hexdigest()
   assert len(v)==1 and not any(x['codec_type']=='audio' for x in streams)
   v=v[0];duration=float(data['format']['duration']);assert abs(duration-s['seconds'])<.05
   assert (v['width'],v['height'])==(SPEC['width'],SPEC['height'])
   assert v['r_frame_rate']==f"{SPEC['output_fps']}/1"
   assert int(v['nb_frames'])==s['seconds']*SPEC['output_fps']
   results.append({'file':str(path.relative_to(TOPIC)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':duration,'frames':v['nb_frames'],'frame_source':str(folder.relative_to(TOPIC)),'frame_source_fingerprint':expected_fp,'sampled_pixel_changes':changes})
 total=sum(s['seconds'] for s in SPEC['shots'])
 for suffix in ('','.en'):
  path=OUT/f'liver_journey_v5{suffix}.mp4';data=probe(path);assert abs(float(data['format']['duration'])-total)<.05
  assert not any(s['codec_type']=='audio' for s in data['streams'])
  results.append({'file':str(path.relative_to(TOPIC)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'seconds':float(data['format']['duration'])})
 report={'status':'local technical checks passed; independent science/text/visual review pending','source_sha256':FP,'native_fps':SPEC['fps'],'encoded_fps':SPEC['output_fps'],'resolution':[SPEC['width'],SPEC['height']],'media':results}
 (REVIEW/'media_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Checked',len(results),'media files')

if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='sheets':sheets(sys.argv[2:] or [s['id'] for s in SPEC['shots']])
 else:verify()
