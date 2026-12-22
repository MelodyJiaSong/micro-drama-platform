from sluice_views import *
from screen import ffcmd
from editing import write_caps
import math,html,zipfile
pagepath=reel/'audio_preview.json'
page=read(pagepath)
o=delta/'offline';o.mkdir(exist_ok=True)
duration=page['duration']
audio=root/page['audio']
assert abs(float(probe(audio)['streams'][0]['duration'])-duration)<.06
def prep():
 a=[(x['t'],x['image']) for i in page['items']for x in i['frames']]
 b=[]
 for i in page['items']:
  k=i['shot'];ps=i['referencePacks']
  seq=[(i['t'],0)]
  if k=='st24':seq=[(i['t'],0),(11.18,1),(13.83,0),(16.42,1),(19.14,0)]
  if k=='st25':seq=[(i['t'],1),(35.72,0)]
  if k=='st6':seq.append((57.1,1))
  if k=='st19':seq+=[(122.0,1),(123.7,0)]
  if k=='st21':seq+=[(130.44,1),(132.3,0)]
  if k=='st22':seq=[(i['t'],len(ps)-1)]
  for t,n in seq:
   assert i['t']<=t<i['end']
   b.append((t,(i['title'],ps[n])))
 return a,b
def images(seq,refs):
 mode='reference' if refs else 'story'
 with sync_playwright() as pw:
  br=pw.chromium.launch(channel='chrome')
  pg=br.new_page(viewport={'width':1280,'height':720})
  markup=o/(mode+'.html')
  markup.write_text('''<!doctype html><meta charset="UTF-8"><style>*{margin:0;box-sizing:border-box}body{background:#101615;color:#fcfaf1;font:20px "Microsoft YaHei";width:1280px;height:720px}img{display:block;width:100%;height:100%;object-fit:contain}header{height:75px;display:flex;gap:23px;align-items:center;padding:0 26px}header span{margin-left:auto;font-size:19px;color:#c4d5cd}main{height:571px;padding:0 24px;display:grid;gap:8px;grid-auto-rows:minmax(0,1fr)}section{display:flex;min-height:0;flex-direction:column;align-items:center;background:#1d2524}section img{min-height:0;flex:1}b{color:#f0cd96}p{height:31px;font:17px/29px "Microsoft Yahei"}</style><body></body>''','utf8')
  pg.goto(markup.as_uri())
  def uri(path):return (root/path).as_uri()
  tracks=[]
  for ix,(t,x)in enumerate(seq):
   if not refs:body=f'<img src="{uri(x)}">'
   else:
    title,p=x;images=p['images'];cols=math.ceil(math.sqrt(len(images)))
    body=f'<header><b>模型参考</b>{html.escape(title)}<span>{p["label"]}　{p["key"].split("_")[-1]}　/　{len(images)} 张</span></header><main style="grid-template-columns:repeat({cols},1fr)">'
    for pic in images:
     body+=f'<section><img src="{uri(pic["path"])}"><p><b>{pic["tag"]}</b>　{html.escape(pic["name"])}</p></section>'
    body+='</main>'
   pg.evaluate('async s=>{document.body.innerHTML=s;await Promise.all(Array.from(document.images).map(i=>i.decode()))}',body)
   file=o/f'{mode}_{ix:02}.jpg'
   pg.screenshot(path=str(file),type='jpeg',quality=94)
   next_t=seq[ix+1][0]if ix<len(seq)-1 else duration
   assert next_t>t
   tracks.append(f"file '{file.name}'\noption framerate 24\nduration {(round(next_t*24)-round(t*24))/24:.8f}\n")
  tracks.append(f"file '{file.name}'\noption framerate 24\n")
  (o/(mode+'.txt')).write_text(''.join(tracks),'utf8')
  br.close()
 print(mode,len(seq),'ok',flush=True)
def encode(mode):
 f=o/(mode+'.mp4')
 ffcmd('-y','-f','concat','-safe',0,'-i',o/(mode+'.txt'),'-i',audio,'-i',o/'cues.srt','-map','0:v','-map','1:a','-map','2:s','-vf','fps=24,format=yuv420p','-t',duration,'-c:v','libx264','-crf',16,'-preset','veryfast','-threads',3,'-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=zho','-movflags','+faststart',f)
 info=probe(f)['streams']
 assert len(info)==3 and int(info[0]['nb_frames'])==round(duration*24) and abs(float(info[1]['duration'])-duration)<.05,[(x.get('duration'),x.get('nb_frames')) for x in info]
 ffcmd('-xerror','-i',f,'-f','null','-')
 print(mode,f.stat().st_size,flush=True)
 return f
if __name__=='__main__':
 write_caps([(x['t'],x['end'],x['text'])for x in page['cues']],o/'cues.srt')
 a,b=prep()
 images(a,False);images(b,True)
 with ThreadPoolExecutor(2)as pool:files=list(pool.map(encode,['story','reference']))
 def ah(f):return ffcmd('-i',f,'-map','0:a','-c','copy','-f','hash','-')
 assert ah(files[0])==ah(files[1])==ah(audio)
 dest=reel/'s1-twin-preview.zip'
 with zipfile.ZipFile(o/dest.name,'w')as z:
  for f,name in zip(files,['01_故事板.mp4','02_模型参考.mp4']):z.write(f,arcname=name)
  z.write(o/'cues.srt',arcname='同步字幕.srt')
 with zipfile.ZipFile(o/dest.name)as z:assert z.testzip()==None
 shutil.copyfile(o/dest.name,dest)
 page['downloads']=[dict(label='下载两版 MP4',file=dest.name)]
 compact(pagepath,page)
 save(o/'results.json',dict(duration=duration,frames=round(duration*24),audio=ah(audio).decode().strip(),zip=sha(dest)))
 print('done',stamp(),flush=True)

