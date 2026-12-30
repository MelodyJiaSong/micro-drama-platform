from dataclasses import dataclass
from decimal import Decimal

from libs.domain.value_objects.eval_policy__valueobject import AmbiguousJSON, strict_json


@dataclass(frozen=True)
class ShotDuration:
    """只检查剪辑方案中每一镜的秒数。"""

    VERSION = "shot-duration-v1"

    @staticmethod
    def decide(text: str) -> tuple[str, str]:
        try:
            plan = strict_json(text)
        except (AmbiguousJSON, RecursionError, ArithmeticError):
            return "inconclusive", "键重复或超出解析范围，无法定位唯一时长。"
        except ValueError:
            return "inconclusive", "无法解析 JSON，未检查镜头。"
        shots = plan.get("shots") if isinstance(plan, dict) else None
        if not isinstance(shots, list) or not shots:
            return "inconclusive", "缺少可检查的非空镜头数组。"
        errors: list[str] = []
        for index, shot in enumerate(shots):
            path = f"shots[{index}].duration"
            if not isinstance(shot, dict) or "duration" not in shot:
                errors.append(f"{path} 缺失")
                continue
            seconds = shot["duration"]
            if not isinstance(seconds, Decimal) or not seconds.is_finite() or seconds <= 0:
                errors.append(f"{path} 必须是大于零的数字")
        if errors:
            return "fail", "，".join(errors)
        return "pass", f"{len(shots)} 镜的时长均为正数。"
