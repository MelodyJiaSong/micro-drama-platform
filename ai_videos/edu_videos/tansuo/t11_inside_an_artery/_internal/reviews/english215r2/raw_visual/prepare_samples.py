import json,hashlib,subprocess,concurrent.futures
from pathlib import Path
from PIL import Image,ImageDraw
EP=Path('edu_videos/tansuo/t11_inside_an_artery');OUT=EP/'reviews/english215r2/raw_visual'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def one(x):
 key=x['shot'];src=EP/'renders/english215r2'/key/'video.mp4';jp=src.parent/'job.json';j=json.loads(jp.read_text(encoding='utf-8'));assert j['state']=='completed';actual=sha(src);assert actual==j['video_sha256']; dur=float(next(z for z in j['media']['streams'] if z['codec_type']=='video')['duration']);q=OUT/key;q.mkdir(exist_ok=True)
 ts=[round(.15+(dur-.3)*i/5,4) for i in range(6)];frames=[]
 for i,t in enumerate(ts):
  f=q/f'sample_{i+1}.jpg';subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(t),'-i',str(src),'-frames:v','1','-q:v','2','-y',str(f)],check=True);frames.append({'path':str(f.relative_to(EP)).replace('\\','/'),'requested_time_seconds':t,'sha256':sha(f)})
 sheet=Image.new('RGB',(1280,3*384),'white');draw=ImageDraw.Draw(sheet)
 for i,f in enumerate(frames):
  im=Image.open(EP/f['path']);im.thumbnail((640,360));cx=(i%2)*640;cy=(i//2)*384;sheet.paste(im,(cx,cy+24));draw.text((cx+4,cy+4),f'{key} raw | requested {ts[i]:.4f}s',fill='black')
 sh=q/'six.jpg';sheet.save(sh,quality=93)
 info={'shot':key,'parent_shot':x['parent_shot'],'text':x['text'],'video':str(src.relative_to(EP)).replace('\\','/'),'video_sha256':actual,'job_path':str(jp.relative_to(EP)).replace('\\','/'),'job_sha256':sha(jp),'duration_seconds':dur,'sheet':str(sh.relative_to(EP)).replace('\\','/'),'sheet_sha256':sha(sh),'six_frames':frames}
 (q/'sampling.json').write_text(json.dumps(info,ensure_ascii=True,indent=2)+'\n',encoding='ascii');return key
if __name__=='__main__':
 m=json.loads((EP/'reviews/english215r2/generation_plan.json').read_text(encoding='utf-8'));order={x:i for i,x in enumerate(['V01','V02','V03','V04','V06','V08','V10','V11','V12','V13','V14','V15','V16','V18','V19','V20','V23','L16','L25','L15','L26','L19','L20','L21','L22','L24','V29','V33','V35','V36','V38'])};cases=sorted(m['shots'],key=lambda x:(order[x['parent_shot']],x['shot']))
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  for key in pool.map(one,cases):print(key,flush=True)
