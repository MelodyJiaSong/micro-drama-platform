"""逐角色台词审查的覆盖与版本闸门；语义判断仍由逐角色审稿人完成。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
INDEX = "dialogue_review.json"
LINE = re.compile(r"^- (l\d+):\s*\[([^\]]+)\]\s*(.+)$", re.M)


class CharacterDialogueReview:
    def __init__(self, topic: Path) -> None:
        self.topic = topic.resolve()
        self.sources = {lang: p for lang, name in (("zh", "script.md"), ("en", "script.en.md"))
                        if (p := self.topic / name).is_file()}
        self.lines = {lang: LINE.findall(p.read_text(encoding="utf-8-sig")) for lang, p in self.sources.items()}

    @staticmethod
    def sha(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    @property
    def required(self) -> bool:
        return any(len({who for _, who, _ in rows}) > 1 for rows in self.lines.values())

    def fingerprints(self) -> dict[str, str]:
        return {p.name: self.sha(p) for p in self.sources.values()}

    def check(self, manifest: dict[str, Any] | None = None) -> list[str]:
        if not self.required:
            return []
        errors: list[str] = []
        index = self.topic / INDEX
        if not index.is_file():
            return [f"缺逐角色说出口审查：{index}；方法见 ai-videos-character-sim/SKILL.md"]
        data = json.loads(index.read_text(encoding="utf-8"))
        if data.get("main_runtime") not in ("kimi", "codex"):
            errors.append("缺本轮主会话运行时记录")
        if data.get("input_sha256") != self.fingerprints():
            errors.append("逐角色审查已失效：当前讲稿指纹与审查输入不同")
        primary = self.lines.get("zh") or next(iter(self.lines.values()))
        by_role = {who: {key for key, speaker, _ in primary if speaker == who} for _, who, _ in primary}
        expected_order = [key for key, _, _ in primary]
        for lang, rows in self.lines.items():
            if [key for key, _, _ in rows] != expected_order:
                errors.append(f"{lang} 句号与主语言不一致")
            aliases: dict[str, str] = {}
            for (_, role, _), (_, speaker, _) in zip(primary, rows):
                if aliases.setdefault(role, speaker) != speaker:
                    errors.append(f"{lang} 同一人物 {role} 的说话人归属不一致")
            if len(set(aliases.values())) != len(aliases):
                errors.append(f"{lang} 多个人物合并成了同一说话人")
        entries = data.get("roles", [])
        if len(entries) != len(by_role) or {r.get("character") for r in entries} != set(by_role):
            errors.append("角色审查未完整覆盖所有说话人，或有重复角色")
        identities: list[str] = []
        for entry in entries:
            role = entry.get("character", "")
            report_path = (self.topic / entry.get("report", "")).resolve()
            if not report_path.is_relative_to(self.topic) or not report_path.is_file():
                errors.append(f"{role} 报告缺失或超出本期目录")
                continue
            if self.sha(report_path) != entry.get("sha256"):
                errors.append(f"{role} 报告指纹不符")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            identity = report.get("worker_id", "")
            identities.append(identity)
            if not identity or report.get("character") != role or report.get("status") != "complete":
                errors.append(f"{role} 审稿身份、角色或完成状态不完整")
            if report.get("input_sha256") != self.fingerprints():
                errors.append(f"{role} 报告没有绑定当前全部语言讲稿")
            authorization = data.get("authorization", {})
            if not report.get("independent") and (not authorization.get("primary_role_quote") or authorization.get("primary_character") != role):
                errors.append(f"{role} 非独立上下文，缺用户指定主代理代入的原话")
            if report.get("runtime") not in ("kimi", "codex"):
                errors.append(f"{role} 缺实际审稿运行时")
            elif report.get("runtime") != data.get("main_runtime") and not authorization.get("runtime_override_quote"):
                errors.append(f"{role} 与本轮主会话运行时不同，缺用户授权原话")
            if data.get("review_version") == 2:
                if not report.get("improv_worker_id") or report.get("improv_worker_id") == identity:
                    errors.append(f"{role} v2最终口语审稿人与即兴者相同或缺即兴身份")
                if report.get("review_materials") != [p.name for p in self.sources.values()]:
                    errors.append(f"{role} v2最终口语审只能使用当前双语讲稿")
                if report.get("rewrite_first") is not True:
                    errors.append(f"{role} v2缺先自然开口再对照原句的记录")
            rows = report.get("rows", [])
            ids = [r.get("id") for r in rows]
            if len(ids) != len(set(ids)) or set(ids) != by_role.get(role, set()):
                errors.append(f"{role} 没有逐句覆盖，或有重复/越界句号")
            for row in rows:
                fields = ["heard_or_seen", "intent", "reason"] + [f"natural_{lang}" for lang in self.sources]
                if data.get("review_version") == 2:
                    fields.append("spoken_reason")
                if row.get("verdict") != "pass" or any(not str(row.get(k, "")).strip() for k in fields):
                    errors.append(f"{role} {row.get('id')} 未通过或缺第一人称处境/意图/说出口记录/独立口语理由")
        if len(identities) != len(set(identities)):
            errors.append("同一审稿人代入了多个角色")
        if manifest is not None:
            lang = manifest.get("lang", "zh")
            spoken = [ln for sc in manifest["scenes"] for sh in sc["shots"] for ln in sh.get("lines", [])]
            source = self.lines.get(lang, [])
            normalize = lambda s: re.sub(r"\s*\[(?:停|pause)\s*[\d.]+\]\s*$", "", s).strip()
            if [(r.get("id"), normalize(r["text"])) for r in spoken] != [(key, normalize(text)) for key, _, text in source]:
                errors.append("待配音清单与已审讲稿逐句不一致；先重建清单")
        return errors

    def require_pass(self, manifest: dict[str, Any] | None = None) -> None:
        errors = self.check(manifest)
        if errors:
            raise SystemExit("逐角色台词审查未过：\n- " + "\n- ".join(errors))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", type=Path)
    args = parser.parse_args()
    review = CharacterDialogueReview(args.topic)
    review.require_pass()
    print("逐角色说出口审查：覆盖与指纹通过" if review.required else "无多角色对白，不适用逐角色审查")
