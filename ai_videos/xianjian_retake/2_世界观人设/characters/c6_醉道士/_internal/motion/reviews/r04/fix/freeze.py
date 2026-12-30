from basis import *
from datetime import datetime
orig=js(x/'inputs.json')
updated=js(x/'followup-v05.json')
locks=updated['locked']
tr=js(x/'tracks.json')
prb=js(x/'results.json')
assert len(prb['measurements'])==21 and not prb['errors']
assert len(tr['tracks'])==21 and sum(v['frames'] for v in tr['tracks'].values())==6252
assert len(tr['own'])==3 and all(all(v['same'].values()) for v in tr['tracks'].values())
assert len(updated['captions'])==20 and updated['matched']==32
assert locks[rel(page)]=='23044ee36265b2add408c233fb2ec9bf3d0284c505b51833cf38c51e0bc0f561'
assert locks[rel(s/'ref/observed/v05/G06_altar.png')]=='008841ebab599455daf256ddc7eb8cd55471efa33e39fc800732f8bc4407fa49'
assert sha(x/'results.json')=='db89a429b3a9cb91ada8b042497d6787fa41e97bd5fb5df38f6c651071bb3e16'
assert sha(x/'tracks.json')=='b38bd753d34293ff5f8bb6e93cd7f9d86bd938b2ec20a03d31896baf2299d905'
assert sha(x/'inputs.json')=='e354d8f06acf00db1462f49410f0d792af9eb6cbe9ebd312b21de121fb413958'
assert len(orig)==109
for k,v in prb['measurements'].items():
 assert len(v['tests'])==4
 for n,u0 in v['tests'].items():
  if n.endswith('normal'):assert u0['edited'][0]==25 and u0['edited'][-1]
for n,h0 in locks.items():assert sha(c/n)==h0,n
assert sha(x/'first-index'/page.name)==orig[rel(page)]
for n,h0 in orig.items():
 if n!=rel(page):assert sha(c/n)==h0,n
art=js(t/'changes.json')
paths=[r/'blind.md',r/'report.md',t/'report.md',t/'inputs.json',v8,v9,h/page.name,x/'first-index'/page.name,a,f/'v04.json',f/'v04match_altar.json',page,s/'ref/observed/v05/G06_altar.png',f/'v05.json',f/'v05match_altar.json',m/'checks/v008/k6002/pack.json']
for grp in ('baseline','r129_balance'):
 paths.extend(m/'replay'/grp/'altar'/z for z in ('frames.dat','scan.csv'))
for path in sorted((c/'skills').glob('k600[234]_*')):
 key=path.name[:5]
 if key!='k6002':paths.append(m/'history/v008'/key/'r04_retake'/(path.name+'.md') if (m/'history/v008'/key/'r04_retake'/(path.name+'.md')).exists() else t/'report.md')
 paths.extend([path/'ref/unity/v008/color.mp4',path/'ref/unity/v008/white.mp4'])
 paths.extend(path/z for z in art[key]['active'])
paths.extend([m/'checks/v009/reopen.json',*sorted((m/'takes/r04_open9').glob('*.log')),*sorted((x/'check').glob('*.log'))])
paths.extend(x/z for z in ['inputs.json','packages.json','raw-result.json','followup-v05.json','tracks.json','instrument.py','probe-used.txt','injected.json','check.py','results.json'])
lines=["---\nworker_id: r04\nstage: 2\nrole: validator\nlevel: motion\nwork_unit_id: k6002\nstatus: complete\nblockers: []\nconfidence: high\n---\n\n# 酒剑仙第二次饮酒取证与导出预览恢复复测\n\n2026-12-30，独立审查 r04。C 指 c6_醉道士，M 指 C/_internal/motion，R 指 M/reviews/r04，X 指 R/fix。本次只复核 k6002 的实机第二饮、案面说明和全角色共用的编辑器修订。未读其他审稿人的意见，未改工程母本、发行包或送审档案。\n\n| 范围 | 原作 | 动作 | 彩色 / 白模 | 工程 | 电影主图与图组 |\n|---|---|---|---|---|---|\n| k6002 醉仙封魔大法 | 第二饮索引通过，其他沿用 | v008 通过，复对轨道 | v008 两版通过，沿用 | v008 沿用，另测 v009 共用项通过 | 主图 v5 与当前 9 张通过，沿用，另核案面说明 |\n| k6003 空中落剑救场 | 沿用通过 | v008 沿用通过 | v008 两版沿用通过 | v008 沿用，另测 v009 共用项通过 | 主图 v4 与当前 9 张沿用通过 |\n| k6004 飞仙术 | 沿用通过 | v008 沿用通过 | v008 两版沿用通过 | v008 沿用，另测 v009 共用项通过 | 主图 v1 与当前 6 张沿用通过 |\n\nv008 是表内三条既有交付片的工程版，v009 是另行复测的工作工程版本。本次未制作新视频，没有把原 v008 交付改记为 v009 输出。另 18 项只核实共用编辑层，不替这些动作补写艺术或剧情判断。Web 导航、刷新与人工批准由统筹另行核验。\n\n## 前轮证据\n\n先核 R/blind.md、R/report.md、R/retake/report.md、前轮清单与实测摘要。M/history/v008/k6002/r04_retake 的正文和送审清单分别与上轮锁定版本相符。X/inputs.json 固定了本轮初次核对的 109 份材料，X/first-index 保留收到的图注修订前正文与 v04 记录。原片、双片、主视觉、其余现役电影图和 k6002 机位没有变化，按上轮结论沿用。未重写盲记，也未将旧片登记成新的亲自复玩。\n\n## 实机索引和案面\n\n**实机可见。** 直接读 baseline/altar 与 r129_balance/altar 的 frames.dat 和显示时钟。首轮 G06 v04 每格的 320×200 原始色值、帧号、毫秒与正文的 20 条说明均有对应，v04match_altar.json 的 32 组基线和复玩帧全部逐像素相同，后者时钟多 800 毫秒。曾有图注过早认定看见剑，核对相邻原帧后已反馈。原始证据一致，无须把同一索引再录一遍。下列毫秒使用基线时钟。\n\n- F249（6.044 秒）壶已在嘴边，F250（8.044 秒）放下。F278（10.620 秒）壶仍在身侧，F279（11.020 秒）起再次仰饮。F281–285（11.420–12.220 秒）是第二次饮酒内部的有效取样。F282–285 交替使用两个画面，未把每次刷新当成不同次饮酒。\n- F286（12.620 秒）壶降下，另一手伸出。仅据这一帧无法确认剑身。F287（13.120 秒）与其相差 12 个像素，在原画 x=220–227、y=101–105 出现白色短刃。F288（13.220 秒）斜剑清晰，F289（13.320 秒）角度再变。本人另看过整幅原帧放大图，见 X/drink.png、sword.png 和 286.png 等。\n- **排演与推断。** U61 和 U214 是两次仰饮的表演参照，U223 起接举剑。帧号属于 30 帧制的 v008 表演，不能反推原作角色的握持细节或逐毫秒时值。两次饮酒的原片索引已分列，未再把第二次仰饮归到 10.120 秒以前。\n- **电影说明。** 原轮已看到主图及过程图有两、三枝香和符纸摆位小差。当前说明提示差异，并让接戏以 U520 主图为准，符合使用边界。微差仍在图片里，此项仅确认文字提示与沿用依据。\n","### 现行页与图注结论\n\n**v05 复核通过。** v04 的 F282“壶口朝上”和 F286“放下左手，见剑”超出了单帧能显示的细节。原图、旧文与原始记录保留。现行正文与 G06 v05 分别写明 F282 壶贴唇边、F286 壶放低且右手抬起、F287 白刃初显、F288 斜剑清晰。已实际看新版图，重新取原帧比对全部 20 格和每行图注，均与新页、v05.json 及原帧一致。v05match_altar.json 与 v04 对应文件的摘要相同，重验后仍为 32/32。当前 k6002 的 pack.json 绑定本次核准的页面、G06 v05、v008 压缩包、两版与电影图片。\n\n## v009 共用编辑器\n\n**修复通过。** v008 在编辑器预检结束后会把 0.25 倍循环预览改成 1 倍且不循环。此次单独考查导出返回后的设置和编辑值是否保留。\n\n1. **包内源码。** 独立对比两个 ZIP 各 65 个成员，无增删。只有 C6Motion/README.md 与 C6Motion/Assets/Editor/Export.cs 内容发生变化。v009 中 RenderSelected 以 export 模式进入 RenderWithPreview。后者先保存速度、循环、播放状态、帧号、相机角度与原始层，再克隆层执行导出。finally 先暂停，再恢复原层、机位、速度和循环。如果原来正在播放，会先恢复播放、再回到原帧，防止末帧被 Play 自动归零。Stage、动作、相机与 C6Player 实现均未变。\n2. **独立原样重开。** 从 v009 包解到 r04_copy9，独立 Unity 6000.7.1f1，Direct3D 11，Assets/Scenes/C6.unity，场景依赖标识 8fe16b62b001adae6328dd5dbc7dc392。本人执行 verify，k6002、k6003、a612 共 1614 帧重新求值，均有 DONE 与 FINISH。M/takes/r04_open9 下的三组默认表、带编辑值的表与参数记录和对应 v009_clean 相同。三条原样预检分别恢复为 U520 播放、U250 播放、U87 暂停，速度均为 0.25 倍、循环开。这里的 verify 内置预检使用 trace，真实入口另测如下。\n3. **共用轨道。** 核验 M/checks/v009/reopen.json 及作者干净重开的 v009_clean 日志、逐项回执和比较表。21 项的 adjustments、pose、contact、screen、swords 与 probe 在 v008_clean 和 v009_clean 之间摘要一致，三项带修改值的追踪记录也一致。另读全体 6252 行调整表，零修改、窗口外、仅视线均通过，左右手偏移和半窗幅度未超界。以上覆盖共用求值和编辑修正，未把作者的全项自动重开写作本人原样重开的范围。\n4. **本人直接运行 RenderSelected。** 另从相同包解到 r04_probe9。仅向此第二副本加入测试，确认 RenderSelected 和 RenderWithPreview 两个方法的源码未变。禁用诊断图片写盘，在调用编码器之前用实际层快照截停。异常分支在预检播放推进至第 2 帧、速度及循环已临时改动时抛出可辨认的测试异常。实际记录见 X/probe-used.txt、instrument.py、injected.json 及 X/check/各条目/states.tsv。未进入编码器，未产生新片，也未测试编码器本身的异常。\n5. **实测结果。** k6001–k6007、a611–a624 共 21 项，每项在播放和暂停两态分别跑一次正常预检、一次中途异常。每次初始为 0.25 倍、循环开、侧机位、裸动作与白模，fx 和 response 关闭，另给右手局部 1 厘米、左手局部约 4.69 毫米及视线编辑。成功预检从该项峰值进入，异常从暂停首帧或播放末帧进入。42 例正常和 42 例异常均保留原有帧、角度、速度、循环、播放或暂停、层对象及数值、最终姿势。正常时编码前的设置与目标导出层逐字节一致，未强开 fx 或 response。每项由播放或暂停状态进入时的预检姿势轨道逐字节相同。异常只留下第一行姿势，没有走到编码入口。84/84 均通过，未出现上一版预览重置或先前手位被清零的问题。\n\n| 左右手与视线试改项 | 成功进入帧 | 相对默认产生变化的范围 | 异常恢复暂停帧 / 播放帧 |\n|---|---|---|---|\n| k6002 | U520 | U508–532 | U0 / U1061 |\n| k6003 | U250 | U238–262 | U0 / U353 |\n| k6004 | U288 | U276–300 | U0 / U707 |\n| a612 | U87 | U75–99 | U0 / U197 |\n\n设置的影响半径为 0.42 秒，每项实测变化均局限在中心左右各 12 帧。k6003 U250 的右手测试量沿局部水平轴，实际位移约 0.010000 米，右掌高在预检前后同为 0.028688 米。此处没有把手部变化误作垂直离地。X/results.json 逐项列出比较数值与对应摘要。\n\n## 未决边界\n\n本轮两项授权复测无阻断。案面小物本身仍有差异，已经明确接戏锚点。上轮 k6003 露鞋时地面投影同时出现的轻微记录沿用，未列入此次修复。仅审查本次交付和预检状态，不作实际新编码、Web、人工批准或非本组三条的艺术判断。\n\n## SHA-256 封存\n\n以下路径相对 C。前两轮结论与本次旧索引按历史来源列出。三组 v008 的主图、现役电影图和实际双片均沿用之前的实播及审图判断，本次核对文件摘要。\n",'| 文件 | SHA-256 |','|---|---|']
for p in dict.fromkeys(paths):
 h0=sha(p)
 if rel(p) in orig and p!=page:assert h0==orig[rel(p)]
 if rel(p) in locks:assert h0==locks[rel(p)]
 lines.append('| '+rel(p)+' | '+h0+' |')
lines.extend(['','交卷重核，现行 v05 图片和对应正文、送审清单、原始证据、两版工程包、沿用的 6 条视频和 24 张现役电影图均与所审版本相符。','冻结时间 '+datetime.now().astimezone().isoformat(timespec='seconds')+'。'])
raw=('\n'.join(lines)+'\n').encode('utf8')
p1=x/'report.md';p2=Path.cwd()/'.audit/adhoc_agents/2026-12-29/c6-motion-129/spawns/r04/fix/output.md'
assert not p1.exists() and not p2.exists() and p2.parent.exists()
for p in (p1,p2):
 with p.open('xb') as z:z.write(raw)
assert p1.read_bytes()==p2.read_bytes()==raw
print('equal',len(raw),sha(p1),lines[-1])
