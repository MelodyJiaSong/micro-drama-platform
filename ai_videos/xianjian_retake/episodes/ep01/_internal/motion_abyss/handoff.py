from pathlib import Path
import sys,json
w=Path(__file__).parent;sys.path.insert(0,str(w.parent/'s1_summit'))
from sluice_assets import *
w=Path(__file__).parent
reel=ep/'previews/abyss_review_s1';dest=ep/'previews/block_dream_v3'
anchor='http://127.0.0.1:8766/episode-preview?path='+rel(reel)+'&audio=1&view=motion'
for folder in [reel,ep/'previews/abyss_review_s1_s6',ep/'previews/abyss_photo_review']:
 path=folder/'audio_preview.json';a=read(path);study=a['motionStudy']
 study.update(label='开场白模',fps=24,archive=rel(reel/'opening-motion.zip'),images=read(dest/'preview.json')['images'],description='白衣人双脚御剑，绿袍鬼婆凌空追击。两镜在水帘处衔接。点数字暂停到对应动作，可以逐帧看。')
 compact(path,a)
md=drama/'README.md';s=md.read_text('utf8')
if '## 复杂动作戏的白模审看' not in s:
 s=s.replace('## 第一场 · 石林追影','''## 复杂动作戏的白模审看

开场追逐、酒剑仙教御剑术，以及需要连续走位、避障、交锋或兵器配合的动作戏，先做可修改的白模视频。每版放进「3_影视改编」的预览页，保留上版对照。普通对白、起床和密道开合沿用故事板与道具卡。

1. 先静音看全段。观众能看见威胁从哪里来、人物为什么转向、兵器何时受力，以及动作留下什么后果。看不懂就调整动作或机位，不能靠讲解补因果。
2. 在落脚、发力、让路、接触和收势处逐帧核对。检查站位、视线、握持、遮挡、惯性和空间连续。带声连看一遍，再根据导演反馈修改白模。没有固定轮数。
3. 导演明确认可当版动作后，记录文件版本和确认范围，再准备 Seedance 正式生成。修改轨迹、时长或相机后重新审。旧成片授权不转作新白模认可，白模认可也不替代正式出片确认。
4. 交给模型的动作视频保持干净无声。表演、人物与实拍光线由定妆、实物道具和真实场景参考控制。真人故事板、连播配乐、标注和审看截图留在审片页。

**酒剑仙教御剑术（S58）**　等导演逐步指导。整次演示限一条连续 30.00 秒长镜头。按 24 fps 制作时为第 1 至 720 帧。一台连续相机，一次连续演示，出剑、行剑、回剑与逍遥的反应都在同一时空内完成。不得用切反打、遮挡拼接、闪白或重复补帧凑时长。旧版 35.75 秒白模已退回，不能裁短冒充新版，也不作为生成参考。

## 第一场 · 石林追影

[当前开场白模]('''+anchor+''')　[逐段看动作与新剑](http://127.0.0.1:8766/episode-preview?path='''+rel(dest)+''')　[本轮修订说明](episodes/ep01/previews/block_dream_v3/开场动作与实拍.md)

本轮只审梦境 A、B 两镜，尚未开始新一轮正式生成。白模中只有逍遥踩剑，鬼婆独自飞行。卧房改用床尾内藏暗扣、齐平木板和一根竖杆。上版的外露铜钮、梯子和朱柄剑仅作历史对照。
''')
 s=s.replace('[开场梦境](','[早期静帧版 · 留档](').replace('在「3_影视改编」内切换故事板和模型参考','在「3_影视改编」内切换故事板、模型参考和开场白模')
 md.write_text(s,'utf8')
md=ep/'README.md';s=md.read_text('utf8')
if anchor not in s:
 s=s.replace('## 当前分集审看','## 当前分集审看\n\n[第一场 · 开场动作白模 · 待审]('+anchor+')　[动作戏制作要求](../../README.md#复杂动作戏的白模审看)').replace('[第一场 · 木头剑 · 追逐版 v4，02:04]','[旧版存档 · 木头剑 · 追逐版 v4，02:04]').replace('。本次只看第一场。下表中的整集预览仍用前一版。','。下表中的整集预览仍用前一版。')
 md.write_text(s,'utf8')
teach=ep/'previews/block_teach_v1/preview.json'
t=read(teach)
if not t['title'].startswith('已退回'):
 shutil.copy2(teach,w/'_internal/before/teach.json')
 t.update(title='已退回 · 十里坡御剑术旧白模',tagline='本页只保留旧版 35.75 秒。待导演指导的新方案要求 30 秒一镜到底。旧版不可上传或作为后续动作参考。')
 for x in t['items']:x.update(note='已退回，保留记录。',flag='redo')
 save(teach,t)
save(drama/'_internal/motion_reviews.json',dict(scope='xianjian_retake',direction=rel(drama/'README.md')+'#复杂动作戏的白模审看',reviews=[dict(scene='s1',status='awaiting_director',approved=False,revision=rel(w/'review.json'),shots=[dict(id=k,frames=n,fps=24,sha256=sha(dest/(k+'.mp4')))for k,n in [('A',468),('B',359)]]),dict(scene='s58',status='waiting_for_director_blocking',approved=False,shots=1,seconds=30,fps=24,frames=720,cuts=0,retired=rel(teach.parent))]))
print('ready')

