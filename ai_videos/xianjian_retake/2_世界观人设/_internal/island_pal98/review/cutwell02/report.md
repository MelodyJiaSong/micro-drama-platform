---
status: complete
stage: 3
level: environment
role: validator
work_unit_id: shuiyue.clearwell
worker_id: cutwell02
verdict: FAIL
confidence: high
blockers:
  - "第 4 项，深褐层板与浅色实物、铜镜和池沿的材质反射不一致"
  - "第 5 项，药瓶与镜框外形、反打通道和侧室门后地面不连续"
---

# 清泉室｜借药 · 临时陈设｜环境分项验收 v2 首审

**本实例通过 6/8 项，加权进度 70%。** 第 4、5 项未通过。独立整体终审 0/1，发布 0/1。此表只覆盖 shuiyue_cut，不代表水月宫其他区域。

审查人 Codex 01a2c12b-4db2-7f51-9519-abdf9fe7e753，独立工作单 cutwell02。原著与工程核验均由本人执行。
分项文件 acceptance_v2.json 的 SHA-256 为 `08301ba7a7a78998bf53a8c1a6228fa308a078ee8ad6b582aee6a0f71612face`。

## 基准与交接

观众应从方池和墙上地标辨认房间，换向后仍明白两处出口。工程满足这段空间识别，写实图还不能稳定接续。剧 README 的客栈情绪仅属 G001 假设，本室不以客栈陈设为依据。

游戏 PAL98 第 22 章 before283，地图 21。两次独立启动各返回 47、87 帧，分别覆盖 38、54 处。route1 先走 U112 靠墙一侧，再由侧室门前回到池侧。route2 从池前沿 U=119 直走穿过甬道至 V=42，转身经 U=122 回房。隔墙的瓶架属于邻间，池北临设只按借药状态认。先锁定 baseline.md 和 observations.md，再开清单。

清单文件 `C:\workspace\micro-drama-platform\ai_videos\xianjian_retake\2_世界观人设\_internal\island_pal98\kits\v2\shuiyue_cut_clearwell.json`。正文中短文件名在本目录或该清单中定位。全路径和摘要见 evidence.txt、schema.json。
[借药 · 临时陈设 工程](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue&instance=shuiyue_cut) · [清泉室](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background&space=shuiyue.clearwell&instance=shuiyue_cut) · [clearwell](http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=clearwell&instance=shuiyue_cut)

工程 shuiyue_cut/dress02 的 SHA-256 为 `6ce7c17d54c02ac25f4908ce81a6b285b3d7bef1be58235c7038b2a603820548`，布局为 `f020cc4a83022bd28f2c018bcd19a412cf43f38a655c0a3b061cee7d8b32fe01`。照片版本按当前登记逐个选择，cut_clearwell 五向 hd01。

## 分项结论

| 项目 | 结果 | 判据与实证 | 依赖 | 问题 | 复测条件与方法 |
|---|---|---|---|---|---|
| 原著还原度 20% | 通过 | route1/00010、00020、00039，route2/00023、00039、00075 等实机 PNG 及 observations.md，孔口和池位据 cut_clearwell 的正反与俯图并查工程。可达侧室和外廊，池心禁直穿。实机是常态，借药增加的药板与南移的镜在本卡 limitations 中明确列作推定，不能反标为原著。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，详见 qa.json 与 schema.json。地图 21，22 章 before283 349f35e140e3b08b，盲基线 2bcba2be7ac703bf | 无 | 路线或地标更动时从同档分别进两门、绕池、上台后转回，核实机与工程相对方向。 |
| 空间结构与尺度 20% | 通过 | cast.json 的 gates、qa.json 的 walks、passage.json 的 traverse 与俯图。东廊 2.390 × 3.2265，侧室门 1.363 × 2.7805 米。四段 267 个站点，北沿另在 Y=31.86 取 122 个点。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，详见 qa.json 与 schema.json。实走网格 5a1c129386a91521，工程对照 94abbe29425d08d3 | 无 | 改门、地面、池沿或墙体时核对两立挺内侧、实测地面至梁底，复测四段与池北窄道。 |
| 家具和道具 10% | 通过 | blender.json 的 anchors、objectsLocal，qa.json 的 anchors、cast，正反与俯视对照。北墙三组双层板，每层五瓶，30 瓶实查。单板 2.308 × 0.184 米，板顶高 1.280、1.798 米。铜镜移至两门间 (3.35216,26.547,1.491)，池北无第二镜。接戏瓶 .044 的使用空间见下。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，详见 qa.json 与 schema.json。cut_enter、cut_medicine、cut_outward 和 north.json | 无。此项核实体数量、方位和可达性，写实定装外形与图组连续性见第 4、5 项。 | 若动实体，重数并量取镜、池、踏面、花茎及当前状态可用道具，核净空及邻室界线。 |
| 材质与光影 15% | 未通过 | cut_clearwell 五向原件与同名工程对照，blender.json 的 materials 和 lights。水材质 IOR 1.333、透射 0.84，铜叶金属度 0.66、粗糙度 0.395。有材质节点与灯，仍须按实际画面核表面。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，cut_clearwell 五向 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。用 36 毫米传感器的登记相机，光源与着色参数见 blender.json | cut_clearwell_front、side 与 cut_medicine 对照，登记和原图的深褐药板在工程为浅白蜡木，深色支撑也外露。cut_clearwell_reverse 的铜镜从能反出墙窗的镜面变为暗褐圆片。两侧高窗照出的湿灰细砖与石沿，在工程为大块浅砂面，正向看不到对应的投光与石缝比例，影响同一处定装的明暗关系。 | 明确以实机浅砂地和所选定装的哪种分缝、镜材、表面为准，统一材质与定装。相同曝光、相同机位比正、侧、反打和近景，核镜面反射、石材纹理尺度及高窗明暗。另比板色与登记。 |
| 电影美术质量 15% | 未通过 | cut_clearwell 的正反、侧、广角和俯图逐对检查，附 cut_medicine, cut_outward, cut_enter, +cut_clearwell_side。原图单幅水光、深浅层次可读，问题在变化机位后的陈设与近景。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，cut_clearwell 五向 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。以五向成组和细节图为准，原图、对照逐文件见 evidence.txt | cut_clearwell_front、side、wide 原图的药瓶为细长颈，cut_medicine 与工程为短颈木塞，镜头贴近后外形改变。反打镜框加大且出现四片饰件，工程直径约 0.626 米的镜面配细素框。方池反打原图窄门内是浅席、宽门远端有台阶，俯图及实机、工程对应窄门落地处是红毯，工程宽门为平廊。多视图无法作为同一布景连续使用。 | 固定门后地面、深处走廊、莲花色位、台阶轮廓和镜框，沿俯图换向核验。选一套药瓶及木塞形制，和实物细节图并排复核。 |
| 基础拍摄可用性 10% | 通过 | cast.json、qa.json、north.json、passage.json，及 +cut_clearwell_side。1.62 与 1.74 米替身脚底均落地。水阶取瓶点 (4.844,31.69) 采用 0.32 米半径转身无阻，后退贴墙会碰板。cut_clearwell_side 两人眉心归一化横坐标 0.384、0.695，视线无遮挡。反打仅作空景或蓝替身近景。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，详见 qa.json 与 schema.json。真人尺度静态检查，技术资料 dc155069fb094a43，手部动作和连续表演不计 | 无阻断。限单人通过池北，禁止把窄道当作双人转身区。 | 几何或相机变化后重跑门、通道、踏面、替身视线、转身与虚拟反打，适用时复查接戏物件触及。 |
| 环境资产完整性 5% | 通过 | schema.json、qa.json、seen.json。登记、空间强模型及父子引用有效。5/5 张原图逐份校验 Codex 请求与原件，21 份清单材料均匹配。LOD0–3 摘要一致，机位、状态与现场实测分列。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，cut_clearwell 五向 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。清单 baa771a36753948c，LOD 校验 3521cb03434f2dd9 | 无。当前签核另列。借药继承首访空间，environment_surveys 未另列该状态，临设以当前登记和实测判读。 | 更换任一指针、图像、工程或共同依赖后跑 navigation_registry、verify_file，核版本、主图、状态、坐标与四级摘要。 |
| 页面及工程可用性 5% | 通过 | web.json、links.json、zoom.json、local_media.json。8766 逐层进入，5/5 张大窗与源地址一致。实例下载 206254087 字节及布局 3953 字节，两份 SHA 与实测一致。Blender 5.2.3 LTS 只读打开，无丢失外链。 | shuiyue_cut/dress02 工程 6ce7c17d54c02ac2、布局 f020cc4a83022bd2，cut_clearwell 五向 hd01。各文件完整 SHA-256 见本目录 schema.json 的 inventory 和 photos。127.0.0.1:8766，Chrome 无头 1440 × 900，Blender -b -t 3 | 无。页面测试图按钮受复核状态控制，未将该按钮记作已测。 | 复核挂接后在正式机位卡实点模型与替身图大窗。工程变化时再下载核摘要，重查链接库、贴图、机位归属。 |

## 实测边界

Blender 5.2.3 LTS 后台三线程只读打开。当前实例 shuiyue_cut，场景 22508 个对象，单位米。空间登记局部原点 (5,6.1,-1.45) 相对父层，实测使用工程世界坐标，+X 东、+Y 北、+Z 上，室内地面 Z≈0。东廊中心 (5.6,21.28)，侧室门 (1.68,26.32)。门心实测标高 −0.0065。池外框 X=2.496–6.072、Y=28.534–31.613，水阶宽 1.502 米。两级高差约 0.109、0.106 米。

按局部实网格复测。主体四段按不大于 0.083 米的间隔检查地面与分层水平净空，另在池北 Y=31.860 沿 X 从 1.680 到 6.641，按半径 0.237 米、10 层和 32 个方向抽 122 点。部分更靠池的路径会撞矮沿。两替身站点、门和池侧另查半径 0.32 米转身。数据以 qa.json、cast.json、north.json 和 passage.json 为准。原始 blender.json 的 gates 排序误取过梁，cast 漏掉隐藏集合，已在独立重开工程后按立柱与梁的明确名称、无父级替身的实际局部变换复测。

水蓝替身从 Z=0.215 至 1.835，赭黄替身从 Z=0 至 1.740，脚掌有支承。借药的北板在 Y=32.107 起，池沿止于 Y=31.613，水平投影仅约 0.494 米。Y=31.885 路线在 122 点中 111 点会碰架。穿过后到宽处再转身。水阶站 (4.844,31.690,0.109)，0.32 米转身采样无碰。前伸约 0.436 米可触 .044 瓶腹，约 0.478 米可到瓶颈，木塞顶至上一板下皮 0.260 米。上层有直达视线，未测连续拿取。虚拟反打光心 (4.284,32.104,1.773) 后面距上板约 3 毫米，能取景。实体机身可沿负 Y 前移至 31.880，后方约 0.227 米，向前视轴仍净空。须按具体器材重验。本室无床椅、跨层楼梯或活动门扇。侧室坐卧与复杂动作不计。本次只认静态采样。

cut_clearwell 的正向、反打、侧向、广角分别为 19.392、18.100、24.100、17.041 毫米，传感器宽 36 毫米，俯视为正交，临设特写另见 cut_medicine。反打时赭黄替身眉心投到画外左侧，归一化 X≈−0.008，双人改用侧机。

## 页面、可选建议与未测范围

从 8766 场景背景搜索水月宫，经实例、内殿、内殿地面层、清泉室进入机位。地点、房间与机位均未发现重复工程下载。实例主页实取工程和布局，大窗点击和加载见 links.json、zoom.json。初次用通用图卡选择器等待超时，改用环境卡 er-zoom 重新测通。

未签核前 ProductionCards.tsx 的 field?.passed 条件会隐藏工程对照按钮。未测该按钮。已单独用 Chrome 解码 8766 媒体接口 9/9 张对照、细节与替身图，均返回 200，尺寸 1152 × 648，摘要一致。直接导航媒体地址会触发下载，以图片解码结果为准。借药继承首访空间，environment_surveys 未另列该状态，临设以当前登记和实测判读。常规发布还缺外观与空间验收、共享工程布局签核、定装签核，本轮不代签。

LOD0 实际打开，LOD1–3 核文件摘要与登记，未另行开模。建议在交接中列明低位遮挡和贴墙限制，镜面高光强弱可由美术选择。复测只重开第 4、5 项及被实际改动影响的依赖。没有核对旧镜头、影片、连续表演或签署整体终审。

打开本实例可在 PowerShell 运行

```powershell
& "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" "C:/workspace/micro-drama-platform/ai_videos/xianjian_retake/2_世界观人设/_internal/island_pal98/dress02/shuiyue_cut.blend"
```
