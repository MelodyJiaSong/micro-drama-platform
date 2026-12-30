"""逐场复盘。看片与资料展开只有同源读取。"""
from html import escape as e
from urllib.parse import quote

from tools import video_review as review
from tools.scene_review import EPISODES, Data, Episode, Scene, local, sha
from apps.api.video_review_page import media, review_body, submission_status

COPY_KEY = """
document.querySelectorAll('.copy-key').forEach(button => {
  const code = button.previousElementSibling;
  let timer;
  button.addEventListener('click', async event => {
    event.preventDefault();
    event.stopPropagation();
    clearTimeout(timer);
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = '已复制';
    } catch {
      const range = document.createRange();
      range.selectNodeContents(code);
      const selected = window.getSelection();
      selected.removeAllRanges();
      selected.addRange(range);
      button.textContent = '请手动复制';
    }
    timer = setTimeout(() => {button.textContent = '复制编号'}, 2200);
  });
});
"""

STYLE = """
.case:target{outline:2px solid #16826b;outline-offset:2px}
.diagnosis{border-top:1px solid var(--edge);background:#fff}
.diagnosis summary{padding:10px 22px;font-size:14px;font-weight:600;background:#fafcfb}
.diagnosis summary small{font-weight:400;margin-left:12px}
.diagnosis .cols{gap:0}.diagnosis .cols>div{padding:15px 22px 0}
.diagnosis .cols>div+div{border-left:1px solid var(--edge)}
.diagnosis h4{margin:0 0 5px;color:#164b45;font-size:14px}
.diagnosis p{font-size:14px;color:#344e4c;margin:0 0 15px}
.diagnosis .source{display:block;border-top:1px solid #eef2f0;padding:10px 22px}
@media(max-width:640px){.diagnosis .cols>div{padding:0 15px}.diagnosis .cols{padding-top:13px}
.diagnosis .cols>div+div{border:0}.diagnosis summary,.diagnosis .source{padding:10px 15px}.diagnosis summary small{display:block;margin:0}}
.key-wrap{display:inline-flex;align-items:center;gap:7px;flex-wrap:wrap}
.key-wrap code{font:600 14px/1.6 Consolas,monospace;color:#114c49;user-select:all}
.key-wrap .copy-key{width:auto;min-width:74px;font:500 12px/1.6 system-ui;padding:4px 8px;color:#006554;background:#e4f1ed;border:1px solid #c1ded6;border-radius:6px}
.key-wrap .copy-key:hover{background:#ceebe3}
.recap{padding-top:12px;--edge:#d8e4df;--ink:#123f3d}
.recap header{background:linear-gradient(110deg,#103b39,#1d5650);margin-bottom:18px}
.recap header a{color:#ceffe9}.recap header h2{font-size:21px;margin:0}
.recap header .go{color:#133e36;background:#d5f3e2;border-radius:8px;padding:10px 17px;text-decoration:none;font-weight:600}
.watch{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.watch a{background:#fff;border:1px solid #c2dad3;padding:5px 11px;border-radius:7px;font-size:13px;text-decoration:none}
.recap header .watch a{font-size:14px;color:#16453d;padding:9px 13px;border:none;font-weight:600}
.watch a:hover{background:#d5f3e2}.round .watch a{padding:3px 9px}
.diagnosis .postcheck summary{font-weight:400;font-size:13px}.diagnosis .postcheck p{padding:10px 22px;margin:0}
.tabs,.recap .row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.tabs{margin:0 0 20px}.tabs a,.badge{padding:5px 11px;border-radius:7px;background:#e3f1e9;text-decoration:none;font-size:13px}
.tabs [aria-current]{background:#14504a;color:white}
.overview{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:30px}
.tile{min-width:0;text-decoration:none;background:white;border:1px solid var(--edge);border-radius:12px;overflow:hidden}
.tile:hover{border-color:#28786a;box-shadow:0 4px 12px #133d3911}
.tile .still{display:block;position:relative;background:#294a47}
.tile img{object-fit:cover;aspect-ratio:2.35;border-radius:0;border:0;display:block}
.tile b{position:absolute;left:10px;top:10px;background:#092b2bd9;color:#fff;padding:2px 9px;border-radius:5px}
.tile strong,.tile small{display:block;margin:9px 13px 0}.tile strong{color:var(--ink);font-size:16px}
.tile small{margin:2px 13px 11px}.scene-heading{border-bottom:2px solid #b6cdc5;padding-bottom:10px;margin:32px 0 14px;scroll-margin:16px}
.scene-heading h2{font-size:22px;margin:0}.scene-heading b{background:#15524d;color:#fff;padding:4px 10px;font-size:17px;border-radius:6px;margin-right:12px}
.round{margin:14px 0 9px}.round h3{font-weight:550;font-size:15px;margin:0;color:#3c605b}
.case{padding:0;overflow:hidden;margin:0 0 13px;border-radius:12px;scroll-margin-top:14px}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.case>details>summary{padding:0;list-style:none;color:#183634}
.case>details>summary::-webkit-details-marker{display:none}
.problem,.solution{padding:19px 22px;display:flex;flex-direction:column;gap:9px}
.problem{background:#fff}.solution{background:#f6fbf8;border-left:1px solid var(--edge)}
.case>details>summary:hover .switch{text-decoration:underline}
.case>details[open]>summary .switch:after{content:'收起镜头资料 −'}
.switch:after{content:'展开镜头资料 ＋'}.switch{color:#006754;font-size:13px;margin-top:auto}
.subject{font-weight:650;font-size:17px;line-height:1.55}.fix{color:#274c44;font-size:15px}
.problem .label,.solution .label{font-size:13px;letter-spacing:.06em;color:#64756e;font-weight:600}
.solution .label{color:#006754}.badge{color:#126555;font-weight:550}
.badge.pending{background:#fff0ce;color:#85440a}.badge.closed{background:#e7ebea;color:#49605c}
.expanded{padding:16px 22px;border-top:1px solid var(--edge)}.pair,.assets{display:grid;gap:15px;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.pair{margin:0 0 14px}.pair video{max-height:none;background:#102526;aspect-ratio:16/9;display:block}
.recap figure{margin:0;min-width:0}.recap figcaption{font-size:13px;margin-bottom:6px;color:#45615e}
.assets{grid-template-columns:repeat(auto-fill,minmax(min(180px,100%),1fr));margin-top:12px}
.assets figure{background:#f3f6f5;border-radius:10px;padding:9px}.assets img{height:135px;background:white}
.assets audio{width:100%;height:40px}.material{border-top:1px solid #dce4e2;padding:16px 0}
.recap pre{font-size:14px;max-height:420px;overflow:auto}.recap video,.recap img{display:block}
.recap .stamp{color:#536a67;font-variant-numeric:tabular-nums;font-size:13px}.stamp b{color:#14524d}
#queue{margin-top:34px;scroll-margin-top:14px;border-top:4px solid #185b50}.recap footer{position:static;padding:12px;box-shadow:none}
.recap footer button{font-size:15px}.queue-item{border-bottom:1px solid var(--edge);padding:10px 0}
@media(max-width:800px){.overview{grid-template-columns:repeat(2,minmax(0,1fr))}.problem,.solution{padding:15px}}
@media(max-width:640px){.pair,.cols{grid-template-columns:1fr}.solution{border-left:none;border-top:1px solid var(--edge)}
.expanded{padding:14px}.subject{font-size:16px}.scene-heading h2{font-size:19px}.overview{gap:9px}.tile strong{font-size:14px}
.tile b{left:5px;top:4px;font-size:12px}.tile img{aspect-ratio:1.7}.tile small{font-size:12px}.recap header h2{font-size:18px}}
"""


def index_links() -> str:
    folders = (review.ROOT / 'ai_videos').glob('*/episodes/*/_internal/scene_reviews/s*/0001.json')
    episodes = sorted({p.parents[3] for p in folders})
    if not episodes:
        return ''
    links = ''
    for path in episodes:
        drama, ep = path.parents[1].name, path.name
        url = '/'.join([EPISODES, quote(drama), quote(ep)])
        links += f'<a href="{url}">{e(drama)} · {e(ep.upper())} 整集复盘 →</a>'
    return f'<style>{STYLE}</style><h2>整集看片</h2><div class="tabs">{links}</div>'


def clock(t: float) -> str:
    return f'{int(t//60):02}:{t%60:05.2f}'


def assets(refs: list[Data]) -> str:
    cards = []
    for f in refs:
        url = media(f)
        tag = e(f['tag'])
        title = e(f['role'])
        if f['kind'] == 'image':
            visual = f'<a href="{url}" target="_blank" rel="noopener"><img loading="lazy" src="{url}" alt="{title}"></a>'
        else:
            kind = 'audio' if f['kind'] == 'audio' else 'video'
            visual = f'<{kind} controls preload="none" src="{url}"></{kind}>'
        cards.append(f'''<figure><figcaption><b>{tag}</b>　{title}</figcaption>{visual}
          <a href="{url}" download title="{e(f["path"])}">下载原件 ↓</a>
          <small title="{e(f['sha256'])}">{e(f["sha256"][:12])}</small></figure>''')
    return '<div class="assets">'+''.join(cards)+'</div>'


def material(m: Data) -> str:
    text = f'''<div class="material"><div class="line"><strong>{e(m['role'])}</strong>
        <small>{e(m['label'])}</small></div>'''
    if m.get('video'):
        url = media(dict(path=m['video']))
        text += f'''<a href="{url}" target="_blank" rel="noopener">播放原片 ↗</a>　
                   <small>{e(m.get('model',''))} · {e(m.get('spec',''))}</small>'''
    if m.get('prompt'):
        p = local(m['prompt'])
        if p.is_file() and sha(p) == m['promptHash']:
            text += f'''<details open><summary>完整 Prompt · 本条实用原文</summary>
                     <pre>{e(p.read_text(encoding="utf8"))}</pre></details>'''
        else:
            text += '<p>当时的提示词缺失或已变更，待核对。</p>'
    return text + f'<b>输入参考 · {len(m["refs"])} 份</b>' + assets(m['refs']) + '</div>'


def pair(r: Data, shots: list[str]) -> str:
    body = ''
    for label, field in [('修改前', 'before'), ('试剪后', 'after')]:
        v = r.get(field)
        if not v:
            continue
        items = [v['items'][key] for key in shots]
        t, end = min(i['t'] for i in items), max(i['end'] for i in items)
        url = media(dict(path=v['video']))+f'#t={t:.3f},{end:.3f}'
        poster = media(dict(path=items[0]['image'])) if items[0]['image'] else ''
        body += f'''<figure><figcaption class="line"><b>{label}　{clock(t)} – {clock(end)}</b>
                 <a href="/episode-preview?path={quote(v['path'])}&amp;v={v['sha256'][:12]}">打开整集 ↗</a></figcaption>
                 <video controls playsinline preload="none" poster="{poster}" src="{url}"></video></figure>'''
    return f'<div class="pair">{body}</div>'


def analysis_html(a: Data | None) -> str:
    if not a:
        return '<div class="meta">此轮尚未补齐四项复盘。</div>'
    post = ''
    if a.get('postcheck'):
        post = f'''<details class="postcheck"><summary>补充 · 生成后的检查记录</summary>
          <p>{e(a['postcheck'])}</p><small class="source">{e(a.get('postEvidence',''))}</small></details>'''
    return f'''<div class="diagnosis"><details open>
      <summary>四项复盘<small>生成前　{e(a.get("precheck","待核对"))}　·　评测建议　{e(a["decision"])}</small></summary>
      <div class="cols"><div>
        <h4>01　为什么会发生？</h4><p>{e(a["cause"])}</p>
        <h4>02　生成视频前能发现什么？为什么没拦住？</h4><p>{e(a["miss"])}</p>
      </div><div>
        <h4>03　提交生成前怎么改？</h4><p>{e(a["prevention"])}</p>
        <h4>04　需要新用例吗？现有测试漏在哪里？</h4>
        <p><strong>{e(a["decision"])}</strong>　{e(a["rationale"])}</p>
      </div></div><small class="source">核对依据　{e(a["evidence"])}</small>
    </details>{post}</div>'''


def issue_html(r: Data, i: Data, num: int, current: bool, clicked: bool, code: str) -> str:
    shots = i['shots']
    before = r['before']['items']
    after = r.get('after')
    first = before[shots[0]]
    shot = ' / '.join(e(k.split('_',1)[1]) for k in shots)
    origin = '你指出' if i['origin']=='user' else '复查发现'
    state = {'edited':'已剪辑 · 待看片', 'pending':'待重出', 'closed':'已关闭',
             'noted':'已记录 · 未列入重出'}[i['state']]
    if current and clicked:
        state = '已确认 · 核对回执'
    if not current:
        state += ' · 后续有更新'
    details = ' '.join(e(before[key]['detail'] or '') for key in shots)
    subtitle = ' '.join(dict.fromkeys(e(before[key].get('subtitle') or '') for key in shots)).strip()
    dialogue = f'<p class="meta">对白　{subtitle}</p>' if subtitle else ''
    timing = f"试剪后 {clock(after['items'][shots[0]]['t'])}" if after else ''
    missing = f'<p>{e(i["missing"])}</p>' if i.get('missing') else ''
    materials = ''.join(material(m) for m in i.get('materials', []))
    anchor = code if current else f'{code}-r{num}'
    return f'''<article class="case" id="{e(anchor)}"><details id="{shots[0].split('_')[0]}-r{num}-{e(i['id'])}"><summary class="cols">
        <span class="problem">
          <span class="line"><span class="key-wrap"><code>{e(code)}</code><button type="button" class="copy-key"
            aria-live="polite" aria-label="复制问题编号 {e(code)}">复制编号</button></span>
            <span class="stamp"><b>{shot}</b>　{clock(first['t'])}　·　{origin}</span></span>
          <span class="subject">{e(i['problem'])}</span>
          <span class="stamp">{details}</span>
          <span class="switch"></span>
        </span>
        <span class="solution">
          <span class="line"><span class="label">解决方案</span><span class="badge {i['state']}">{state}</span></span>
          <span class="fix">{e(i['solution'])}</span><span class="stamp">{timing}</span>
        </span>
        </summary><div class="expanded">{dialogue}{pair(r,shots)}{missing}{materials}</div></details>
        {analysis_html(i.get('analysis'))}</article>'''


def watch_links(r: Data, scene: str = '', previous: bool = False) -> str:
    cut = r.get('after') or r['before']
    def link(v: Data, label: str, audio: bool = False) -> str:
        href = '/episode-preview?path=' + quote(v['path'])
        if audio:
            href += '&audio=1'
        if scene:
            href += '&scene=' + quote(scene)
        href += '&v=' + v['sha256'][:12]
        return f'<a href="{e(href)}" target="_blank" rel="noopener">{label} ↗</a>'
    links = link(r['storyboard'], '有声预览', True) if r.get('storyboard') else ''
    links += link(cut, '成片 · 试剪')
    if previous and cut['sha256'] != r['before']['sha256']:
        links += link(r['before'], '修改前')
    return f'<div class="watch">{links}</div>'


def rounds(s: Scene) -> str:
    html = ''
    for num, r in reversed(list(enumerate(s.rounds, 1))):
        html += f'''<div class="line round" id="{s.key[-1]}-round-{num}"><h3>第 {num:02} 轮　{e(r['title'])}</h3>
                 <span class="stamp">{e(r['at'][:10])}　·　{len(r['issues'])} 个问题</span>
                 {watch_links(r,s.key[-1],previous=True)}</div>'''
        html += ''.join(issue_html(r,i,num,s.latest[i['id']] is i,(i['id'], num) in s.receipt_history,s.codes[i['id']]) for i in r['issues'])
    return html


def shot_inputs(s: Scene) -> str:
    """The scene review links to the same audited inputs as the episode navigator."""
    from tools import scene_assets
    if not (s.episode / scene_assets.FILE).is_file():
        return ('<section role="alert">本集未登记逐场选包，不能核验正式输入。</section>'
                if (s.folder / "shot_inputs.json").is_file() else "")
    try:
        doc = scene_assets.load(s.episode)
    except (ValueError, OSError):
        return '<section role="alert">本集选包表未通过校验。</section>'
    drama, episode, scene = s.key
    key = episode + "_" + scene
    if key not in doc.scenes:
        return '<section role="alert">本场未登记逐镜输入。</section>'
    query = quote("/".join([drama, episode, key]), safe="")
    return (f'<section id="inputs"><h2>本场 Seedance 拟用输入</h2>'
            f'<a class="go" href="/seedance-inputs?scene={query}">'
            '查看逐镜 Prompt、上传原件和校验结果 →</a></section>')


def scene_body(ep: Episode, s: Scene) -> str:
    if s in ep.related:
        return f'''<style>{STYLE}</style><div class="recap"><header class="line">
            <h2>{len(s.latest)} 个问题　·　仅供复盘</h2>
            {watch_links(s.rounds[-1],s.key[-1])}</header>{shot_inputs(s)}{rounds(s)}</div>'''
    tabs = f'<a href="{e(ep.url)}#{s.key[-1]}">← 整集复盘</a>'
    for other in ep.scenes:
        active = ' aria-current="page"' if other is s else ''
        tabs += f'<a href="{e(other.url)}"{active}>{other.key[-1].upper()}　{e(other.name)}</a>'
    return f'''<style>{STYLE}</style><div class="recap"><div class="tabs">{tabs}</div>
        <header class="line"><h2>{len(s.latest)} 个问题　·　{len(s.pending)} 个需重出</h2>
        {watch_links(s.rounds[-1],s.key[-1])}
        <a class="go" href="{e(ep.url)}#queue">整集出片清单 →</a></header>{shot_inputs(s)}{rounds(s)}</div>'''


def queue(ep: Episode, batch: str | None, record: Data | None, confirmation: str | None) -> str:
    body = '<section id="queue"><div class="line"><h2>整集出片清单</h2><a href="#top">返回顶部 ↑</a></div>'
    for previous in sorted(ep.receipts):
        plan = review.load(previous)['plan']
        progress = submission_status(plan, previous)
        body += f'<details><summary>{e(progress[0])} · 查看回执 {previous[:8]}</summary>'
        body += review_body(plan, previous, None, progress=progress) + '</details>'
    if ep.receipts and not ep.pending:
        body += '<p>已收到本批确认。请展开上方回执查看每条进度，未收到成功回执前请勿重提。</p>'
    elif not ep.pending:
        body += '<p>本集目前没有需要提交的镜头。</p><button disabled>确认生成 0 镜 · 0 条视频</button>　<strong>0 积分</strong>'
    elif record:
        body += review_body(record['plan'],batch,confirmation)
    else:
        for scene in ep.scenes:
            for item in scene.pending:
                code = e(scene.codes[item['id']])
                body += f'''<div class="queue-item"><a href="#{code}">{code} · {e(' / '.join(item['shots']))}</a>　
                            {e(item['problem'])}</div>'''
        body += '<p>整集清单尚未备齐，或已有新一轮反馈。</p><button disabled>待备齐并校验整集资料</button>'
    return body+'</section>'


def episode_body(ep: Episode, batch: str | None, record: Data | None, confirmation: str | None) -> str:
    latest = max((r for s in ep.scenes for r in s.rounds),key=lambda r:r['at'])
    total = sum(len(s.latest) for s in ep.scenes)
    edited = sum(i['state']=='edited' for s in ep.scenes for i in s.latest.values())
    body = f'''<style>{STYLE}</style><div class="recap" id="top">
      <header class="line"><div><small>{e(latest['title'])}　·　{len(ep.scenes)} 场</small>
      <h2>{total} 个问题　·　{edited} 个已剪辑　·　{len(ep.pending)} 个需重出</h2></div>
      <div class="row">{watch_links(latest)}
      <a class="go" href="#queue">整集出片清单 ↓</a></div></header>'''
    tiles = ''
    sections = ''
    for scene in ep.scenes:
        key = scene.key[-1]
        view = scene.rounds[-1]
        item = next(iter((view.get('after') or view['before'])['items'].values()))
        image = f'<img src="{media(dict(path=item["image"]))}" alt="">' if item['image'] else ''
        tiles += f'''<a class="tile" href="#{key}"><span class="still">{image}<b>{key.upper()}</b></span>
          <strong>{e(scene.name)}</strong><small>{len(scene.latest)} 个问题　·　{len(scene.pending)} 个需重出</small></a>'''
        sections += f'''<div class="line scene-heading" id="{key}"><h2><b>{key.upper()}</b>{e(scene.name)}</h2>
                      <a href="{e(scene.url)}">单独查看本场 →</a></div>{rounds(scene)}'''
    related = ''.join(f'<a href="{e(s.url)}">{e(s.part.upper())} · {e(s.name)}　单独复盘 →</a>' for s in ep.related)
    return body+f'<div class="overview">{tiles}</div><div class="tabs">{related}</div>'+sections+queue(ep,batch,record,confirmation)+'</div>'


