from pathlib import Path
import base64,json,hashlib,math,subprocess as sp,sys
from playwright.sync_api import sync_playwright
L=Path(__file__).resolve().parent.relative_to(Path.cwd());E=L.parents[2]
V=E/'previews/ep03_lotus_space116';P=E/'previews/ep03_lotus_take115'
F=V/'_internal';F.mkdir(exist_ok=True);cards=F/'cards';cards.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda p,d:p.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n','utf8')
d=read(P/'preview.json');cal=read(L/'calibration.json');rows=cal['shots']
def angle(r):
 az=r['az'];comp=['北','东北','东','东南','南','西南','西','西北'][int((az+22.5)//45)%8];el=r['tilt']
 return '朝'+comp+f' {az:.1f}°   ·   '+('俯拍'if el>0 else '仰拍')+f' {abs(el):.1f}°'
def detail(n,t):
 return {3:'从林口望向石堤，远处只见池面、莲叶和雾中的石阵。',21:'褐叶穿过柱列。西折堤从画面下方露出一角。',27:'保留石像向外倾倒、石甲分离的过程，碎块落水。',31:'把莲子收进右胯包。镜头留在高处，目送褐叶离开裂柱，绕入白柱后方。',32:'省去远端绕行。从另一道柱缝转回来，他又伸手去够莲蓬。',35:'旧叶在左，另一片褐叶在右。中间两片青叶让他看出可以换道。',36:'沿画面向右，借固定青叶换上另一片褐叶。',38:'从东折堤切到第二尊倒下，石甲滚离脚边，落定后只余碎石。',53:'切到第四尊向外坍塌。碎石落定，隔水传来回声。',56:'他退回上台原来的登岸处，沿原水路离开。',57:'省去回程中段。到换叶口，先从左边褐叶踏上第一片青叶。',62:'第五尊朝外倒下。石甲散落，他侧身避开，听见短柄里的木裂声。',71:'锤头先撞上石膝，裂纹向上爬。石人开始倾倒，锤柄这时才折断。',72:'接上石身倒向堤外，碎块落地。锤头先落，半截木柄随后松脱，分开落在脚边。',76:'断锤留在第六座石台。空手登叶，沿来路折返。',79:'闪回白玉座，石刻右半句「回头是岸」清晰可辨。',86:'和初次踩砖的机位完全相同。脚踩正中，暗缝亮起，随后传来沉响。',88:'沿第一根柱顶望出去，石柱依次破水，直至与桃林一岸接通。'}.get(n,t['note'])
def card(n):return cards/('%03d.png'%n)
if __name__=='__main__':
 assert 'REOPEN OK' in (L/'reopen.log').read_text('utf-16')
 assert sha(L/'maze.blend')==cal['layoutSha256']
 with sync_playwright() as pw:
  br=pw.chromium.launch(channel='chrome',headless=True);page=br.new_page()
  (L/'local.html').write_text('<meta charset=utf-8><canvas width=1920 height=1080></canvas>','utf8')
  page.goto((L/'local.html').resolve().as_uri())
  js=(L/'cards.js').read_text('utf8')
  for n in [0,*range(1,96)]:
   r=rows[n-1];item=d['items'][n-1]
   chart=L/'maps'/(r['shot']+'.png') if n else L/'north.png'
   a=chart if n==0 else L/'views'/(r['shot']+'.png')
   note=detail(n,item)
   if n==1:note='弓身喘息，依次看向路侧、树根和路中间。没有动静，才收刀离开。'
   cfg=dict(a='data:image/png;base64,'+base64.b64encode(a.read_bytes()).decode(),b='data:image/png;base64,'+base64.b64encode(chart.read_bytes()).decode(),r=r,title=item['title'],n=n,angle=angle(r),note=note,anchors=cal['anchors'])
   cfg['global']=not n
   dest=card(n)if n else V/'atlas.png'
   dest.write_bytes(base64.b64decode(page.evaluate(js,cfg)))
  br.close()
 print('cards',len(list(cards.glob('*.png'))),flush=True)
 track=F/'mix.m4a';src=d['video'];assert sha(Path(src))==d['sha256']
 sp.run(['ffmpeg','-loglevel','error','-y','-i',src,'-map','0:a:0','-c:a','copy',str(track)],check=True)
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','image2pipe','-r','24','-vcodec','png','-i','-','-i',str(track),'-map','0:v','-map','1:a','-c:v','libx264','-threads','8','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-g','48','-c:a','copy','-movflags','+faststart',str(F/'camera.mp4')]
 concat=[]
 for n,it in enumerate(d['items'],1):
  concat+=['file '+str(card(n).resolve().as_posix()),'option framerate 24','duration %.9f'%(it['end']-it['t'])]
 concat+=['file '+str(card(95).resolve().as_posix()),'option framerate 24']
 (L/'camera.ffconcat').write_text('ffconcat version 1.0\n'+'\n'.join(concat)+'\n','utf8')
 cmd=cmd[:5]+['-f','concat','-safe','0','-i',str(L/'camera.ffconcat')]+cmd[cmd.index('-i')+2:]
 cmd[cmd.index('-c:v'):cmd.index('-c:v')]=['-vf','fps=24,trim=end_frame=4943']
 sp.run(cmd,check=True)
 print('finished',sha(F/'camera.mp4'))
