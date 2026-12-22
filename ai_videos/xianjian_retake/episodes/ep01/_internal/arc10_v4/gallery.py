from landed import *
import zipfile,html
from urllib.parse import quote
host='http://127.0.0.1:8766'
webdir=p/'arc_v4_cast'
def board(n):return p/f'ep{n:02}_arc_v4'
def rel(f):return Path(f).resolve().relative_to(root).as_posix()
def media(f):return host+'/api/media?path='+quote(rel(f))
def link(n):return '/episode-preview?path='+rel(board(n))+'&audio=1'
def record(i):
 c=actor(i);f=actual(i);v=views(i);r=read(w/'people.json')[str(i)]
 assert f and f.parent==c
 a=read(w/f'listen/actor{i}.json');m=read(w/f'movies/{i}.json')
 assert m['audio'] and m['seconds']>=4 and max(m['change'])>2 and a['sha']==m['sha']==sha(f) and a['text'].strip(),i
 pics=[v,*[c/'views'/(c.name+'_'+u+'.png')for u in ('front','side','back')]]
 for pic in pics:
  with Image.open(pic)as im:im.verify()
 who=list(dict.fromkeys(q[3].split('（')[0]for q in r))
 name=c.name.split('_',1)[1] if i>=41 else who[0]
 return dict(id=i,name=name,role=' / '.join(who),episodes=sorted(set(q[0]for q in r)),example=r[0][4],line=a['text'].strip(),count=len(r),pics=[rel(j) for j in pics],video=rel(f),digests=[sha(j)for j in pics]+[m['sha']])
def page(data,remote):
 markup=[]
 for rec in data:
  i=rec['id'];ffiles=[*rec['pics'],rec['video']]
  pics=[media(f) if remote else f'c{i}/'+Path(f).name for f in ffiles]
  links=''.join(f'<a target="_blank" href="{host+link(j)}">EP{j:02}</a>'for j in rec['episodes'])
  li=''.join(f'<a target="_blank" href="{x}">{y}</a>'for x,y in zip(pics[1:4],['正面','侧面','背面']))
  alt=rec['role'] if rec['role']!=rec['name'] else ''
  markup.append(f"""<article id="c{i}" data-ep="{' '.join(map(str,rec['episodes']))}"><section><small>C{i:02}　{alt}</small><h2>{rec['name']} <em>{rec['count']} 句</em></h2><nav>{links}</nav>
  <a target="_blank" href="{pics[0]}"><img loading="lazy" alt="{rec['name']}全身三视图" src="{pics[0]}"></a>
  <nav>{li}<a target="_blank" href="{pics[4]}">单独看视频 ↗</a></nav>
  <p><b>试镜原声</b>　{html.escape(rec['line'])}</p><p><b>剧中台词</b>　{html.escape(rec['example'])}</p></section>
  <video controls playsinline preload="none" poster="{pics[1]}" src="{pics[4]}"></video></article>""")
 text="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>仙剑奇侠传 · 十集人物试镜</title><style>
 *{box-sizing:border-box}body{margin:0 auto;background:#f3f0e9;color:#233f39;font:16px/1.65 system-ui;max-width:1100px;padding:0 3% 10%}header{padding-top:38px}h1,h2{font-family:STSong,SimSun,serif;letter-spacing:.04em;margin:0}h1{font-size:clamp(25px,4vw,46px)}small,b,em{color:#936130;font:normal 14px system-ui}nav{display:flex;gap:.4em;flex-wrap:wrap;margin:10px 0}a{color:#166358;text-decoration:none}nav a{background:#e9f1ee;padding:3px 9px;border-radius:4px;font-size:14px}a:hover{text-decoration:underline}aside{background:#f3f0e9;position:sticky;top:0;z-index:1;padding:12px 0;display:flex;gap:12px;align-items:center}select,input{border:1px solid #aec0b6;border-radius:6px;background:#fff;padding:10px;font-size:16px;min-width:0}input{flex:1}article{scroll-margin-top:75px;background:#fff;border-radius:16px;display:grid;grid-template-columns:1.95fr 1fr;gap:20px;margin:1em 0 2em;padding:24px;align-items:center}img,video{display:block;width:100%;object-fit:contain}img{aspect-ratio:1.8}video{background:#1d2525;aspect-ratio:9/16;max-height:64vh;border-radius:6px}p{margin:8px 0}[hidden]{display:none}@media(max-width:620px){article{grid-template-columns:1fr;padding:14px}video{max-height:54vh}aside{gap:5px}select{max-width:110px}}
 </style><header><small>仙剑奇侠传　/　EP01 – EP10</small><h1>人物定妆与试镜</h1><p>点图看全身原图，点播放听角色原声。试镜转写可能有同音误字，剧中台词列出该角色首次开口的内容。</p></header>
 <aside><select id="ep"><option value="">全部集数</option>"""+''.join(f'<option value="{i}">EP{i:02}</option>'for i in range(1,11))+"""</select><input id="find" placeholder="找角色、台词或编号"><output></output></aside>"""+''.join(markup)+"""
 <script>const es=document.querySelector('#ep'),q=document.querySelector('#find'),all=[...document.querySelectorAll('article')];function filter(){let n=0;for(let a of all){a.hidden=(es.value&&!a.dataset.ep.split(' ').includes(es.value))||!a.textContent.toLowerCase().includes(q.value.toLowerCase().trim());if(a.hidden)a.querySelector('video').pause();else n++}document.querySelector('output').textContent=n+' 位'}es.onchange=q.oninput=filter;filter();document.addEventListener('play',e=>document.querySelectorAll('video').forEach(v=>{if(v!==e.target)v.pause()}),true)</script></html>"""
 return text
if __name__=='__main__':
 data=[record(i)for i in ids]
 assert len(data)==len(set(t['digests'][-1]for t in data))==68
 save(w/'cast.json',data)
 webdir.mkdir(exist_ok=True);(webdir/'index.html').write_text(page(data,True),encoding='utf8')
 dest=board(7)/'cast_v4.zip';dest.parent.mkdir(exist_ok=True)
 with zipfile.ZipFile(dest,'w')as z:
  z.writestr('index.html',page(data,False).encode('utf8'))
  for r in data:
   for f in r['pics']+[r['video']]:z.write(f,'c'+str(r['id'])+'/'+Path(f).name)
 with zipfile.ZipFile(dest)as z:assert z.testzip()==None
 print(dest.stat().st_size,len(data))
