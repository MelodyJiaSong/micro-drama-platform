"""Check the game reel against its local recordings, event lists and paired review pages."""
import argparse
from bisect import bisect_right
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
from urllib.parse import parse_qs, urlsplit

DRAMA = Path(__file__).resolve().parents[3]
ROOT = DRAMA.parents[1]
def read(p):
    return p.read_text(encoding='utf-8-sig')
def data(p):
    return json.loads(read(p))
def need(ok, message):
    if not ok:
        raise ValueError(message)
def digest(p):
    h = sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(2**20), b''):
            h.update(block)
    return h.hexdigest()
def frames(p):
    times = []
    with p.open('rb') as raw:
        while True:
            head = raw.read(40)
            if not head:
                break
            t, *_, idx, size = struct.unpack('<10I', head)
            need(idx == len(times) and size > 0, '原片帧序错误')
            times.append(t)
            raw.seek(4 * size, 1)
        need(raw.tell() == p.stat().st_size, '原片尾部残缺')
    return times
def points(page, other):
    return any(parse_qs(urlsplit(x['href']).query).get('path') == [other] for x in page.get('navigation', []))
def check_segment(c, poses, rate, events, clock):
    a, b = c['at'], c['stop']
    need(a < b and c['speed'] > 0, '无效的游戏时间段')
    need(len(c['index']) == round((b-a)*rate/1000/c['speed']) == c['frames'], '片段长度与原速不符')
    need(c['sound'] == [[t, key] for t, kind, key in events if a <= t < b and kind == 'sfx'], '音效触发遗漏、错序或重复')
    # A game can render several states at the same millisecond. Only the last has display time.
    projected = [bisect_right(clock, a + i*1000/rate*c['speed'])-1 for i in range(c['frames'])]
    need(projected == c['index'], '原帧映射与实际游戏时钟不符')
    visible = set(projected)
    required = {j for j,t in enumerate(clock) if a <= t < b and (j+1 == len(clock) or t < clock[j+1])}
    need(required.issubset(visible), '跳过了短暂出现的画面，请补慢放或提高导出帧率')
    need(poses and poses[0]['gameMs'][0] == a and poses[-1]['gameMs'][1] == b, '缺少片头或收尾')
    cursor = a
    for shot in poses:
        t, u = shot['gameMs']
        need(cursor == t and t < u, '分解时段不连续')
        cursor = u
        j = shot['pose']
        need(j in visible and t <= clock[j] == shot['poseTime'] < u,'关键帧不在对应的可见动作内')
        for ts, when in [(t,shot['t']), (u,shot['end'])]:
            need(abs((when*rate-c['start']) - (ts-a)*rate/1000/c['speed']) <= .501, '网页时点与原片错位')
    return len(required)
def verify(base):
    base = base.resolve()
    p = data(base/'preview.json')
    e = data(base/'_internal/evidence.json')
    cfg = data(base/'_internal/capture_plan.json')
    need(digest(ROOT/p['video']) == p['sha256'] == e['sha'], '审看链接仍指向其他原片')
    nav = data(DRAMA/'2_世界观人设/_internal/review_navigation.json')
    where = base.relative_to(ROOT).as_posix()
    need(any(r['path'] == where for r in nav['sourceReels']), '左栏缺少实机入口')
    need(cfg['reviews'], '缺少对应的改编审看页')
    for path in cfg['reviews']:
        q = data(ROOT/path/'preview.json')
        need(points(p,path) and points(q,where), '实机和改编之间缺少互链')
        need(any(r['path'] == path for group in ('sceneCuts','scenePreviews') for r in nav[group]), '左栏缺少改编入口')
        need(digest(ROOT/q['video']) == q['sha256'], '改编视频版本与页面不符')
    rate = cfg['fps']
    need(len(p['items']) == len(e['markers']) > 0,'网页和采集分解数量不同')
    for row, m in zip(p['items'],e['markers']):
        need(all(m[k] == row[k] for k in ('shot','image','t','end','chapter')), '时间线条目不一致')
        need(digest(ROOT/m['image']) == m['sha256'], '抓帧文件和记录不同')
    need(set(c['name'] for c in e['clips']) == set(cfg['runs']), '漏了整段复玩')
    need(cfg['actions'] and cfg['runs'], '未声明本场要核对的动作')
    reports = []
    cursor = 0
    covered = {}
    for c in e['clips']:
        tag = c['name']
        need(c['start'] == cursor, '素材合剪有空档或重叠')
        cursor += c['frames']
        src = ROOT/cfg['runs'][tag]
        need(digest(src/'frames.dat') == c['source']['raw'] and digest(src/'events.tsv') == c['source']['events'], '录屏或事件记录发生变化')
        events = [(int(x[0]),x[5],int(x[6])) for x in csv.reader(read(src/'events.tsv').splitlines(),delimiter='\t')]
        poses = [x for x in e['markers'] if x['source']==tag]
        count = check_segment(c,poses,rate,events,frames(src/'frames.dat'))
        reports.append(dict(run=tag,visible=count,markers=len(poses)))
        covered[tag] = c
    need(abs(p['duration']*rate-cursor)<.01,'网页与素材总长不同')
    for action in cfg['actions']:
        takes = [covered[t] for t in action['takes']]
        need(len(takes) >= 2 and len(set(cfg['runs'][x['name']] for x in takes)) == len(takes), '关键动作需要两次独立复玩')
        need(any(c['speed']==1 for c in takes),'缺少原速对照')
        # Expectations belong to this capture plan. Never impose this game's rhythm on another scene.
        for c in takes:
            keys = set(action['codes'])
            seq = [(t,k) for t,k in c['sound'] if k in keys]
            need([k for _,k in seq] == action['codes'], '丢失动作节点或误合并相邻触发')
            need([t-seq[0][0] for t,k in seq] == action['offsets'], '动作间隔与本次取材计划不符')
    return dict(sha=p['sha256'],source=where,reviews=cfg['reviews'],runs=reports)
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reel',type=Path)
    parser.add_argument('--require-fidelity', action='store_true', help='本次送审要求已登记原作还原度对照')
    args = parser.parse_args()
    # Historical reels may predate capture_plan.json. Never substitute a different episode's evidence.
    base = args.reel.resolve()
    nav = data(DRAMA/'2_世界观人设/_internal/review_navigation.json')
    entries = [(ROOT/item['path']).resolve() for item in nav.get('fidelity', [])]
    reports = []
    for p in entries:
        need(p.is_relative_to(DRAMA) and p.name == 'report.json', '对照路径越界')
        record = data(p)
        if base.relative_to(ROOT).as_posix() in (record['game'], record['preview']):
            reports.append(p)
    if args.require_fidelity and not reports:
        parser.error('当前版本没有原作对照，不能视作已还原')
    if not reports or (base/'_internal/capture_plan.json').is_file():
        print(json.dumps(verify(base), ensure_ascii=False))
    if reports:
        from fidelity.check import verify as check_fidelity
        issues = []
        for path in reports:
            issues.extend(check_fidelity(path))
        print(f'原作对照核验 {len(reports)} 份，{len(issues)} 项未解决', *issues, sep='\n')
        raise SystemExit(int(bool(issues)))

