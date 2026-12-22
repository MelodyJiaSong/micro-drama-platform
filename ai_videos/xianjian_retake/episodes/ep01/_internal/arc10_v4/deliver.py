from review import *
from collections import Counter
navfile=chars.parent/'_internal/review_navigation.json'
doc=ep/'README.md';base=d/'README.md'
reports=read(w/'validated1_10.json')
assert len(reports)==10
online=read(w/'web1.json');assert len(online)==10
assert len(read(w/'gallery_web.json'))==len(roles)==68
assert all(take(k) for k in cases)
actors=read(w/'cast.json')
assert sum(r['count']for r in actors)==604
for t in actors:assert [sha(Path(q))for q in t['pics']+[t['video']]]==t['digests']
details=[];s=Counter();assets=Counter()
for q,b in zip(reports,online):
 n=q['ep'];mf=board(n)/'audio_preview.json';a=read(mf)
 frame=read(w/f'through{n}.json')
 assert sha(mf)==q['manifest']==b['digest']==frame['sha']
 assert len(frame['images'])==q['frames']
 assert sha(Path(a['audio']))==q['sound']==read(w/f'compare{n}.json')['sha']
 assert b['n']==n
 s.update({k:q[k]for k in ['scenes','shots','frames','dialogue','seconds']})
 for r in read(w/f'mix{n}.json')['takes'].values():
  f=Path(r['path']);assert sha(f)==r['sha']
  assets['人物原声'if f.name=='sample.wav'else 'ElevenLabs'if '_el' in f.as_posix()else '即梦']+=1
 t=round(q['seconds'])
 details.append(f"| [EP{n:02} · {a['title'].split(' · ')[-1]}]({host+link(n)}) | {t//60}:{t%60:02} | {q['shots']} | {q['dialogue']} | {a['tagline']} |")
assert s['dialogue']==604 and s['frames']==808
print(s,assets)
save(w/'release.json',dict(totals=s,newVoice=assets,cast=len(actors),review='分镜预览。前六集的回放与后四集的回放均精确比对每个画面事件。转写对照加关键片段抽听，非整集逐字人审。',exceptions=['EP02 重混的 407–512 秒单独转写，其余沿用未换词的原轨核验','EP03 仙灵洞天已重录，混音转写为心灵洞天，回听正确','EP09 重新截取的四条试镜原声复查分别命中','EP10 别挤啊转写作别急啊，回听为挤','EP06 唔我识别为嗯我，EP07 两处笑声被转写省略，均已回听']))
z=media(board(7)/'cast_v4.zip')
text=['**故事板 v4 · 51 分 35 秒**　十集共 119 场、660 镜、604 句有声对白。另有 12 条破阵提示、碑文、包袱清单和书信等画面文字。每集可以按场或按镜跳转。','',f'[按集查找 68 位说话人物](http://127.0.0.1:8779/) · [下载三视图和试镜视频]({z})。解压后打开 index.html 可离线审看人物。EP07 页面同时提供场景、道具与实机考据。','','| 整集审看 | 时长 | 镜头 | 有声对白 | 情节 |','| --- | ---: | ---: | ---: | --- |',*details,'','**核对范围**　808 次画面切换与停留都在浏览器中逐项定位、解码。273 个镜头画面重绘或补画，另有 340 张画面从高分辨率原稿重新导出。音轨按句对照远程转写，另回听了缺声处和读音疑点。字幕中的笑声、语气词和同音字在转写中有出入。','',f'补齐 307 句人声，其中即梦 {assets["即梦"]} 句、ElevenLabs {assets["ElevenLabs"]} 句、角色试镜原声 {assets["人物原声"]} 句。另补录 EP03 的“仙灵洞天”。同一角色跨片段可能有音色差异，仍是听审版本。试镜视频用于人物审看，正片尚未制作。','','## 旧版对照 · v3','']
for file in [navfile,doc,base]:
 backup=w/('before_'+file.parent.name+'_'+file.name)
 if not backup.exists():shutil.copyfile(file,backup)
old=doc.read_text(encoding='utf8')
if '## 旧版对照 · v3' not in old:doc.write_text(old.replace('## 当前分集审看\n\n','## 当前分集审看\n\n'+'\n'.join(text)+'\n',1),encoding='utf8')
old=base.read_text(encoding='utf8')
if '故事板 v4 · 51 分 35 秒' not in old:
 top,body=old.split('**[从 EP01 开始审看]',1)
 base.write_text(top+f'**[从 EP01 开始审看]({host+link(1)}) · [十集目录与校验范围](episodes/ep01/README.md#当前分集审看) · [68 位人物试镜](http://127.0.0.1:8779/)**　故事板 v4 · 51 分 35 秒。604 句对白已配音，保留原游戏场次与逐镜定位。\n\n**旧版 v3**\n\n**[从 EP01 开始审看]'+body,encoding='utf8')
nav=read(navfile)
for row in nav['scenePreviews']:
 for n in range(1,11):
  if row['path']==rel(p/f'ep{n:02}_arc_v3'):row['path']=rel(board(n))
assert sum(r['path'].endswith('_arc_v4')for r in nav['scenePreviews'])==10
navfile.write_text(json.dumps(nav,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
