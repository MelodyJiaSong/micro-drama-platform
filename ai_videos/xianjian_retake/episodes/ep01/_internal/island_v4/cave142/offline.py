from src import *
from zipfile import ZipFile
from html import escape
z=read(q/'preview.json')
html="""<!doctype html><html lang="zh"><meta charset=utf-8><title>桃林遇阻 · S38</title><style>body{max-width:1120px;margin:5vh auto;padding:0 4%;background:#122224;color:#f2eee3;font:16px/1.7 system-ui}a{color:#efc597;text-decoration:none}nav{position:sticky;top:0;background:#122224;padding:10px 0;z-index:1}section{padding:55px 0 12px;border-bottom:1px solid #416064}h2{color:#f5cead}video{width:100%;background:black}main{display:grid;grid-template-columns:1fr 1fr;gap:16px}img{width:100%;object-fit:contain;background:#24393b}aside{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;font-size:14px}aside img{height:105px}article{white-space:pre-line;padding:14px;background:#203638}small{color:#b9d2ce}@media(max-width:700px){aside{grid-template-columns:repeat(3,1fr)}main{display:block}}</style><h1>仙灵岛 · 桃林遇阻</h1>EP03　 /　 S38　 /　 16 镜　 /　 33.75 秒　 /　 Blender 142<p>全场带声音。下方单镜静音循环，右侧为位置图。每镜拟拍 4 秒，实际剪入时长见镜号旁标记。黄果、鼠儿果、鲜草、蓝衫与簪子以动作示意与文字为准，未配独立实拍图。</p><video src="orchard.mp4" controls preload=metadata></video><nav>"""
groups=z['seedance']['groups']
html+='　'.join(f'<a href="#{x["id"]}">{x["id"]}</a>'for x in groups)+'</nav>'
for n,(x,item) in enumerate(zip(groups,z['items']),1):
 gid=x['id'];folder='_internal/'+gid;root=q/folder;prompt=escape((root/'prompt.txt').read_text('utf8'))
 html+=f"""<section id="{gid}"><h2>{n:02}　{x['title']}　<small>{item['t']:.2f}–{item['end']:.2f} 秒</small></h2><main><video controls loop muted preload="none" poster="{folder}/pose.jpg" src="{folder}/motion.mp4"></video><a href="{folder}/upload/image6.png"><img src="{folder}/upload/image6.png"></a></main><p>{item['detail']}</p><aside>"""
 for f in x['inputs']:
  path=Path(f['path']).relative_to(q).as_posix()
  html+=f'<a href="{path}" title="{f["role"]}">'+(f'<img loading=lazy src="{path}">' if f['kind']=='image' else '▶ ')+f'{f["tag"]} · {f["name"]}</a>'
 html+=f'</aside><details><summary>查看完整提示词</summary><article>{prompt}</article></details><a href="{folder}/prompt.txt">提示词原文</a>　<a href="{folder}/manifest.json">文件清单与 SHA-256</a></section>'
(q/'index.html').write_text(html+'</html>','utf8')
out=q/'S38_142.zip'
with ZipFile(out,'w') as dest:
 for file in [q/'index.html',q/'orchard.mp4',q/'preview.json',*(q/'_internal').rglob('*')]:
  if file.is_file():dest.write(file,file.relative_to(q).as_posix())
with ZipFile(out) as dest:
 assert dest.testzip()==None
 print(len(dest.namelist()),out.stat().st_size)
for x,(_,lo,hi,_) in zip(groups,cuts):
 file=q/'_internal'/x['id']/'motion.mp4'
 assert int(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',file]))==hi-lo+1
print('16 clip lengths passed')
