from filmcut import *
from collections import Counter
base='http://127.0.0.1:8766/episode-preview?path='+rel(P)+'/'
q=get(V/'selection.json');status=Counter()
for role in get(snd/'v2/roles.json'):
 d=snd/'v2'/f"{role['n']}.json"
 if role['n']==34:status['工作台要求本人确认']+=1
 elif d.exists():status[get(d)['state']]+=1
sound='、'.join(f'{i} 句 {s}'for s,i in status.items())
new=f"""## 第一集 · 第二轮画面试剪

[高清故事板]({base}board_v2)　[混剪实验]({base}cine_v2)　[三维动作复剪]({base}blocking_v2)　[白模]({base}blocking_v2&view=geometry)

本轮仅限第一回，14 场 56 镜，3 分 1 秒。由 v1 的 5 分 18 秒按对白、发力和反应重剪。56 张独立 Codex 剧照均为 1672 × 941。1080p 版本经缩放编码，原幅单独保留。仅有配乐和字幕，未完成配音和音效。没有提交 Seedance。

"""
p=E.parents[1]/'README.md';s=p.read_text('utf8')
if '## 第一集 · 第二轮'not in s:
 s=s.replace('## 第一集试剪',new+'[原幅与旧版对照](episodes/ep01/原幅对照.html) · [审看说明](episodes/ep01/README.md)\n\n## 第一集试剪 v1 · 留存')
 p.write_text(s,'utf8')
p=E/'README.md';s=p.read_text('utf8')
new+="""### 画面与剪辑

- [原幅对照](原幅对照.html)支持逐张打开和下载。第 31 镜改用柴门和拖痕空镜。另有 27 镜采用返修图。v1 的中帧示意和独立首轮画面各自保留。
- [高清故事板](previews/board_v2/board.mp4)只用逐镜独幅电影剧照，加片名、场地提示、对白和配乐。重点看 00:36 夜林、01:10 枪法和 02:05 反缚腾空。八月酒店的雪、夜林的灯火、月相、围村火夜和两处递碗的服装与空间经过返修。部分服饰细节与动作衔接仍有差异。
- [电影混剪实验](previews/cine_v2/cine.mp4)使用同一套画面，另有五段可编辑的 Cycles 道具微距动画和按镜头焦距投影的雪、火星、浮尘。演员仍为静帧。宏观布景、人像、手与道具的运动不具备实拍长镜头的空间连续性。道具或镜头与剧照还存在材质、摆位及光影差异。
- [三维动作复剪](previews/blocking_v2/blocking.mp4)保留原人偶与硬质表面模型，重排动作关键时刻，供比较节奏和表演。切换几何走位可同步查看同一时点。另存[整集无声白模](previews/cine_v2/white.mp4)，按 24 fps 验证整集与分段 4353 帧逐像素一致。动作复剪未解决所有握持、坠落和骑乘接触问题。
- 源文件分别为 [酒盏](_internal/v2/inserts/8/macro.blend)、[铁八卦](_internal/v2/inserts/12/macro.blend)、[两柄短剑](_internal/v2/inserts/27/macro.blend)、[空碗](_internal/v2/inserts/33/macro.blend)、[双戟](_internal/v2/inserts/37/macro.blend)。这些特写只用于混剪。动作人偶、Codex 图和拟提交资料未做逐像素校准。

### 声音状态

"""+f'第一轮核对 44 句，{sound}。均无可交付人声。第 34 镜未获工作台确认，不能代替用户确认或当作已提交。原任务未完成前按原号查询。\n\n'+"""配乐来自第一轮返回的即梦器乐原件，重剪为八段交叉过渡，试听混剪版约 −18.3 LUFS。冲突段偏舒缓。另两条追逐与离别配乐尚待回执。人声、配乐最终取舍、环境与动作音效、远程转写和正式混音仍待完成，不构成音审批准。

### 复核范围

新版三个候选按其各自视频指纹核对 56 组提示与 272 份参考文件，本机管理站取回参考和 56 张剧照后核对 SHA-256。本机 Edge 以 1 倍速连播混剪 181.38 秒，测试记录 4353 帧、0 掉帧。未锁片。未提交或授权 Seedance 视频生成。没有正式出片 prompts.json，正式 shot_pack 同步仍缺上游。当前结论限于本轮作者自检与技术检查。

### v1 原始试剪与布景记录

"""
if '## 第一集 · 第二轮'not in s:p.write_text(s.replace('# 第一集　风雪惊变\n\n','# 第一集　风雪惊变\n\n'+new),'utf8')
