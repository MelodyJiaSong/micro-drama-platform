from common_s import *
from playwright.sync_api import sync_playwright
from viewer import ask
out=work/'rain'
out.mkdir(exist_ok=True)
review=ep/'previews/storm_review_s1/audio_preview.json'
def refs():
 files={r['path']:r['key']for g in s1list['groups']for r in g['refs']if r['kind']=='image'}
 with sync_playwright()as pw:
  br=pw.chromium.launch(channel='chrome')
  page=br.new_page(viewport={'width':1180,'height':1270})
  html='<meta charset="utf-8"><style>*{box-sizing:border-box;margin:0}body{display:grid;grid-template-columns:repeat(4,1fr);background:#1e2020;color:white;gap:5px;font:14px Microsoft YaHei}img{width:100%;height:174px;object-fit:contain;display:block}</style>'
  for file,key in files.items():html+='<div><img src="'+(root/file).as_uri()+'">'+key+'</div>'
  f=out/'refs.html';f.write_text(html,encoding='utf8')
  page.goto(f.as_uri());page.wait_for_function('()=>Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)')
  page.locator('body').screenshot(path=str(out/'refs.jpg'),type='jpeg',quality=94);br.close()
if __name__=='__main__':
 refs()
 q='你是本轮唯一独立冷眼观众。下面是第一场完整的八段拍摄稿，附件是本次人物、场景和道具参考。请仅读这些材料。看完自己判断是否理解人物、动作因果、转场、情感与对白，有没有硬伤或影响本次出片必须改的地方，愿不愿意看下去。只评故事分镜，不声称看过成片。请用中文给出通过或不通过的结论、具体证据和必改项（没有就写无必改），350字以内。不要调用工具，勿读写文件。\n'
 ask('rain_audience',q+'\n\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in groups),[out/'refs.jpg'])

