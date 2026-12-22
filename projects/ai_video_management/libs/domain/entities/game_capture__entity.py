from __future__ import annotations

from dataclasses import dataclass

from libs.common.game_capture import CapturePlan, Entry, Feedback, Receipt, Register
from libs.domain.errors.game_capture__error import GameCaptureError

ORIENTATIONS = {
    "正面": {"正面", "正"},
    "侧面": {"左侧", "右侧", "左侧面", "右侧面", "侧", "侧面"},
    "背面": {"背面", "背", "正背面"},
}


@dataclass
class GameCaptureEntity:
    scene_id: str
    plan: CapturePlan
    register: Register
    fingerprint: str
    issues: dict[str, str]

    def __post_init__(self) -> None:
        self.checks = {check.id: check for check in self.plan.checks}
        if len(self.checks) != len(self.plan.checks):
            raise GameCaptureError("采集类别编号不能重复")
        self.active: dict[str, Entry] = {}
        self.skipped: dict[str, str] = {}
        self.view_limits: dict[str, str] = {}
        self.positions: dict[str, int] = {}
        for receipt in self.register.receipts:
            self._apply(receipt)
        self.latest = {f.target: f for f in self.register.feedback
                       if f.target in self.active or (not f.target and f.fingerprint == self.fingerprint)}

    def _apply(self, receipt: Receipt) -> None:
        batch = receipt.manifest
        if batch.scene != self.scene_id:
            raise GameCaptureError("清单的场景与当前场景不符")
        if not batch.items and (not self.active or not (batch.skipped or batch.view_limits)):
            raise GameCaptureError("首批须有实录。后续空批仅用于补交条件项或缺向说明。")
        names = {name for c in self.checks.values() for name in c.subjects}
        if not set(batch.view_limits).issubset(names):
            raise GameCaptureError("缺向说明须对应清单中的人物。")
        self.view_limits.update(batch.view_limits)
        for item in batch.items:
            key = f"{receipt.batch}/{item.id}"
            check = self.checks.get(item.category)
            if not check or key in self.active or item.file not in receipt.hashes:
                raise GameCaptureError(f"{key} 类别不存在、编号重复或缺少指纹")
            if item.end_ms is not None and (check.kind not in {"video", "audio"} or item.end_ms <= item.at_ms):
                raise GameCaptureError(f"{key} 仅音视频可填结束时间，且须晚于起点。")
            if item.focus is not None:
                x, y, w, h = item.focus
                if check.kind != "image" or min(x, y) < 0 or min(w, h) < 1 or max(x + w, y + h) > 65535:
                    raise GameCaptureError(f"{key} 放大范围须为图片原像素上的左、上、宽、高。")
            if check.kind == "dialogue" and not (item.text and item.speaker):
                raise GameCaptureError(f"{key} 请同时填写原文和署名，未知署名填「未署名」")
            if check.subjects and not (item.subject and item.view):
                raise GameCaptureError(f"{key} 需填写实际人物 subject 和朝向 view。")
            if item.before:
                following = self.active.get(item.before)
                if item.replaces or not following or following.category != item.category or check.kind != "dialogue":
                    raise GameCaptureError(f"{key} before 仅可将漏页插到同类有效对白前，不能同时替换。")
                slot = self.positions[item.before]
                for other, position in self.positions.items():
                    if position >= slot:
                        self.positions[other] += 1
                self.positions[key] = slot
            elif item.replaces:
                previous = self.active.get(item.replaces)
                if not previous or previous.category != item.category or item.replaces.startswith(receipt.batch + "/"):
                    raise GameCaptureError(f"{key} 只能替换同类、仍有效的上一版素材")
                self.active.pop(item.replaces)
                self.positions[key] = self.positions[item.replaces]
            else:
                self.positions[key] = len(self.positions)
            self.active[key] = item
            self.skipped.pop(item.category, None)
        for category, reason in batch.skipped.items():
            check = self.checks.get(category)
            if not check or not check.conditional or any(i.category == category for i in self.active.values()):
                raise GameCaptureError(f"{category} 不是可以说明未发生的空缺类别")
            self.skipped[category] = reason

    @property
    def next_batch(self) -> str:
        return f"r{len(self.register.receipts) + 1:02d}"

    def by_category(self, category: str) -> list[str]:
        return [key for key, item in self.active.items() if item.category == category]

    def views(self, category: str, subject: str) -> list[str]:
        return sorted({i.view for i in self.active.values() if i.category == category and i.subject == subject})

    def missing(self, category: str, subject: str) -> list[str]:
        seen = set(self.views(category, subject))
        return [name for name, options in ORIENTATIONS.items() if not seen.intersection(options)]

    def covered(self, category: str) -> bool:
        check = self.checks[category]
        keys = self.by_category(category)
        return category in self.skipped or (
            len(keys) >= check.min_count and not set(keys).intersection(self.blocked)
            and all(self.view_limits.get(s) or not self.missing(category, s) for s in check.subjects)
        )

    def decision(self, target: str) -> str:
        return self.latest[target].action if target in self.latest else ""

    @property
    def gaps(self) -> list[str]:
        return [check.label for check in self.plan.checks if not self.covered(check.id)]

    @property
    def blocked(self) -> list[str]:
        return [key for key in self.active if key in self.issues or self.decision(key) == "retake"]

    @property
    def status(self) -> str:
        if self.blocked or self.decision("") == "retake":
            return "retake"
        if not self.active:
            return "planned"
        if self.gaps:
            return "collecting"
        return "approved" if self.decision("") == "approve" else "review"

    def ingest(self, receipt: Receipt) -> None:
        if self.status == "approved" or receipt.batch != self.next_batch:
            raise GameCaptureError("场景已通过或批次已变化，请刷新。", 409)
        self._apply(receipt)
        seen: set[tuple[str, str]] = set()
        hashes = {r.batch: r.hashes for r in [*self.register.receipts, receipt]}
        for key, item in self.active.items():
            digest = hashes[key.split("/")[0]][item.file]
            pair = (item.category, digest)
            if pair in seen:
                raise GameCaptureError(f"{key} 与同类已有文件完全重复，请去重或注明替换关系。")
            seen.add(pair)
        self.register.receipts.append(receipt)

    def review(self, feedback: Feedback) -> None:
        target, action = feedback.target, feedback.action
        if target and target not in self.active:
            raise GameCaptureError("只能审阅当前有效素材。", 409)
        if action == "keep" and (not target or target in self.issues):
            raise GameCaptureError("请先确认对应素材文件可用。")
        if action == "retake" and not feedback.note.strip():
            raise GameCaptureError("请写下具体要补采的内容。")
        if action == "approve" and (target or self.status != "review"):
            raise GameCaptureError("请先补齐本场缺项和待补采内容，再确认整场。", 409)
        if self.status == "approved" and (target or action != "retake"):
            raise GameCaptureError("已审场景如需更改，请先申请整场补采。", 409)
        self.register.feedback.append(feedback)
