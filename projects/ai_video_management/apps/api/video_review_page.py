"""本机审阅页。只有复盘页启用固定的编号复制脚本。"""
import base64
import hashlib
import json
import time
from html import escape
from urllib.parse import quote

from fastapi.responses import HTMLResponse
from tools import video_review as review
from tools.visual_usage import LOCAL, PURPOSES

CSS = """
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#152f30;font:15px/1.7 system-ui,'Microsoft YaHei',sans-serif}
main{width:min(1050px,94%);margin:24px auto 125px}nav,footer,.line{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
nav{padding:0 0 22px;font-size:14px}a{color:#006b60;text-underline-offset:4px}nav a,article a{text-decoration:none}
h1,h2,p{margin:0 0 8px}h1{font-size:28px;letter-spacing:.025em}h2{font-size:18px}small,.meta{font-size:13px;color:#52696b}
section,article,header{padding:23px 27px;border-radius:15px;background:white;border:1px solid #dce4e2;margin-bottom:15px;overflow-wrap:anywhere}
header{background:#113536;color:#fff;border:0}header small{color:#bcd5d2}.stats{display:flex;gap:5%;flex-wrap:wrap;margin:17px 0 10px}
.stats b{font-size:29px;display:block;font-weight:550;color:#bef4db}em{font-style:normal;color:#85440a;background:#fff1ce;padding:5px 10px;border-radius:6px;font-size:13px}
strong{color:#006951}summary{cursor:pointer;color:#006b60;padding-top:8px}pre{white-space:pre-wrap;font:inherit;background:#f5f8f7;padding:15px;border-radius:8px}
.shot{display:grid;grid-template-columns:minmax(150px,26%) 1fr;gap:21px;padding:16px 0;border-bottom:1px solid #eee}
.media-use{padding:9px 14px;margin-top:12px;background:#edf8f4;border-radius:9px}
.media-use.local{background:#f0f3f6}.media-use.local summary{color:#435467}
.media-use summary{padding:0;font-weight:600}.media-use small{display:block}.media-use li+li{margin-top:6px}
img,video{width:100%;max-height:196px;object-fit:contain;border:1px solid #ddd;border-radius:8px}ul{padding-left:20px}
footer{position:fixed;bottom:0;left:0;right:0;background:white;padding:15px max(3%,calc((100% - 1000px)/2));border-top:1px solid #dae4e1;box-shadow:0 -4px 18px #16353609}
button{font:inherit;font-weight:bold;cursor:pointer;background:#08735c;color:white;border:none;border-radius:9px;padding:13px 20px}
button:hover{background:#055543}button:disabled{background:#e9eeee;color:#526565;cursor:default}
@media(max-width:640px){.shot{grid-template-columns:1fr}header,article,section{padding:15px}footer{gap:6px;font-size:13px}button,form{width:100%}.stats b{font-size:22px}h1{font-size:23px}main{margin-bottom:165px}}
"""


def page(title, body, status=200, *, script=''):
    policy = ''
    if script:
        digest = base64.b64encode(hashlib.sha256(script.encode('utf8')).digest()).decode('ascii')
        policy = f"script-src 'sha256-{digest}'; "
        body += f'<script>{script}</script>'
    return HTMLResponse(f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} · 视频生成</title>
<style>{CSS}</style><link rel="stylesheet" href="/navigation-host.css"><iframe id="project-navigation" title="项目导航" src="/__navigation"></iframe><main><nav><a href="/video-review">制作管理　/　视频生成清单</a>
</nav><h1>{escape(title)}</h1>{body}</main></html>""",
        status_code=status, headers={'Cache-Control': 'no-store', 'Referrer-Policy': 'same-origin', 'X-Frame-Options': 'DENY',
            'Content-Security-Policy': policy + "default-src 'none'; style-src 'self' 'unsafe-inline'; frame-src 'self'; img-src 'self'; media-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"})


def stats(plan):
    rows = plan['rows']
    count = len({shot['key'] for row in rows for shot in row['shots']})
    seconds = sum(r['seconds'] for r in rows)
    known = (plan['model'] == 'seedance2.5' and plan['resolution'] == '720p'
             and all(f['kind'] != 'video' for r in rows for f in r['inputs']))
    return count, len(rows), seconds, f'约 {seconds * 20}' if known else '待核价'


def index_page():
    from apps.api.scene_review_page import index_links
    from tools.scene_review import active
    entries = []
    for path in review.QUEUE.glob('*/review.json'):
        batch = path.parent.name
        try:
            record = review.load(batch)
            plan = record['plan']
            count, jobs, seconds, credits = stats(plan)
        except (OSError, KeyError, ValueError):
            continue
        state = '已确认 · 查看回执' if (path.parent / 'clicked.json').exists() else '待你确认'
        if review.needs_usage(plan) and not (path.parent / 'clicked.json').exists():
            state = '旧清单只读 · 需补登记'
        if not (path.parent / 'clicked.json').exists() and (not review.current(batch, plan) or not active(batch, record)):
            continue
        entries.append((record['created'], f"""<article><a href="/video-review/{batch}"><h2>{escape(plan['source'])}</h2>
        {count} 镜 · {jobs} 条 · {seconds} 秒 · {credits} 积分　<strong>{state} →</strong></a>
        <p class="meta">{escape(record['created'])} · {batch[:8]}</p></article>"""))
    return page('视频生成清单', index_links() + (''.join(x for _, x in sorted(entries, reverse=True)) or
        '<section><h2>暂无待生成视频</h2>准备好镜头后，你可以在这里逐条核对，在当前对话明确说「出片」或在页面确认。图片和声音仍按原流程处理。</section>')
        + '<a href="/video-review/example">查看只读示例 · 仙剑 EP1，3 镜 / 28 镜 ↗</a>')


def media(ref):
    return '/api/media?path=' + quote(ref['path'], safe='/')


def file_list(files: list[dict], heading: str, *, local: bool = False) -> str:
    labels = LOCAL if local else PURPOSES
    links = []
    for ref in files:
        label = labels.get(ref.get('purpose'), '')
        role = ' · '.join(filter(None, (label, ref.get('role'), ref['sha256'][:12])))
        name = ' '.join(filter(None, (ref.get('tag'), ref['name'])))
        links.append(f'<li><a href="{media(ref)}" target="_blank" rel="noopener">{escape(name)} ↗</a>'
                     f'<small>{escape(role)}</small></li>')
    return (f'<details class="media-use{" local" if local else ""}"{"" if local else " open"}>'
            f'<summary>{heading}（{len(files)} 份）</summary><ul>{"".join(links)}</ul></details>')


def row_html(row, state, known):
    cost = f'约 {20 * row["seconds"]} 积分' if known else '待核价'
    refs = {f['tag']: f for f in row['inputs']}
    body = f"""<article><div class="line"><strong>{escape(row['group'])}　·　{len(row['shots'])} 镜合计生成 1 条</strong>
    <b>{row['seconds']} 秒 · {cost}　{escape(state)}</b></div><p>生成原因　{escape(row['reason'])}</p>"""
    for s in row['shots']:
        if s['view'] == '本地机位':
            visual = '<small>位置图仅供本地校准，不上传</small>'
        else:
            ref = refs[s['view']]
            url = media(ref)
            visual = (f'<a href="{url}" target="_blank" rel="noopener"><img src="{url}" alt="机位位置图" loading="lazy"></a>'
                      if ref['kind'] == 'image' else f'<video src="{url}" preload="none" controls></video>')
            visual += f"<small>{escape(ref['tag'])} · {escape(ref['name'])}</small>"
        body += f"""<div class="shot"><div>{visual}</div>
        <div><h2>{escape(s['title'])}</h2><p>{escape(s['detail'])}</p><p>{escape(s['note'])}</p>
        <small>{escape(s['key'])}　{escape(s['badge']) or '剪辑用时 ' + str(s['seconds']) + ' 秒'}</small></div></div>"""
    if 'previewOnly' in row:
        body += file_list(row['inputs'], '生成参考 · 发给模型')
        body += file_list(row['previewOnly'], '仅预览 · 不上传', local=True)
    else:
        body += file_list(row['inputs'], '原清单参考文件')
    return body + f"""<details><summary>完整生成提示词</summary><pre>{escape(row['prompt'])}</pre></details></article>"""


def submission_status(plan, batch):
    """Return a read-only snapshot. A submission receipt is not a finished take."""
    folder = review.QUEUE / batch
    count = 0
    stopped = ''
    states = []
    stamp = folder / 'recovery.json'
    try:
        resume = json.loads(stamp.read_bytes())['approval']['index'] if stamp.is_file() else None
    except (OSError, ValueError, KeyError, TypeError):
        return '正在核对恢复记录，请勿重提', ['等待核对'] * len(plan['rows']), False
    for i, row in enumerate(plan['rows']):
        path = folder / (f'{i}.recovery.json' if i == resume else f'{i}.json')
        try:
            status = json.loads(path.read_bytes())
            if 'stopped' in status:
                stopped = row['group']
                states.append('已停止，请核对原请求 ' + status['request_id'])
            else:
                sid = status['receipt']['submit_id']
                if not sid:
                    raise ValueError('无回执编号')
                states.append('已提交 · ' + str(sid))
                count += 1
        except (OSError, ValueError, KeyError, TypeError):
            states.append('未提交' if stopped else '尚无回执，请勿重提')
    total = len(states)
    summary = f'已提交 {count}/{total} 条'
    if stopped:
        return summary + f' · {stopped} 已停止，请核对原请求', states, False
    if count == total:
        return summary + ' · 平台已接收，生成结果另查', states, False
    last = max((p.stat().st_mtime for p in folder.glob('*.json')), default=0)
    pending = time.time() - last < 1200
    note = '等待平台回执，请勿重提' if pending else '回执未齐，请核对原请求'
    return summary + ' · ' + note, states, pending


def review_page(plan, batch=None, confirmation=None):
    folder = review.QUEUE / batch if batch else None
    clicked = folder and (folder / 'clicked.json').exists()
    if batch and not clicked and not review.current(batch, plan):
        return page('此清单已被替换', '<a href="/video-review">查看最新清单</a>', 409)
    title = '只读示例 · 仙剑 EP1' if not batch else ('已确认 · 提交记录' if clicked else '请核对本次视频生成范围')
    progress = submission_status(plan, batch) if clicked else None
    response = page(title, review_body(plan, batch, confirmation, progress=progress))
    if progress and progress[2]:
        response.headers['Refresh'] = '15'
    return response


def review_body(plan: dict, batch: str | None, confirmation: str | None, *, progress=None) -> str:
    shots, jobs, seconds, credits = stats(plan)
    folder = review.QUEUE / batch if batch else None
    clicked = folder and (folder / 'clicked.json').exists()
    if clicked:
        note, states, _ = progress or submission_status(plan, batch)
    else:
        note = '历史素材演示，未创建新任务' if not batch else '待确认，可在当前对话说「出片」或点击下方按钮'
        if batch and review.needs_usage(plan):
            note = '旧清单只读，请登记素材用途后重新送审'
        states = [''] * len(plan['rows'])
    cost = '按历史单价 20 积分/秒估算，实际以平台扣费为准。' if credits != '待核价' else '暂无可靠单价，可能产生积分费用。'
    body = f"""<header><div class="line"><b>{escape(plan['model'])}　{escape(plan['ratio'])}　{escape(plan['resolution'])}</b>
    <em>{escape(note)}</em></div><div class="stats"><span>资料覆盖<b>{plan['total']} 镜</b></span>
    <span>本次范围<b>{shots} 镜</b></span><span>生成视频<b>{jobs} 条</b></span>
    <span>生成时长<b>{seconds} 秒</b></span><span>预计积分<b>{credits}</b></span></div>
    <small>{cost}每组只生成一条，未列出的镜头不会提交。<br>{escape(plan['source'])}</small></header>"""
    if plan.get('previewOnly'):
        body += file_list(plan['previewOnly'], '全片仅预览 · 不上传', local=True)
    for row, state in zip(plan['rows'], states):
        body += row_html(row, state, credits != '待核价')
    if clicked:
        channel = json.loads((folder/'clicked.json').read_bytes()).get('approval', {}).get('channel', 'page')
        method = '聊天明确出片' if channel == 'chat' else '页面确认'
        if (folder/'recovery.json').is_file():
            method += ' · 聊天授权恢复原批次上传'
        body += f'<p>{method} · 收到确认不代表出片完成，逐条以平台回执为准。</p>'
    if not batch:
        control = '<button disabled>仅供查看，不能生成</button>'
    elif clicked:
        control = f'<a href="/video-review/{batch}">刷新回执</a>'
    elif review.needs_usage(plan):
        control = '<button disabled>旧清单仅供查看</button>'
    else:
        control = f"""<form method="post" action="/video-review/{batch}"><button type="submit" name="confirm"
        value="{confirmation}">确认出片 · {shots} 镜 · {jobs} 条视频</button></form>"""
    body += f'<footer><b>{shots} 镜　/　{jobs} 条　/　{seconds} 秒　/　{credits} 积分</b>{control}</footer>'
    return body
