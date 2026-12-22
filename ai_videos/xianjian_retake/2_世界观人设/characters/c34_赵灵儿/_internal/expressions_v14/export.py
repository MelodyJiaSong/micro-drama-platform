from make import *
import collections
def ff(*args):subprocess.run(['ffmpeg','-loglevel','error','-y','-threads','2','-filter_threads','2',*map(str,args)],check=True)
def locate(i):
 key=name(i)
 f=next((p for p in [w/(key+'.png'),w/(key+'_gpt.png')] if p.exists()),None)
 if (w/'selection.json').exists() and key in json.loads((w/'selection.json').read_text(encoding='utf8')):f=w/(key+'_r2.png')
 assert f,key
 return f
def build():
 audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
 ev=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'expressions_v14'in v]
 rec=[];used={sha(base)}
 out=w/'pack';out.mkdir(exist_ok=True)
 shutil.copyfile(base,out/'source.png')
 for i in range(10):
  f=locate(i)
  x=[r for r in ev if Path(r['target'])==f and r['operation']in ('image_gen','image_fetch.create')][-2:]
  assert x[0]['event']=='request' and x[1]['event']=='result' and x[0]['request_id']==x[1]['request_id']
  assert [v['sha256']for v in x[0]['request']['references']]==[sha(base)]
  if x[0]['operation']=='image_gen':assert x[1]['response']['returncode']==0
  else:
   data=json.loads(f.with_suffix('.job.json').read_text(encoding='utf8'))
   assert data['hash']==sha(f) and data['status']=='stored'and data['gid']==x[1]['response']
  assert sha(f)not in used;used.add(sha(f))
  with Image.open(f)as im:
   im.verify();print(name(i),im.size)
   assert .64<im.width/im.height<.7 and im.width>700
  rec.append(dict(id=name(i),source=sha(base),image=sha(f),size=list(im.size),provider=x[0]['provider'],request=x[0]['request_id']))
  shutil.copyfile(f,out/(name(i)+'.png'))
 print(collections.Counter(x['provider']for x in rec))
 save(w/'check.json',dict(images=rec,selection=False))
 ff('-start_number',11,'-i',out/'LY%02d.png','-vf',"scale=440:660,setsar=1,crop=440:474:0:0,tile=5x2:padding=6:margin=6:color=0xf4f3ef",'-frames:v',1,'-q:v',1,out/'overview.jpg')
 ff('-i',out/'overview.jpg','-vf','scale=1120:-2','-q:v',1,w/'grid.jpg')
 if locate(2).stem=='LY13_gpt':brief[2]=('侧眸 · 会意','')
 if locate(6).stem=='LY17_gpt':brief[6]=('斜侧 · 细听','')
 template=(w.parent/'expressions_v13/compare.html').read_text(encoding='utf8')
 html=template.replace('赵灵儿 · 新脸试妆','赵灵儿 · 白衣试镜').replace('第九轮','第十轮').replace('眉眼之间','白衣玉簪').replace('%%labels%%',json.dumps([x[0] for x in brief],ensure_ascii=False)).replace('String(k+1)','String(k+11)').replace('LY.zip','LY11-20.zip').replace('十张总览','十张总览').replace('点缩略图切换，点大图看全幅。','点缩略图切换，点大图看全幅。原图与新图用相同的裁切范围。')
 html=html.replace('</style>',""".pic,.pic:first-child{aspect-ratio:1.13;background:#d9d5cf}.pic img,.pic:not(:first-child) img,.pic:first-child img,.grid img{object-position:50% 0%;object-fit:cover}.grid img{aspect-ratio:1.04}.viewer.full .pic{aspect-ratio:2/3}.viewer.full img{object-fit:contain}.nav .pager{gap:12px}.nav button.active{background:#184957;color:white}.pic .label{pointer-events:none}.viewer button{outline-offset:-2px}
 @media(max-width:700px){.pic,.pic:first-child{aspect-ratio:.9}.nav .pager{gap:6px}.pic .label{font-size:11px}.nav{justify-content:space-between}.viewer{position:sticky;top:0;z-index:5}.nav{background:#f4f2ed}.nav .pager button{font-size:14px}.nav a{font-size:13px}}
 </style>""")
 html=html.replace('<a id="single"',"""<div class="pager"><button id="full">看全幅</button><button id="swap">按住看原照</button></div><a id="single" """)
 html=html.replace('</script>',"""const viewer=document.querySelector('.viewer')
 q('full').onclick=()=>{let on=viewer.classList.toggle('full');q('full').textContent=on?'看五官':'看全幅';q('full').classList.toggle('active',on)}
 q('swap').style.touchAction='none'
 q('swap').onpointerdown=e=>{e.preventDefault();q('swap').setPointerCapture(e.pointerId);q('current').src='source.png';q('name').textContent='原照 · 白衣玉簪';q('swap').classList.add('active')}
 q('swap').onlostpointercapture=()=>{pick(i);q('swap').classList.remove('active')}
 </script>""")
 (out/'index.html').write_text(html,encoding='utf8')
 with zipfile.ZipFile(out/'LY11-20.zip','w')as z:
  for i in range(10):z.write(locate(i),name(i)+'.png')
 with zipfile.ZipFile(out/'LY11-20.zip')as z:
  assert len(z.namelist())==10 and not z.testzip()
  for i in range(10):assert z.read(name(i)+'.png')==locate(i).read_bytes()
 for place in ([] if 'draft' in sys.argv else [dest,web]):
  place.mkdir(exist_ok=True,parents=True)
  for f in out.iterdir():
   shutil.copyfile(f,place/f.name);assert sha(f)==sha(place/f.name)
if __name__=='__main__':build()

