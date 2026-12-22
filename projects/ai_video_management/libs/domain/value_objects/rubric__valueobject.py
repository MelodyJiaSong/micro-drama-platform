from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class RubricValue:
    definition: dict

    def grade(self, output: str, ratings: list[dict]) -> dict:
        dimensions = self.definition["dimensions"]
        by_id = {r["id"]: r for r in ratings}
        if len(by_id) != len(ratings) or set(by_id) != {d["id"] for d in dimensions}:
            raise ValueError("评分维度重复、遗漏或未定义")
        weight = points = 0
        failed, unknown = [], []
        for dim in dimensions:
            rating = by_id[dim["id"]]
            score = rating["score"]
            if (score == "na") != (not dim["applicable"]):
                raise ValueError("不适用必须由案例预先声明")
            if rating["quote"] and rating["quote"] not in output:
                raise ValueError("引文与原始输出不符")
            if score == "na":
                continue
            if score == "unknown":
                unknown.append(dim["id"])
                continue
            if score not in (0, 1, 2) or not rating["quote"]:
                raise ValueError("须给出 0、1、2 分和原文证据")
            if dim["critical"] and score < 2:
                failed.append(dim["id"])
            weight += dim["weight"]
            points += dim["weight"] * score
        critical_unknown = any(d["critical"] and d["id"] in unknown for d in dimensions)
        gate = "fail" if failed else "inconclusive" if critical_unknown else "pass"
        total = Fraction(points * 50, weight) if weight and not unknown else None
        if unknown:
            status = "inconclusive"
        elif total is None:
            status = gate = "not_applicable"
        elif total < self.definition["partial_min"]:
            status = "fail"
        elif total < self.definition["pass_min"] or failed:
            status = "partial"
        else:
            status = "pass"
        return {"score": float(total) if total is not None else None, "status": status,
                "critical_gate": gate, "failed": failed, "unknown": unknown}
