from shelf import *
from specialfilm import rewrite
def docs():
 home=show/'README.md'
 top=home.read_text(encoding='utf8')
 if 'linger15/episodes.html'not in top:
  a,b=top.split('\n\n',1)
  put(home,a+f'\n\n**[十集故事板 v7]({direct}episodes.html)**　[赵灵儿 · LY45 人物卡]({direct}) · [从 EP01 开始]({host+link(1)}) · [68 位说话人物](http://127.0.0.1:8779/)　十集共 51 分 35 秒，沿用原配音与场镜时间。\n\n**旧版 v6**\n\n'+b)
 f=ep/'README.md';s=f.read_text(encoding='utf8')
 if 'linger15/episodes.html'not in s:
  x=s.index('**故事板 v6');y=s.index('**赵灵儿 · ZL75**',x)
  intro=s[x:y].replace('v6','v7')
  add=f"""**赵灵儿 · LY45**　[人物卡]({direct}) · [十集目录与逐镜看图]({direct}episodes.html) · [下载定妆包]({direct}LY45.zip) · [下载 117 张出镜分镜和时间表]({direct}LY45-boards.zip)

灵儿从 EP03 登场。EP03–10 的 130 个画面位置使用 117 张新版分镜，130 个镜头的参考栏收录 LY45 正面与双侧面、全身三视图。旧转身视频作为历史试镜，原有声轨保留。EP03 另有[风咒与初遇]({host}/episode-preview?path={rel(p/'ep03_breeze_ly45')})与[原时长连看]({host}/episode-preview?path={rel(p/'ep03_island_ly45')})，两版按自己的剪辑时间定位。

**核对范围**　十集已在浏览器逐个定位并解码 808 个画面，检查场镜跳转、音频起播、字幕显示和分镜下载包。逐集核对声轨文件、字幕与时间点，和 v6 一致。没有重新逐句听审。仅供审看。

## 旧版对照 · v6

"""
  put(f,s[:x]+intro+add+s[x:])
 f=ep/'EP03-review.md';s=f.read_text(encoding='utf8')
 if 'ep03_island_ly45'not in s:
  def line(name,title):
   m=read(p/name/'preview.json')
   return f'| {title} | [网页审看]({host}/episode-preview?path={rel(p/name)}) | [本机视频]({Path(m["video"]).relative_to(rel(ep)).as_posix()}) | {clock(m["duration"])} |'
  rows=[]
  for v in s.splitlines():
   if '/first_meeting_zl75)' in v:v=line('first_meeting_ly45','桃花泉边 · LY45 原时长版')
   if '/ep03_island_full)' in v:v=line('ep03_island_ly45','仙灵岛 · LY45 原时长版')
   rows.append(v)
   if v.startswith('|---') and 'ep03_breeze_ly45'not in s and len(rows)<15:
    rows+=[line('ep03_breeze_ly45','**风咒与初遇 · LY45 连看**'),line('ep03_spring_ly45','桃花泉边 · LY45')]
  put(f,'\n'.join(rows)+'\n')
 for name in ('ep03_forest_blade','ep03_rescue_v2','ep03_spring_game','ep04_lotus_path','ep04_lotus_cinema'):
  def redirect(m):
   for x in m['navigation']:
    x['href']=rewrite(x['href'])
  updateobj(p/name/'preview.json',redirect)
if __name__=='__main__':docs()
