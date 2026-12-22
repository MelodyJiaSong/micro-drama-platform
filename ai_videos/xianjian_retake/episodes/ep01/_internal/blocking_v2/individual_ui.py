from pathlib import Path
u=Path('projects/ai_video_management/apps/ui/src')
def swap(f,a,b):
    t=f.read_text('utf8')
    assert a in t,a
    f.write_text(t.replace(a,b),'utf8')
p=u/'lib/evalSuite.ts'
txt=p.read_text('utf8')
swap(p,txt[txt.index('export const BLOCKING_CASE'):txt.index('export interface MaterialLabels')],'''export const INDEPENDENT_CASES = [
  {
    "slug": "asset-origin",
    "label": "只用资产库参考",
    "summary": "旧版把一张厨房分镜当成白瓷壶。实拍只能使用人物、空景和道具资产。"
  },
  {
    "slug": "board-disguise",
    "label": "改名分镜混入上传包",
    "summary": "将原分镜以另一个名字做内容比对。命名和角色标签都不能改变它的身份。"
  },
  {
    "slug": "pack-files",
    "label": "资料包多余文件",
    "summary": "用旧包的隔离副本额外放入一张未登记的图片，模拟清单之外的上传文件。"
  },
  {
    "slug": "shot-clock",
    "label": "逐秒绑定表情和切镜",
    "summary": "旧版在九秒内逐项指定了五个构图。检查提示词中的时间区间与强制构图指令。"
  },
  {
    "slug": "voice-source",
    "label": "发声角色和配乐边界",
    "summary": "检查现场对白声样和配乐禁令，不能依赖剪辑后碰运气对口型。"
  },
  {
    "slug": "set-light",
    "label": "门槛光向与实景基准",
    "summary": "同场采用固定门口背景及光色设定。"
  },
  {
    "slug": "take-order",
    "label": "主表演段完整覆盖",
    "summary": "按实际顺序覆盖每一镜，禁止遗漏、重复或超时。"
  },
  {
    "slug": "cover-take",
    "label": "主机位与补拍分工",
    "summary": "不能把一串短特写直接当作完整表演。"
  },
  {
    "slug": "seated-actor",
    "label": "倚坐与站起冲突",
    "summary": "道士仍倚坐门边，原镜头突然站起。检查文字有没有明确约束。"
  },
  {
    "slug": "jug-identity",
    "label": "跨镜共用白瓷壶",
    "summary": "不同角色接触的白瓷壶必须取自相同的独立道具文件。"
  },
  {
    "slug": "jug-transfer",
    "label": "喝酒与还壶顺序",
    "summary": "把递、接、饮、还、倒空安排在同一条表演中。"
  },
  {
    "slug": "hand-continuity",
    "label": "持壶人和手别",
    "summary": "按时序核对共持、接手及余量，不能跳过交接。"
  },
  {
    "slug": "sword-launch",
    "label": "踏剑起飞节奏",
    "summary": "龙影尽早出现，助跑到站稳至少四秒。入洞、撞壁和梦醒有先后。"
  },
  {
    "slug": "jug-count",
    "label": "交接画面双壶",
    "summary": "调度图专用。按白釉高光的像素连通区识别重复壶，不用于真人视频。"
  },
  {
    "slug": "clean-plate",
    "label": "空景夹带人物",
    "summary": "林地、洞内和后厨只使用已核对的取景，避免人物或酒壶重复。"
  },
  {
    "slug": "board-size",
    "label": "画幅和重复画格",
    "summary": "图片需要可解码、尺寸达标且文件互不重复。"
  },
  {
    "slug": "role-ink",
    "label": "人物色块缺失",
    "summary": "验证蓝、灰两人确实出现在同一幅调度图中。"
  },
  {
    "slug": "set-match",
    "label": "同机位背景偏色",
    "summary": "固定校色小区，按通道比较相同机位。此规则不比较不同机位的肤色。"
  },
  {
    "slug": "sound-conform",
    "label": "字幕和音轨对齐",
    "summary": "核对全片场镜时间、原字幕和实际音轨文件。不能据此判定嘴形。"
  }
].map(item => ({...item, path: EVAL_ROOT + "/dataset/" + item.slug, folder:"ai_videos/_internal/eval_cases/"+item.slug}));
export type IndependentCase = typeof INDEPENDENT_CASES[number];
export const EVAL_TEST_CASES = [FIRST_TEST_CASE, MATERIAL_LABELS_CASE, ST17_CASE, ...IMAGE_CASES, ...INDEPENDENT_CASES] as const;

''')
swap(p,'  const configured = EVAL_TEST_CASES.find', '  const independent = INDEPENDENT_CASES.find(c => c.slug === run.dataset.id);\n  if (independent) return independent.path;\n  const configured = EVAL_TEST_CASES.find')
d=u/'components/evals'
swap(d/'EvalSuitePage.tsx','import { EvalBlockingCases }','import { EvalBlockingCase }')
swap(d/'EvalSuitePage.tsx','import { BLOCKING_CASE }','import { INDEPENDENT_CASES }')
swap(d/'EvalSuitePage.tsx','  if (pathname === BLOCKING_CASE.path) return <EvalBlockingCases />;',"""  const fixture = INDEPENDENT_CASES.find(c => c.path === pathname);
  if (fixture) return <EvalBlockingCase key={fixture.slug} item={fixture} />;""")
swap(d/'EvalCaseCatalog.tsx','import { BLOCKING_CASE,','import { INDEPENDENT_CASES,')
t=(d/'EvalCaseCatalog.tsx').read_text('utf8')
swap(d/'EvalCaseCatalog.tsx',t[t.index('    <section'):t.index('    <section',t.index('    <section')+1)],'''    {INDEPENDENT_CASES.map(item => <section key={item.slug} className="test-case-finding">
      <h2><Link to={item.path}>{item.label}</Link></h2><p>{item.summary}</p>
    </section>)}
''')
css=d/'EvalSuite.css'
css.write_text(css.read_text('utf8').split('.pal-eval {')[0].rstrip()+'\n','utf8')
