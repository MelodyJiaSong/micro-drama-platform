# 《仙剑奇侠传》重拍

## Vision（观众体验）

> 第一场想先让人笑这小子拔不出剑，等他拿起白巾时，又舍不得他离开这间客栈。

核心：这只是 G001 的试片假设。婶婶怕他重走父母的路，逍遥把喜欢这个家藏在玩笑里。全剧体验、造型和声音留待用户看过后决定。

## 图片自审

首帧和切镜插图交付前逐图执行[本剧图片自审](_internal/image_review.json)。世界物理审查逐图写证据，待复核的图先补证。出片后还要核对实际接触和受力关键帧。回归案例可查看 [ST2](http://127.0.0.1:8766/evals/dataset/st2)、[ST5](http://127.0.0.1:8766/evals/dataset/st5) 和 [ST13](http://127.0.0.1:8766/evals/dataset/st13)。盲审只给图片和审查要求。

## 正式剪辑

[第一场《木头剑》正式剪辑 v3 · 1 分 40 秒](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/s1_cut_v3)。本机审看，尚未锁片。点进度条可跳到 22 个镜头。李大娘的九条声音参考均为 L4，保留 Seedance 同期表演。开场与客栈用游戏原曲，谈起父母时换入新配乐《床脚那片木楔》。第二场仍是排练版。

## 从游戏到镜头

[李大娘 L4 · 已选原声](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c2) · [三位住客](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c3) · [醉道士](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6) · [余杭鸟瞰](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=sets&id=town) · [客栈楼层](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=sets&id=inn) · [道具接戏](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=props&id=towel)

本轮覆盖 G001、G002 和两场周边走访。左栏「0_游戏素材与调研」可按关卡查实录。「1_资产库」收录 [23 位人物](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=library&kind=characters)、[11 件道具](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=library&kind=props) 和 [19 处场景与规划图](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=library&kind=background)。其中木鞋、止血草、皮帽与五百文的外形是剧版补充设计，实机截图只确认物品、金额及拾取位置。点「3_影视改编」下的[故事板与预览](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=board)可连看两场。

前两场有台词的三人和补采时开口的醉道士都有 9:16 Seedance 真人原声试镜。[李逍遥](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c1) 和 [李大娘](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c2) 保留初选 X28、S33 的服装，三视图按实机校正。[苗人头领](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c3) 在第二场的 3 句已采用 H5。人物试镜保留 Seedance 原声。选卡内「逐句对白」可回到对应镜头。后续每采一场，制片会话核对实机署名、补采截图、分镜和对白时间表。新增有对白的角色自动补一条几秒的 9:16 Seedance 原声试镜，复用已有合格视频。无署名系统提示和只为选角拟的试音句不计入对白。补采说话人写入对应 scout/record.json 的 speaker，入卡后在仓库根目录运行 `python ai_videos/xianjian_retake/2_世界观人设/characters/_internal/check_speakers.py` 核对。

- 逍遥、大娘、头领和醉道士有对话头像。两位随从及街坊的面部含推定，摊位称呼按剧版工作名管理。醉道士的讨酒试镜仅在人物卡展示。李大娘新拍的 L3、L4 均未上传声音参考，可在卡内看表演或只听声音。李大娘选用 L4。第一场第 17 镜在排练版中暂用旧声。头领在试剪里使用已选定的 H5。
- 井台、店门与楼梯由实机定位。鸟瞰按两块游戏地图的相邻关系衔接，方向用于拍摄调度。客房分间、背墙和遮挡处是美术设定。
- 看图优先核对白色发带、掌柜低髻、三客衣帽与道士的胡须。接戏看右肩白巾、床脚暗板、红绳钱袋、门口的坐姿。反馈请带场号、镜号与卡名。

## 看两场试剪《木头剑与五百文》

[从河埠开始](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1) · [只看第二场](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1&scene=s2&shot=st1) · [两场故事板](http://127.0.0.1:8766/storyboard-preview?path=ai_videos/xianjian_retake/episodes/ep01) · [整集听对白](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01&audio=1) · [看正侧背与空景](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/yuhang_v3&audio=1&focus=design)

第一关「余杭镇」。早晨，婶婶问逍遥会不会也一去不回。他拿一顿饭当承诺。出了卧房，又有人拿五百文换走他一句保证。等到看清门槛上的那个人，刚才的好心情已经不在了。

- [李逍遥 X28 · 6 秒](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/c1-1_X28/c1-1_X28_turntable.mp4)　[正侧背](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c1_李逍遥/views/c1_李逍遥_views.png)　[人物卡](2_世界观人设/characters/c1_李逍遥/c1_李逍遥.md)
- [李大娘 S33 · 7 秒](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c2_李大娘/c2-1_S33/c2-1_S33_turntable.mp4)　[正侧背](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/2_世界观人设/characters/c2_李大娘/views/c2_李大娘_views.png)　[人物卡](2_世界观人设/characters/c2_李大娘/c2_李大娘.md)

[本集说明](episodes/ep01/README.md) · [读故事](episodes/ep01/木头剑.md) · [第二版离线试片包](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_g002_v2/G001-G002-review.zip) · [第二版高清镜头册与三视图](http://127.0.0.1:8766/api/media?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_g002_v2/G001-G002-stills.zip)

两场共 2 分 28.39 秒。44 镜剪入 60 张不同的静帧，声音带动切换。先看第 13、14 镜的原声对答，再判断其他对白像不像同一对婶侄。这一版供选角和剪辑审阅，正片动态镜头还没开拍。

## 实机取材

[第一场卧房 · 74 件](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G001) · [第二场回廊与柜台 · 101 件](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002) · [井巷和码头](http://127.0.0.1:8766/game-capture?drama=ai_videos/xianjian_retake&scene=G002&view=items&category=streets) · [采集与审阅规范](0_research/game_capture/README.md) · [采集交接词](0_research/game_capture/采集提示词.md)

应本轮要求多取一场，G001 和 G002 分开待审。主线停在柜台收到差事、没有与醉汉交谈的位置。客房、厨房、街巷、市集与水岸另用副本走访。续拍从 G002 主线的 2 号存档副本开始。先处理本轮反馈，后续场次按用户指示逐场推进。

## 前一版与范围

[旧版卧房试剪](http://127.0.0.1:8766/episode-preview?path=ai_videos/xianjian_retake/episodes/ep01/previews/g001_v1&audio=1&screen=1) · [首次试拍复盘](0_research/game_capture/试拍复盘.md) · [出片检查清单](production_checklist.md)

本次沿用仙剑项目的需求记录，使用独立重拍目录。旧剧保持归档。原作资料只在本机供研究，选入制作与对外使用另行判断。
