---
worker_id: t21_visual_259
stage: 6
role: validator
status: complete
blockers: [EN_V05_CHINESE_LABEL]
confidence: medium
---

# 英文版画内文字本地化局部审查

独立 Codex 审稿，2026-12-06。已读 `edu_videos/tansuo/README.md` 第三季 Vision：跟随两人进入胃黏膜，理解细菌生存、疾病关系、联合治疗及复查；症状不能代替检测，感染不等于必然患癌。此次只检查实际画面中的中文残留、乱码及不一致画内术语，没有重做既有构图／字幕排版审查，没有改素材、听声音或看连续动态。

## 结论

发现 1 项本地化必改：V05 在全片 58.898 秒仍有中文「黏液」，同镜 54.440 秒已显示英文 “Mucus”，形成同一标签的中英切换。当前文件不能记为画内文字已全英文。

其他已看取样中，没有发现第二处可可靠辨认的中文残留、乱码或相互冲突的英文画内术语。该结论只覆盖取样，不能保证未抽到的时刻没有其他标签。

## 可定位问题与最小建议

坐标以单帧 1280×720、左上角为原点，格式为 `(x1,y1,x2,y2)`；人工估读，实施前须在对应编码／源片定位。

| 编号／位置 | 实际可见字与区域 | 最小本地化建议 |
|---|---|---|
| `EN_V05_CHINESE_LABEL`；V05 dialogue；全片 58.898 秒；`V05_dialogue.jpg` | 黏液层上方、中上部白字「黏液」。字及阴影约 `(584,176,722,239)`，约占宽度 45.6%–56.4%、高度 24.4%–33.2%；可预留覆盖边界 `(574,166,732,249)`。底部英文对白在另一处，不是此问题。 | 在该中文源标签存在的时间区间，将原字局部遮净并替换为 **Mucus**，沿用同镜开头已有的术语。根据标签运动调整覆盖位置，仅在原字出现期间显示；修后查标签入场、58.898 秒附近、退出三个范围，避免漏字或遗留补丁。无需改对白、整集音轨或重生成全部视频。 |

同镜 54.440 秒的 “Mucus” 位于黑底区域约 `(560,200,720,310)`，是实际可见的一致术语来源。本次不凭单个取样编造中文标签的完整起止时间，也不建议直接把这个固定首帧框延长到全镜；修复应以真实中文标签出现的位置与时间为准。

## 其他画内术语与逐页观察

| 实际看过的范围 | 本地化观察 |
|---|---|
| `contact_1.jpg`，V01–V07，21 格 | V05 出现上述问题。V05 end 69.112 秒原尺寸可读 “Cell repair” 和两处 “Blood flow”；两处 Blood flow 分别在血管示意区域，未发现拼写或术语写法冲突。其余该页可辨识文字为英文对白及右下 “Schematic”，没有第二处可辨认中文。 |
| `contact_2.jpg`，V08–V14，21 格 | 胃壁、细菌反应、肺与呼气装置画面未发现可辨认的中文／乱码标签；可见角标为 “Schematic”。未把图形分子模型当成待翻译文字。 |
| `contact_3.jpg`，V15–V21，21 格 | 抗体卡片、药物流与机制图未发现可辨认中文／乱码；卡片上的 Y 形图案和底部圆点是符号，不判为中文字或残留英文术语错误。 |
| `contact_4.jpg`，V21B、V22–V27，21 格 | 地图、症状小图、黑便分叉图、用药／日历／呼气袋示意没有可辨认的中文残留。原尺寸补看 V21B_start，纸上只有图标、空框和线条，地图无文字；V24_dialogue 的机制圆图内无中文标签；V26_end 的日历和记录表为格线／空白，无待翻译文字。 |
| `V27_dialogue.jpg`，382.752 秒，原尺寸 | 可读声明为 “For science education only. This video is not medical advice. Consult a clinician about your own care.”，未发现中文、乱码或拼写错误。 |

“Mucus”“Cell repair”“Blood flow”“Schematic” 在实际可见英文中拼写正常。本报告不对生理机制或指引线落点作医学事实核查，也不把没有显式标签的机制图判成遗漏翻译。

## 冻结对象、所看图片与 SHA256

视频路径相对本期：`renders/exports/revision259/t21_h_pylori.en.revision259.mp4`。实际核算 SHA256 为 `efd0015936d228dc992eab4b148b7c304c1e7dc6c349f8af9cc1cfe32477b49e`，与派单及 `_internal/revision259/verification/en/summary.json` 一致。84 张单帧实际哈希均与该 summary 一致。

实际看图方式：四张总览逐格看完，覆盖 28 镜共 84 个 start/dialogue/end 时点；其中 7 个时点另看原尺寸，未新增时间取样。实际打开 11 个图片文件，以下各项均核算其本地 SHA。没有声称逐张打开其余 77 张原尺寸单帧。

所有图片前缀均为 `_internal/revision259/verification/en/`：

| 文件 | 全片秒／覆盖 | SHA256 |
|---|---|---|
| `contact_1.jpg` | V01–V07，21 格 | `3cde32b2bfdae171a61d079d66987b193e177871eb0937c057fd864005c9a73d` |
| `contact_2.jpg` | V08–V14，21 格 | `642420fa001b909764bf7701da6a1d36ba1fa9f73297fd6f7c7faa233cc649e9` |
| `contact_3.jpg` | V15–V21，21 格 | `c19630426183a3c80243d8e03ae667c3c06838de3903584119ae20341f1ce6f1` |
| `contact_4.jpg` | V21B、V22–V27，21 格 | `39c2cff8bc86ba8f456a193e54403206dee96dee574a9e56c1c27f978c7881ad` |
| `V05_start.jpg` | 54.440 | `a2b837a9c0087f52400d0593df1e3b74104b15cfc958376fcc7fcebe991209bb` |
| `V05_dialogue.jpg` | 58.898 | `c3d3e69176a6647ab3ab4aceb5cfe3f9e7dd7460bef9ddefc70b91a3a68c4a17` |
| `V05_end.jpg` | 69.112 | `55ddfe7b56a3400a9b91ea00064662501cbb77839d118e86ef89a04e09e587fb` |
| `V21B_start.jpg` | 280.520 | `99ec5d4dc3bb6518388655aeba1bfdbdffd4915c94433ad230c93d6321faf3fd` |
| `V24_dialogue.jpg` | 341.922 | `51410f1be87081c58ed7f5c9b7042135d52d1532e376cfacb28dab45b8ead8c9` |
| `V26_end.jpg` | 378.520 | `505cf94bf4c671dade2b8db4706c5875b4487ab78d96fa072e57dca6fd8f0906` |
| `V27_dialogue.jpg` | 382.752 | `58f1713e1bd0e97c1fffaf658bc7ca1a9bb62c8f1ee12de4ee9e7798c503309a` |

summary.json SHA256：`72f2790f4e7e09343fc49030c39879bf81429b121b755429ba56a030a1715959`。

## 限制与收尾

本次为现有冻结编码的局部本地化审查；没有听声音、播放连续视频、审口型、重做全部构图或台词流畅度检查。总览缩小后的小字及未取样时刻仍可能漏检，因此结果不等于整片无中文的逐帧证明。`status: complete` 表示审查已写完，EN_V05_CHINESE_LABEL 仍待修；修后应对变更标签时段看实际编码复核，其余既有审查保留原版本绑定。
