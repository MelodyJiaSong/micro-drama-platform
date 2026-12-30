"""把有声审看放在当前版本入口。原页面完整保存在本集，旧剪仍可访问。"""
from edition import *
import shutil
from readthrough import public
def entrance():
 root=P/'board_voiced';intro='## 第一集 · 风雪惊变 · 配音审看'
 part=get(root/'preview.json');u=public(root);q=V/'qc'
 assert sha(root/'preview.json')=='f393b62942f6e36a20bf8a78e3f9ab9a60437b5e5f2513708bce9b551b8a1f59'
 assert len(part['items'])==215 and part['sha256']==sha(root/'board.mp4')
 for test in ('browser','seeks','playback','reel','pair'):assert (q/('board-G-'+test+'.json')).is_file()
 for f,expected,pre in [(E/'README.md','0d3c13716080c99ad56ec447bca03460bf6967758e93339dd1ab13acbf43dc3b',''),(D/'README.md','0149e690e298f062274be99c99bc54db96964a54438031bb6afbdbc2058e318e','episodes/ep01/')]:
  old=f.read_text('utf8')
  if intro in old:continue
  assert sha(f)==expected
  raw=V/'docs'/('剧页-E.md'if pre else '分集-E.md')
  raw.parent.mkdir(parents=True,exist_ok=True)
  if not raw.is_file():shutil.copyfile(f,raw)
  assert sha(raw)==expected
  before,other=old.split('## 第一集 · 风雪惊变 · 第三剪',1)
  lead=f"""{intro}

**[播放有声故事板]({u})**　[白模对看]({u}&view=geometry)　[逐句听配音]({pre}cue/配音审听.html)　[下载整集混音]({pre}cue/第一集_完整配音试听.m4a)

12 分 31 秒，31 场 215 镜。13 个角色共 207 句对白，由媒体生成服务的 SeedAudio 1.5 录成。保留原语速，另混入动作声、环境和配乐。故事板使用逐镜独立生成的高清静帧，原图 1672 × 941，成片按 1920 × 1080、24 帧播放。白模仍为上轮机位和动作。未提交 Seedance。

[离线故事板]({pre}previews/board_voiced/board.mp4)　[并排审看]({pre}previews/board_voiced/pair.mp4)　[无声白模]({pre}previews/board_voiced/white.mp4)　[逐角色干声]({pre}cue/第一集对白/)　[带说话人的字幕]({pre}_internal/v3/dialogueH-cc.srt)

第一遍可先跟着饭桌上的对话，看看张十五、郭啸天、杨铁心和曲三怎样相识。再听 07:05 的密谈，看看 09:58 官道上谁在救谁。独立观众听完了全片，按时间抽看约 504 帧。首看时这两段容易混淆人物，下一轮会专门处理。详见[独立观众意见]({pre}_internal/v3/qc/voiced-viewer/最终复核.md)、[改编研究]({pre}改编研究.md)和[声音审看与出处]({pre}cue/声音审看与出处.md)。

---

## 前版对照 · 第三剪未配音版

以下记录保留当时的审看条件。"""
  write(f,before+lead+other)
  print(rel(f),sha(f))
if __name__=='__main__':entrance()
