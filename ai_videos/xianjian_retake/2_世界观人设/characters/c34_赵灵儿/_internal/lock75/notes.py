from publish import *
t=read(w/'release.json')['totals']
folio='http://127.0.0.1:8779/linger8/card/'
other='http://127.0.0.1:8779/linger9/'
for f in [show/'README.md',ep/'README.md']:
 body=f.read_text(encoding='utf8')
 if '故事板 v6' in body:continue
 if f.parent==show:
  line=next(x for x in body.splitlines()if '故事板 v5' in x)
  head=line.split('**　故事板 v5')[0].replace('_arc_v5','_arc_v6')+f'**　故事板 v6 · 51 分 35 秒。[赵灵儿 ZL75 试镜与出镜分镜]({folio})。十集沿用原有声轨和场镜定位。'
  body=body.replace(line,head+'\n\n**旧版 v5**\n\n'+line,1)
  body=body.replace('赵灵儿 ZL60]','赵灵儿 ZL75]').replace('灵儿采用 ZL60 定版原照和正侧背三视图，ZL10 的转身试镜仅供历史对照。','灵儿采用 ZL75 原照，正侧背全身图取自同一条七秒试镜。')
 else:
  first=body.index('**故事板 v5');end=body.index('**赵灵儿 · ZL60**')
  intro=body[first:end].replace('_arc_v5','_arc_v6').replace('cast_v5.zip','cast_v6.zip').replace('故事板 v5','故事板 v6')
  intro+=f"""**赵灵儿 · ZL75**　[人物卡]({home}) · [试镜与出镜分镜]({folio}) · [定妆和分镜下载]({folio}ZL75.zip)

灵儿从 EP03 登场。EP03–10 共更新 {t['unique']} 张分镜，覆盖 {t['changes']} 个画面位置，包含背影与过肩镜头。{t['refs']} 个镜头的参考栏可查看 ZL75 原照和试镜全身照。试镜与图片统一以第七轮 ZL75 为唯一输入图，未借用旧版影片和声样。多人场面按文字调度重画，配角长相与布景可能和相邻镜头略有出入。

**核对范围**　十集在浏览器逐镜定位并解码全部 {t['frames']} 个画面，核对场次跳转、音频起播、字幕时间和分镜下载包。逐集比对音轨与 v5 一致。未重新逐句听审。此版供导演审看。

## 旧版对照 · v5

"""
  body=body[:first]+intro+body[first:]
 put(f,body)
f=li/(role+'.md')
body=f.read_text(encoding='utf8')
if folio not in body:put(f,body+f"""
## 分镜审看

[全部出镜分镜与时间]({folio}) · [仙灵岛]({host+link(3)}) · [既不回头]({host+link(4)})

## 独立试妆

[第九轮 · 白衣玉簪原照与十种神态]({other}) 供选角比较，剧中继续采用 ZL75。
""")

