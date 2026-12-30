"""一页制作清单与出片硬闸门；完成必须绑定材料、证据和负责人。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if __package__ in {None, ''}:
    sys.path.insert(0, str(ROOT))
TEMPLATE = ROOT / '.agents/references/project/production_checklist_template.json'
STATE = 'production_checklist.json'
PAGE = 'production_checklist.md'
VIDEO_TARGET: ContextVar[str | None] = ContextVar('production_video_target', default=None)


class ChecklistError(ValueError):
    pass


class VideoSubmissionGate:
    VIDEO_MODES = {'video', 'digital_human', 'avatar', 'action', 'motion', 'motion_imitation'}
    VIDEO_COMMANDS = {'text2video', 'image2video', 'multimodal2video', 'video2video', 'frames2video', 'multiframe2video', 'firstlastframe2video'}

    @staticmethod
    def require(target: str | Path | None = None) -> None:
        target = target or VIDEO_TARGET.get()
        if not target:
            raise ChecklistError('视频生成缺少production_target制作归属；未完成清单不能提交')
        ProductionChecklist().gate(target)
        raise ChecklistError('视频须经 /video-review 清单授权，由本人明确要求「出片」或点击确认。不能从此入口直接生成。')

    @staticmethod
    def option(args: tuple[Any, ...] | list[Any], name: str) -> Any:
        for i, value in enumerate(args):
            if value == name and i + 1 < len(args):
                return args[i + 1]
            if isinstance(value, str) and value.startswith(name + '='):
                return value.split('=', 1)[1]
        return None

    @classmethod
    def provider(cls, module: str, operation: str, args: tuple[Any, ...], kwargs: dict[str, Any]) -> None:
        target = kwargs.get('target') or kwargs.get('out') or cls.option(args, '--target') or cls.option(args, '--out')
        if module == 'transport' and operation == 'dreamina' and args and args[0] in cls.VIDEO_COMMANDS:
            cls.require(target)
        elif module in {'creation', 'jimeng_api'} and operation in {'generate', 'submit'}:
            kind = kwargs.get('kind') or kwargs.get('mode') or (args[0] if args else None)
            if kind in cls.VIDEO_MODES or kind is None:
                cls.require(target)
        elif operation == 'cli' and module in {'creation', 'jimeng'}:
            if any(a in ('generate', 'submit') for a in args if isinstance(a, str)):
                mode = cls.option(args, '--kind') or cls.option(args, '--mode')
                if mode in cls.VIDEO_MODES or mode is None:
                    cls.require(target)
        elif module == 'transport' and operation == 'http' and len(args) > 1:
            info = args[1]
            if isinstance(info, dict) and info.get('method', '').upper() == 'POST' and any(word in info.get('url', '').lower() for word in ('video', 'generate')):
                cls.require(target)

    @staticmethod
    def video_model(model: str) -> bool:
        name = model.lower()
        if name in {'eleven_v4', 'suno', 'suno_music', 'orchestra_score'}:
            return False
        if any(part in name for part in ('seedance', 'video', 'kling', 'veo', 'sora', 'wan-', 'avatar', 'lipsync')):
            return True
        return not any(part in name for part in ('image', 'music', 'audio', 'voice', 'sound', 'tts'))


def is_drama_path(relative: Path) -> bool:
    parts = relative.parts
    return len(parts) >= 2 and parts[0].lower() == 'ai_videos' and parts[1].lower() != 'edu_videos'


class ProductionChecklist:
    def __init__(self, root: Path = ROOT, template: Path = TEMPLATE) -> None:
        self.root = root.resolve()
        self.template = template
        self.spec = json.loads(template.read_text(encoding='utf-8'))

    @staticmethod
    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def path(self, value: str | Path) -> Path:
        path = (self.root / value).resolve()
        if not path.is_relative_to(self.root):
            raise ChecklistError('清单和材料必须在制作仓库内')
        return path

    def owners(self) -> list[Path]:
        result = []
        for kind in ('ai_videos', 'ai_videos/edu_videos'):
            base = self.root / kind
            if not base.exists():
                continue
            for folder in sorted(base.iterdir()):
                if not folder.is_dir() or folder.name.startswith('_') or folder.name in {'notes', 'edu_videos'}:
                    continue
                if not any((folder / name).exists() for name in ('README.md', 'workflow.json', 'OBSOLETE.md')):
                    continue
                result.append(folder)
                if kind == 'ai_videos/edu_videos':
                    result.extend(p for p in sorted(folder.iterdir()) if p.is_dir() and p.name.startswith('t') and p.name[1:3].isdigit())
                    result.extend(p for p in sorted(folder.glob('????-??-??/03_production/t*'))
                                  if p.is_dir() and re.fullmatch(r't\d+_.+', p.name))
        return result

    def owner(self, target: str | Path) -> Path:
        target = self.path(target)
        parts = target.relative_to(self.root).parts
        base = self.root
        if parts[:2] == ('ai_videos', 'edu_videos'):
            base /= 'ai_videos'
            parts = parts[1:]
        if len(parts) < 2 or parts[0] not in ('ai_videos', 'edu_videos') or parts[1].startswith('_') or parts[1] == 'notes':
            raise ChecklistError('视频生成必须指定所属剧／教学期；独立资产或测试须先指定制作归属')
        owner = base / parts[0] / parts[1]
        if parts[0] == 'edu_videos' and len(parts) > 2 and parts[2].startswith('t') and parts[2][1:3].isdigit():
            owner /= parts[2]
        elif (parts[0] == 'edu_videos' and len(parts) > 4
              and re.fullmatch(r'\d{4}-\d{2}-\d{2}', parts[2]) and parts[3] == '03_production'
              and re.fullmatch(r't\d+_.+', parts[4])):
            owner = base.joinpath(*parts[:5])
        return owner

    def initialize(self, owner: Path) -> bool:
        owner = self.path(owner)
        file = owner / STATE
        if file.exists():
            return False
        data = {'version': 1, 'template_sha256': self.sha(self.template), 'owner': owner.relative_to(self.root).as_posix(),
                'inputs': {}, 'items': {i['id']: {'status': 'pending'} for i in self.spec['items']}}
        self.save(owner, data)
        return True

    def load(self, owner: Path) -> dict[str, Any]:
        try:
            data = json.loads((owner / STATE).read_text(encoding='utf-8'))
        except (OSError, ValueError) as exc:
            raise ChecklistError(f'缺少或损坏清单：{owner / STATE}') from exc
        if data.get('owner') != owner.relative_to(self.root).as_posix():
            raise ChecklistError('清单归属不符，不能复制其他剧的完成状态')
        if data.get('version') != 1 or data.get('template_sha256') != self.sha(self.template):
            raise ChecklistError('清单模板已变；重新bind材料并逐项复核')
        if set(data.get('items', {})) != {i['id'] for i in self.spec['items']}:
            raise ChecklistError('清单项目缺失或含未知项')
        return data

    def snapshot(self, owner: Path) -> dict[str, str]:
        # 新增/删除剧本也会失效；输出、审查报告和服务回执不当作创作输入。
        excluded = {'_internal', 'reviews', 'renders', 'takes', 'final', 'audio', 'logs', '.audit', '__pycache__', '.git'}
        result = {}
        for path in owner.rglob('*'):
            rel = path.relative_to(owner)
            if any(part in excluded or part.startswith('_old') for part in rel.parts[:-1]):
                continue
            if path.suffix.lower() not in {'.md', '.toml'} and path.name not in {'workflow.json', 'storyboard.json', 'claims.json', 'shot_plan.json', 'production_hold.json'}:
                continue
            if path.name in {PAGE, 'request_log.md', 'changelog.md'} or not path.is_file():
                continue
            result[path.relative_to(self.root).as_posix()] = self.sha(path)
        return result

    def bind(self, owner: Path, inputs: list[str]) -> None:
        if not inputs:
            raise ChecklistError('必须显式绑定本次剧本、分镜、声音等输入文件')
        files = [self.path(p) for p in inputs]
        if any(not p.is_file() or p.name in {STATE, PAGE} for p in files):
            raise ChecklistError('绑定材料不存在或指向清单本身')
        data = {'version': 1, 'owner': owner.relative_to(self.root).as_posix(), 'template_sha256': self.sha(self.template),
                'inputs': {p.relative_to(self.root).as_posix(): self.sha(p) for p in files},
                'source_snapshot': self.snapshot(owner), 'items': {i['id']: {'status': 'pending'} for i in self.spec['items']}}
        self.save(owner, data)

    def current(self, owner: Path, data: dict[str, Any]) -> None:
        if not data.get('inputs'):
            raise ChecklistError('尚未绑定本次制作材料')
        if data.get('source_snapshot') != self.snapshot(owner):
            raise ChecklistError('故事／分镜等创作资料已变，完成状态已失效；重新bind并复核')
        for name, digest in data['inputs'].items():
            p = self.path(name)
            if not p.is_file() or self.sha(p) != digest:
                raise ChecklistError(f'绑定材料已变或缺失：{name}')

    def complete(self, owner: Path, item: str, evidence: list[str], by: str, note: str) -> None:
        data = self.load(owner)
        self.current(owner, data)
        from tools.hotspot_review_gate import HotspotReviewGate, HotspotReviewError
        try:
            HotspotReviewGate(self.root).check(owner, 'pre_video')
        except HotspotReviewError as exc:
            raise ChecklistError(str(exc)) from exc
        if item not in data['items'] or not by.strip() or not note.strip() or not evidence:
            raise ChecklistError('完成需指定合法项目、负责人、结论与证据文件')
        files = [self.path(p) for p in evidence]
        if any(not p.is_file() or p.name in {STATE, PAGE} for p in files):
            raise ChecklistError('证据不存在或只是清单本身')
        data['items'][item] = {'status': 'complete', 'by': by, 'note': note,
                               'at': datetime.now(timezone.utc).isoformat(),
                               'evidence': {p.relative_to(self.root).as_posix(): self.sha(p) for p in files}}
        self.save(owner, data)

    def schema_checks(self, owner: Path, data: dict[str, Any], target=None):
        """Automatic checks are recomputed, never human-ticked or copied from an old batch."""
        if not is_drama_path(owner.relative_to(self.root)):
            return {}
        from tools.seedance_audit import audit_binding, failed
        paths = set(data.get('inputs', {}))
        if target:
            paths.add(self.path(target).relative_to(self.root).as_posix())
        checks = {}
        for name in sorted(paths):
            if Path(name).name not in ('preview.json', 'audio_preview.json'):
                continue
            source = self.path(name)
            # Storyboard-only previews may be evidence. A submission target must bind a scene.
            if not target or source != self.path(target):
                try:
                    document = json.loads(source.read_bytes())
                except (ValueError, OSError):
                    checks[name] = failed("预演材料不可读")
                    continue
                if isinstance(document, dict) and "seedance" not in document:
                    continue
            episode = next((p for p in source.parents if p.parent == owner / "episodes"), None)
            checks[name] = (audit_binding(self.root, episode, source) if episode
                            else failed("正式输入缺少本剧分集归属与逐场选包表"))
        return checks

    def gate(self, target: str | Path) -> None:
        owner = self.owner(target)
        if (owner / 'OBSOLETE.md').exists():
            raise ChecklistError('旧流程归档作品不可续跑生成')
        hold = owner / 'production_hold.json'
        if hold.exists() and json.loads(hold.read_text(encoding='utf-8')).get('active'):
            raise ChecklistError('本期仍在production_hold暂停状态')
        data = self.load(owner)
        pending = [i['title'] for i in self.spec['items'] if data['items'][i['id']].get('status') != 'complete']
        if pending:
            raise ChecklistError('禁止生成视频，未完成：' + '、'.join(pending))
        self.current(owner, data)
        for path, results in self.schema_checks(owner, data, target).items():
            errors = [f"{r['label']}：{r['reason']}" for r in results if r['status'] != 'passed']
            if errors:
                raise ChecklistError(f"{path} 必验失败，" + "；".join(errors))
        for item in data['items'].values():
            if not item.get('by') or not item.get('note') or not item.get('at') or not item.get('evidence'):
                raise ChecklistError('完成项缺少负责人／时间／结论／证据')
            for name, digest in item['evidence'].items():
                p = self.path(name)
                if not p.is_file() or self.sha(p) != digest:
                    raise ChecklistError(f'审查证据已变或缺失：{name}')
        # Review registries and opt-in requirements can change without a script
        # snapshot change. Recheck at submission, not only when ticking items.
        from tools.hotspot_review_gate import HotspotReviewGate, HotspotReviewError
        try:
            HotspotReviewGate(self.root).check(owner, 'pre_video')
        except HotspotReviewError as exc:
            raise ChecklistError(str(exc)) from exc

    def save(self, owner: Path, data: dict[str, Any]) -> None:
        owner.mkdir(parents=True, exist_ok=True)
        (owner / STATE).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        self.render(owner, data)

    def render(self, owner: Path, data: dict[str, Any]) -> None:
        lines = [f"# {self.spec['title']} · {owner.name}", '',
                 '全部 **complete** 且证据／材料版本有效，才可提交视频。此页由 JSON 状态生成，手改勾选不放行。', '',
                 '| 完成 | 检查项 | 一句话验收标准 |', '|---|---|---|']
        for spec in self.spec['items']:
            item = data['items'][spec['id']]
            lines.append(f"| {'☑' if item.get('status') == 'complete' else '☐'} | {spec['title']} | {spec['criterion']} |")
        if is_drama_path(owner.relative_to(self.root)):
            from tools.seedance_schema import CHECKS
            checks = self.schema_checks(owner, data)
            labels = dict.fromkeys(row['label'] for rows in checks.values() for row in rows)
            for label in labels or [*CHECKS, "角色包与资产指针"]:
                result = '待绑定出片包' if not checks else (
                    '通过' if all(row['status'] == 'passed' for rows in checks.values()
                                for row in rows if row['label'] == label) else '未通过')
                lines.append(f'| 自动必验 | {label} | {result} |')
        lines += ['', '完成记录、负责人、证据与版本：[查看记录](production_checklist.json)。材料变化后旧勾选失效，以生成前检查为准。',
                  '逐项核实再标记；没有证据保持未完成。旧片保留不等于当前已通过。完成清单不替代出片后的成片审查。',
                  '维护：`python tools/production_checklist.py bind|complete|gate <作品目录>`；完整参数加 `--help`。', '']
        (owner / PAGE).write_text('\n'.join(lines), encoding='utf-8')

    def main(self) -> int:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('action', choices=['install-all', 'bind', 'complete', 'gate', 'coverage'])
        parser.add_argument('target', nargs='?')
        parser.add_argument('--input', action='append', default=[])
        parser.add_argument('--item')
        parser.add_argument('--evidence', action='append', default=[])
        parser.add_argument('--by', default='')
        parser.add_argument('--note', default='')
        args = parser.parse_args()
        if args.action in {'install-all', 'coverage'}:
            owners = self.owners()
            if args.action == 'install-all':
                lines = ['# 出视频前检查清单模板（一页）', '', '每部剧、每个教学期独立填写；以下九项全部 complete 才能生成视频。', '',
                         '| 完成 | 检查项 | 验收标准 |', '|---|---|---|']
                lines += [f"| ☐ | {i['title']} | {i['criterion']} |" for i in self.spec['items']]
                lines += ['', '完成必须有负责人、当前版本与证据；改稿后重新核实，不沿用旧勾选。',
                          '本页从 [唯一模板源](production_checklist_template.json) 生成；由 `tools/production_checklist.py` 安装到每部作品。',
                          '这是出片前门槛，不包含只有出片后才能完成的成片验收。', '']
                self.template.with_suffix('.md').write_text('\n'.join(lines), encoding='utf-8')
                for owner in owners:
                    self.initialize(owner)
            missing = [str(p.relative_to(self.root)) for p in owners if not (p / STATE).is_file() or not (p / PAGE).is_file()]
            print(json.dumps({'works': len(owners), 'missing': missing}, ensure_ascii=False))
            return int(bool(missing))
        if not args.target:
            parser.error('必须指定作品目录')
        owner = self.owner(args.target)
        if args.action == 'bind': self.bind(owner, args.input)
        elif args.action == 'complete': self.complete(owner, args.item, args.evidence, args.by, args.note)
        else: self.gate(args.target)
        print('OK')
        return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        raise SystemExit(ProductionChecklist().main())
    except ChecklistError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)
