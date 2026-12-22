from build import *
base=d/'README.md'
doc=ep/'README.md'
def url(n):return host+link(n)
def tm(t):
    s=round(t)
    return f'{s//60:02}:{s%60:02}'
data=read(w/'audit.json')
timing=data['manifests']
web=read(w/'web.json')
for e in web:
    assert e['digest']==timing[str(e['n'])]['sha256']==sha(board(e['n'])/'audio_preview.json')
assert len(web)==10
lines=['**故事板 v3 · 共 51 分 35 秒**　每集可以按场或按镜跳转，使用上一集、下一集连看。EP04 起页面右上角提供新增分镜下载。EP07 另有道具、场景和实机考据合包。','',
'| 本机审看 | 对应剧情 | 时长 | 镜头 | 转折 |','| --- | --- | ---: | ---: | --- |']
for n in range(1,11):
    a,b=ranges[n]
    region=f'S{a}–{b}' if n<4 else 'S44–47、G048–052' if n==4 else f'G{a:03}–{b:03}'
    i=timing[str(n)]
    lines.append(f"| [EP{n:02} · {names[n]}]({url(n)}) | {region} | {tm(i['duration'])} | {i['shots']} | {turns[n]} |")
lines+=['','前 47 场保留已有听审轨，EP02 的 S19 第 2–4 镜及 S20 第 5 镜仍缺人声。G048 起用游戏原曲和改编字幕，时长按读对白与看反应所需的时间重新剪排。字幕包含节录、整句和少量改写。游戏内的对白、走位和地图可从镜头下方的实机对照查阅。','',
'**从游戏里留下的细节**','','- **回家**　开包后两次找大娘，她都只说“去吧……路上小心”。镜头留在她扶着柜台的手上。下一镜逍遥喊自由，读完手卷又回头，最后回到空柜台上的白巾。手卷随包袱交给逍遥，信上没有特指定为母亲执笔。','- **这回是真的**　第一次折返后再找月如，只有一声“哼”。第二次远处传来叫声，先让灵儿停步。还魂咒后两人都倒下，天色变了才醒。','- **一支银钗**　同一段试走中，钱由 816 文变 796 文，又变 396 文。糖葫芦花 20 文，银钗从 420 文让到 400 文。另一路人说这已经是第五次招亲。把买菜童的忘词放在买钗之前，呼应逍遥的失忆。','- **比武招亲**　家仆喊了半句加油就改口，怕小姐一直赢下去。月如临动手还记得昨天的剑伤。先留出这一下停顿，才接擂台的胜负。西厢房说完明早再去逛街，接夏竹指路与后园赏月。','',
'**审看范围**　复玩使用独立存档，苏州支线和擂台来自不同进度。十集故事板共 119 场、660 镜。G048–119 新绘 261 个画面，另有道具、场景调度和空景各 9 张。原定妆按场复用，苏州后园衣装为候选设计。演剑、林中交手与擂台均为静态关键构图，尚未设计完整动作。未出正式视频，未独立审片或锁片。','',
'## 旧版对照 · v2','']
old=doc.read_text(encoding='utf8')
if '## 旧版对照 · v2' not in old:doc.write_text(old.replace('## 当前分集审看\n\n','## 当前分集审看\n\n'+'\n'.join(lines)+'\n',1),encoding='utf8')
old=base.read_text(encoding='utf8')
if '故事板 v3 · 51 分 35 秒' not in old:
    top,rest=old.split('**[从 EP01 开始审看]',1)
    base.write_text(top+f'**[从 EP01 开始审看]({url(1)}) · [新 EP07《回家》]({url(7)}) · [十集分集表与实机细节](episodes/ep01/README.md#当前分集审看)**　故事板 v3 · 51 分 35 秒。仙灵岛求药、破阵和初遇已合并。十集从余杭客栈走到苏州林家后园，保留逐场和逐镜导航。\n\n**旧版 v2**\n\n**[从 EP01 开始审看]'+rest,encoding='utf8')
print('checked and linked',len(web))
