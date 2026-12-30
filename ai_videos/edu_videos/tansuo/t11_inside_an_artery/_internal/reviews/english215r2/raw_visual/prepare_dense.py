import json,hashlib,subprocess,concurrent.futures
from pathlib import Path
from PIL import Image,ImageDraw
EP=Path('edu_videos/tansuo/t11_inside_an_artery');OUT=EP/'reviews/english215r2/raw_visual'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def one(key):
 q=OUT/key;d=json.loads((q/'sampling.json').read_text(encoding='ascii'));fdir=q/'dense';fdir.mkdir(exist_ok=True);subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(EP/d['video']),'-vf','fps=2:start_time=0','-q:v','2','-y',str(fdir/'%04d.jpg')],check=True);fs=sorted(fdir.glob('*.jpg'));pages=[]
 for page in range((len(fs)+11)//12):
  a=fs[page*12:(page+1)*12];im=Image.new('RGB',(1280,816),'white');dr=ImageDraw.Draw(im)
  for i,f in enumerate(a):
   x=i%3*426;y=i//3*204;v=Image.open(f);v.thumbnail((426,180));im.paste(v,(x,y+24));dr.text((x+3,y+3),f'{key} 2fps {(int(f.stem)-1)*.5:.1f}s',fill='black')
  sh=q/f'dense_{page+1}.jpg';im.save(sh,quality=94);pages.append({'path':str(sh.relative_to(EP)).replace('\\','/'),'sha256':sha(sh)})
 info={'fps':2,'method':'ffmpeg fps=2:start_time=0; nominal output timestamps every 0.5 s','frame_count':len(fs),'nominal_sample_range_inclusive':[0,(len(fs)-1)*.5],'pages':pages,'frames':[{'path':str(f.relative_to(EP)).replace('\\','/'),'sha256':sha(f),'nominal_time_seconds':(int(f.stem)-1)*.5} for f in fs]};(q/'dense_sampling.json').write_text(json.dumps(info,ensure_ascii=True,indent=2)+'\n',encoding='ascii');return key
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for x in pool.map(one,['V11B','V13','V14A','V14B','V15B','V20B','L16','L15B','L26']):print(x,flush=True)
