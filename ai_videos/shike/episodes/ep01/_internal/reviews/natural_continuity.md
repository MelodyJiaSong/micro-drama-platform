---
worker_id: natural_continuity
stage: pregen-local
role: validator
level: continuity-physics-hand-operation
work_unit_id: shike_ep01_natural_revision
status: complete
blockers: ["major NC-01：st3托板手指的退让区被支撑石覆盖"]
confidence: high
---

# 天然岩片修订：独立局部审稿

审稿人为独立 Codex。审查范围仅为本轮30秒七镜文字设计的连续性、动作时长、冷洗／干燥／支撑关系及只露手的操作可行性；不是完整 validation 或视频生成许可。结论绑定下表文件，任一制作输入变化后需对应复核。不沿用旧版 ready。

结论：critical 0，major 1。当前文字设计尚有 NC-01 架板操作冲突。其余本轮范围未见主要矛盾。

## 问题与最小修法

| 编号／严重度 | 精确字段 | 证据与影响 | 最小修法 |
|---|---|---|---|
| NC-01／major | `filming.json: content.scenes[id=s1].shots[id=st3].blocking / beats`；`st3/planning/overhead.toml: object[label=支撑石1.84/2.16].xy / size` | 岩片横向范围为x=1.80–2.20；左右支撑分别占1.78–1.90、2.10–2.22。双手从左右短边下托，1.8秒前落到支撑后才松开退出，支撑却覆盖两端全部底面，未留手指退让区，容易成为夹手或手指穿石。净跨20厘米本身正确，问题是端部操作空间。 | 保留20厘米净跨：左右支撑中心改x=1.87／2.13，横向宽均改0.06米；范围变为1.84–1.90／2.10–2.16，两端各留4厘米底缘供下托手指向外退出。st3动作明确两手只托端部退让区，支撑接住板后向外松手。将同一支撑尺寸同步至st1/st4/st5 overhead与场地卡，避免再次矛盾。属于文字／几何修正，无需付费视频重出。 |

## 无主要问题的证据

- 顺序为st1、st2、st7、st3、st4、st5、st6，时长3+4+4+3+6+4+6=30秒。st1明确是成品前预告；故事回到准备时，无把热板立即倒退成冷石的连续动作。
- st2第0秒已托好边缘，2秒抬10厘米，末秒持稳；不要求4秒内完成挖掘和搬运。st7先由两块水边小石承重，左手稳板、右手倒杯，水顺坡向近缘流下，4秒仅冲最后薄泥；不是单手悬托整片岩石。
- `story.json: content.text`和st7.action明确充分清洗、完全干燥另经画外时间；st3.action明确干燥无泥、冷板无火，st4.action再省略预热、生火和首面煎制。没有把4秒冲水当成完整清洗与干燥。
- st3初态顶高0.23米、板厚0.03米，板底0.20米，与支撑顶0.15米之间恰为5厘米；最终板顶0.18米和st1/st4/st5一致。仅需修正NC-01的横向退手空间。
- st4已夹牢才开始抬肉，1秒抬12厘米、1秒翻面、1秒落板，末2秒松夹煎烤；st5仅翻一片黄彩椒，1.5秒完成，六件其余配菜原位；st6两秒切断已有浅切口的一片肉，一秒移叉、一秒抬3厘米。未要求几秒煎熟整块牛排。
- 18×12×2.5厘米西冷、右侧脂肪边在st1/st4/st5保持；st5到st6均为2红椒+2黄椒+3胡萝卜条，七件无品种替换。st6明确画外完成烹饪、静置、移板，允许位置变化。
- 固定相机释放双手；st2/st3远侧双手，st7左手稳冷石右手倒水，st4/st5一只手持长柄夹，st6左叉右刀，均没有第三只手职责。手卡限制前臂且不露完整人物，与文字机位一致。
- 冷灰绿背景与暖棕／橙红食物由各镜lighting一致约束，未把食物也强制染冷。焦壳、翻面、配菜焦边与切面服务于README的食欲Vision；实际感官效果仍需看图与动态验收。

## 非阻断记录与未审范围

- st3.overhead的`meta.skip`仍只写省略抬升与移位，建议同步补充“充分清洗、完全干燥后移至干燥灶位”；st7.overhead的`beat.text`仍是泛称“溪边找到”，建议改成最后薄泥冲洗。上游action已表达清楚，故不另列major。
- 手部behavior卡未列新st7，建议补“远侧左稳板、右杯冲洗”，当前人物卡和分镜没有冲突。
- 没有查看或判断本轮静帧、参考图片像素、视频、音频；没有验证实际构图裁切、手指形态、夹具抓握、翻面动态轨迹、板面实际稳定或动态剪辑接点。声音与视频均未审，不能标通过。
- 未验证天然石材的受热和食品接触适用性；“完全干燥”只解决文字时序，不证明石材安全。资产卡本身也明确参考只锁轮廓。本文不作为可照做的烹饪教程背书。
- 此报告不代替正式审查单tick；收到冻结材料后，只按派单范围复核。制作源未由审稿人修改。

## 当前读取输入SHA256

哈希为原始文件字节SHA256。仅以下制作输入用于结论；规则入口阅读不视为制作输入。

| 文件 | SHA256 |
|---|---|
| `ai_videos/shike/README.md` | `1ec213b56525223ab9a6583255d5427e59c6b1519935b6d7abe6a8917ebd4c1e` |
| `ai_videos/shike/workflow.json` | `046e9e7fee0ec0ca6a02bb4d2038b06a2729e1c9562cf7929edf65b080033890` |
| `ai_videos/shike/episodes/ep01/story.json` | `f9b6fdddacc7bd5063c394f6f0d39a82db46d4bb5306a49f0b606fd67d988b39` |
| `ai_videos/shike/episodes/ep01/filming.json` | `ce112d8b5529045e8b947b940c70dffb8babf7c759533d3fa9a89b50a96036cd` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st1/planning/overhead.toml` | `d3943ae6974c5ba3977e431a61aff59dd8350509b9fe96dda3f4e57ea9b138c0` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st2/planning/overhead.toml` | `7d411f190359ed1baf258e8e0e93c58f7b73f3de96fe04977cc8919843fdfda9` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st3/planning/overhead.toml` | `1380fc1a448f36429d260f0496556d684578b553fb8f57daf2db8ac70fd0719c` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st4/planning/overhead.toml` | `3636fd17e6c106c262f7bd792c35a15972f12b779c765aaa1eddf30419406c19` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st5/planning/overhead.toml` | `402eac5bbc49814f8eae2d491c5886f55fd9aef474548711601b05e769bec6f4` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st6/planning/overhead.toml` | `c2dc1e9a27821477db0152e86c9fe6527ed40897f1bdcab19c96e3cd5019400b` |
| `ai_videos/shike/episodes/ep01/scenes/s1/shots/st7/planning/overhead.toml` | `cae2493b5594f5616d2c127deebfc041c6062788e7f335950285c80a9436c905` |
| `ai_videos/shike/2_世界观人设/background/bg1_creek/bg1_creek.md` | `97cd731f8cb127403168654b29dbf0583ba5b2955907017a6eb0ab412a45393b` |
| `ai_videos/shike/2_世界观人设/characters/c1_Cook/behavior.md` | `5a2576866f06ca315b229f56fbb2b6cf89c88418d4b62b7c48bca544252f6235` |
| `ai_videos/shike/2_世界观人设/characters/c1_Cook/c1_Cook.md` | `4b24c91cd7e953916269732f7743da8dc3d4f8134f9de6a5150b131db4f4308f` |
| `ai_videos/shike/2_世界观人设/props/p1_slab/p1_slab.md` | `add19439e55bd1ef939d3fc0bf46ba4c95b53821731a965c3353ab6d3abdeca5` |
