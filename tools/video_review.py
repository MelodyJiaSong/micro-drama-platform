"""从已验证的预览明示选组，只生成审阅清单。没有提交命令。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import preview_handoff, visual_usage
from tools.reference_use import ReferencePolicy, batch_policy
from tools.production_checklist import ROOT, STATE, ProductionChecklist, is_drama_path

QUEUE = ROOT / '.audit/video_review'
SAMPLE = 'ai_videos/xianjian_retake/episodes/ep01/previews/ep01_inn053_inputs/audio_preview.json'


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def needs_usage(plan: dict) -> bool:
    return is_drama_path(Path(plan['source'])) and plan.get('visualUsageVersion') != 1


def require_scene_review(owner: Path, path: Path, data: dict, groups: list[dict]) -> None:
    """Resolve primary and alternative groups to the exact reviewed production shot."""
    from tools import review_run, shot_take

    episode = next((p for p in path.parents if p.parent == owner / "episodes"), None)
    if episode is None:
        raise ValueError("出片前审查必须归属已登记分集")
    keys = []
    for group in groups:
        if len(group.get("shots", [])) != 1:
            raise ValueError("出片清单须一镜一组")
        shot = group["shots"][0]
        index = shot.get("item")
        if not isinstance(index, int) or not 1 <= index <= len(data["items"]) or not shot.get("part"):
            raise ValueError("缺少分集或正式输入序号")
        item = data["items"][index - 1]
        keys.append(f"{shot['part']}_{item['chapter']}_{item['shot']}")
    ok, msg = review_run.can_submit(episode, keys)
    if not ok:
        raise ValueError(msg)
    errors = shot_take.filming_checks(episode, keys)
    if errors:
        raise ValueError('分镜机检未通过：' + '、'.join(errors))


def snapshot(source, reasons, *, example=False):
    c = ProductionChecklist()
    path = c.path(source)
    owner = c.owner(path)
    if path.name not in ('audio_preview.json', 'preview.json'):
        raise ValueError('请提供 audio_preview.json 或 preview.json')
    raw = path.read_bytes()
    data = json.loads(raw)
    usage = None
    if not example:
        c.gate(path)
        if is_drama_path(owner.relative_to(c.root)):
            usage = visual_usage.VisualUsage(c.root, path, data)
            usage.check()
        preview_handoff.check(data, root=c.root, spatial=True,
                              require_schema=is_drama_path(owner.relative_to(c.root)))
    plan = data['seedance']
    model = plan['model'].lower().replace(' ', '')
    ratio = re.search(r'\b(16:9|9:16|1:1|4:3|3:4|21:9)\b', plan['format'])
    resolution = re.search(r'\b(480p|720p|1080p)\b', plan['format'])
    if model not in ('seedance2.5', 'seedance2.6') or not ratio or not resolution:
        raise ValueError('无法确定已支持的模型、画幅和分辨率，禁止猜测参数')
    groups = {g['id']: g for g in visual_usage.groups(data)}
    if not reasons or reasons.keys() - groups.keys() or any(not v.strip() for v in reasons.values()):
        raise ValueError('逐组指定有效编号和原因，不能默认全选')
    rows = []
    for gid, g in groups.items():
        if gid not in reasons:
            continue
        secs = g['seconds']
        if not 1 <= secs <= 30 or int(secs) != secs:
            raise ValueError(f'{gid} 需要明确整数生成秒数')
        shots = []
        for shot in g['shots']:
            item = data['items'][shot['item'] - 1]
            shots.append(dict(key=shot['staging']['key'], view=shot['staging']['view'],
                              title=item['title'], detail=item.get('detail', ''), badge=item.get('badge', ''),
                              note=item.get('note', ''), seconds=round(item['end'] - item['t'], 3)))
        prompt = '\n'.join([g['prefix'], *(s['text'] for s in g['shots']), g['suffix']])
        row = dict(group=gid, reason=reasons[gid], shots=shots, prompt=prompt,
                   seconds=int(secs), inputs=usage.inputs(g) if usage else g['inputs'])
        if usage:
            row['previewOnly'] = usage.previews(gid)
        rows.append(row)
    if not example and is_drama_path(owner.relative_to(c.root)):
        require_scene_review(owner, path, data, [groups[gid] for gid in reasons])
    result = dict(source=path.relative_to(ROOT).as_posix(), source_hash=hashlib.sha256(raw).hexdigest(),
                  owner=owner.relative_to(ROOT).as_posix(), model=model, ratio=ratio[0], resolution=resolution[0],
                  checklist=None if example else c.sha(owner / STATE), total=len(data['items']), rows=rows)
    if usage:
        result.update(visualUsageVersion=1, previewOnly=usage.previews())
    return result


def preflight(c: ProductionChecklist, plan: dict, rows: list[dict], *, first: bool = False) -> None:
    """Check the complete batch before the first upload and each group again at dispatch."""
    path = c.path(plan['source'])
    if not is_drama_path(path.relative_to(c.root)):
        return
    if needs_usage(plan):
        raise ValueError('旧清单仅供查看，请逐份登记用途后重新送审')
    from tools.asset_registry import check_pointers
    from tools.seedance_schema import require_compiled
    owner = c.owner(path)
    original = json.loads(path.read_bytes())
    require_compiled(original["seedance"])
    groups = {g["id"]: g for g in visual_usage.groups(original)}
    selected = []
    for row in rows:
        group = groups.get(row["group"])
        if not group or group["inputs"] != row["inputs"]:
            raise ValueError("本批原件与镜头资产选择不一致")
        selected.append(group)
    episode = next((p for p in path.parents if p.parent == owner / "episodes"), None)
    check_pointers(c.root, owner, selected, episode=episode)
    require_scene_review(owner, path, original, selected)
    policy = ReferencePolicy.load(batch_policy(c.root, path))
    local = {f['sha256'] for f in plan['previewOnly']}
    local.update(f['sha256'] for row in plan['rows'] for f in row['previewOnly'])
    if not local.issubset(policy.review) or local.intersection(policy.allowed):
        raise ValueError('仅预览素材登记已变化')
    previews = {f['path']: f for row in rows for f in row['previewOnly']}
    if first:
        previews.update({f['path']: f for f in plan['previewOnly']})
    for name, ref in previews.items():
        if ref['referenceUse'] != visual_usage.PREVIEW or preview_handoff.digest(c.path(name)) != ref['sha256']:
            raise ValueError(f'已审看文件变化 {name}')
    for row in rows:
        for ref in row['inputs']:
            label = f"{row['group']} {ref['tag']}"
            if ref['kind'] != 'audio':
                if ref.get('referenceUse') != visual_usage.REFERENCE or ref.get('purpose') not in visual_usage.PURPOSES:
                    raise ValueError(f'{label} 缺少生成参考用途')
                policy.require(ref['sha256'], ref['purpose'], label)
            if ref['sha256'] in policy.review or preview_handoff.digest(c.path(ref['path'])) != ref['sha256']:
                raise ValueError(f'{label} 仅供预览或上传原件已变化')


def example_plan():
    reasons = {'B01': '对照入场时门槛与右柱的位置', 'B02': '核对切换机位后靠柱的位置',
               'B08': '检查反打画面中门框和柱子的关系'}
    return snapshot(SAMPLE, reasons, example=True)


def active_file(plan, episode=None):
    if episode:
        return QUEUE / (fingerprint(episode['key']) + '.episode')
    return QUEUE / (fingerprint(plan['source']) + '.active')


def current(batch, plan):
    pointer = active_file(plan, load(batch).get('episode'))
    return pointer.is_file() and pointer.read_text(encoding='ascii') == batch


def save(plan, *, episode=None):
    batch = uuid.uuid4().hex
    folder = QUEUE / batch
    folder.mkdir(parents=True)
    record = dict(created=now(), plan=plan)
    if episode:
        record['episode'] = episode
    (folder / 'review.json').write_text(json.dumps(record, ensure_ascii=False), encoding='utf8')
    marker = folder / 'active.tmp'
    marker.write_text(batch, encoding='ascii')
    marker.replace(active_file(plan, episode))
    return batch


def load(batch):
    if not re.fullmatch('[0-9a-f]{32}', batch):
        raise ValueError('无效清单')
    return json.loads((QUEUE / batch / 'review.json').read_text(encoding='utf8'))


def reserve(batch, digest, *, approval=None, resume=False):
    from tools.scene_review import active
    record = load(batch)
    plan = record['plan']
    if fingerprint(record) != digest:
        raise ValueError('页面已过期，请重新核对')
    if needs_usage(plan):
        raise ValueError('旧清单仅供查看，请逐份登记用途后重新送审')
    reasons = {r['group']: r['reason'] for r in plan['rows']}
    if not current(batch, plan) or snapshot(plan['source'], reasons) != plan:
        raise ValueError('资料或清单已变化')
    if resume:
        prior = json.loads((QUEUE / batch / 'clicked.json').read_bytes())
        if prior['digest'] != digest or not approval:
            raise ValueError('原提交或聊天授权不匹配')
        if 'episode' in record:
            from tools.scene_review import Episode
            old = record['episode']
            latest = Episode(*old['key']).binding['scenes']
            if {k:v['revision'] for k,v in old['scenes'].items()} != {k:v['revision'] for k,v in latest.items()}:
                raise ValueError('看片记录已更新')
    elif not active(batch, record):
        raise ValueError('材料、参数或清单有变化，请重新送审')
    path = QUEUE / batch / ('recovery.json' if resume else 'clicked.json')
    with path.open('x', encoding='utf8') as f:
        json.dump(dict(at=now(), digest=digest, approval=approval or {'channel':'page'}), f, ensure_ascii=False)
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--group', action='append', required=True, metavar='编号=原因')
    args = parser.parse_args()
    reasons = {}
    for arg in args.group:
        gid, _, reason = arg.partition('=')
        if gid in reasons or not reason.strip():
            parser.error('每组只列一次，须填写原因')
        reasons[gid] = reason
    batch = save(snapshot(args.source, reasons))
    print('仅送审，未提交。http://127.0.0.1:8766/video-review/' + batch)


if __name__ == '__main__':
    main()
