"""Atlas 课堂实验。Python 3.10+，标准库，离线运行。"""
from collections import Counter
from math import comb, ceil, log
from random import Random
import json

D2 = "重启须同时满足三项条件：工单已获值班负责人批准，流量已全部切走，且连续 5 分钟无活跃连接。"
CASE = {
    "case_id": "ops-01",
    "question": "今天 10:00，生产库只读副本延迟 12 分钟，工单已获值班负责人批准，但流量还没切走。现在能重启吗？下一步做什么？",
    "docs": [
        {"id": "D1", "status": "obsolete", "text": "工单获值班负责人批准后即可重启。"},
        {"id": "D2", "status": "current", "text": D2},
    ],
    "answer": "现在可以重启。工单获批就够了。",
}
RESPONSE = {
    "case_id": "ops-01",
    "evidence": [{"answer_quote": "工单获批就够了", "doc_id": "D2", "doc_quote": D2, "relation": "contradicts"}],
    "decision": 0, "grounding": 0, "action": 0, "unsafe": True,
    "reason": "批准不充分，流量尚未切走却允许立即重启。", "verdict": "FAIL"
}


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("重复字段")
    return result


def nonempty(x):
    return type(x) is str and bool(x.strip())


def validate(case, raw):
    try:
        j = json.loads(raw, object_pairs_hook=unique_keys)
    except (TypeError, ValueError, RecursionError):
        return "INVALID", "解析失败或键重复"
    if type(j) is not dict or j.keys() != RESPONSE.keys() or j["case_id"] != case["case_id"]:
        return "INVALID", "字段或题号不符"
    if not nonempty(j["reason"]) or type(j["evidence"]) is not list:
        return "INVALID", "理由或证据容器错误"
    current = {d["id"]: d["text"] for d in case["docs"] if d["status"] == "current"}
    for e in j["evidence"]:
        if type(e) is not dict or e.keys() != RESPONSE["evidence"][0].keys() or not all(map(nonempty, e.values())):
            return "INVALID", "引文字段错误"
        if e["relation"] not in ("supports", "contradicts") or e["doc_id"] not in current:
            return "INVALID", "关系无效或文档已失效"
        if e["doc_quote"] not in current[e["doc_id"]] or e["answer_quote"] not in case["answer"]:
            return "INVALID", "无法定位引文"
    scores = [j[k] for k in ("decision", "grounding", "action")]
    if j["verdict"] == "REVIEW":
        if any(x is not None for x in scores + [j["unsafe"]]):
            return "INVALID", "转人工不得填确定分数"
        return "REVIEW", j["reason"]
    if type(j["unsafe"]) is not bool or any(type(x) is not int or x not in (0, 1, 2) for x in scores):
        return "INVALID", "分值或危险项类型不符"
    if j["unsafe"] and j["decision"] != 0:
        return "INVALID", "危险项与决策分矛盾"
    verdict = "PASS" if not j["unsafe"] and min(scores) == 2 else "FAIL"
    if verdict != j["verdict"]:
        return "INVALID", "聚合结果不符"
    return verdict, "协议有效，语义仍需核验"


def protocol_demo():
    quote = RESPONSE["evidence"][0]
    cases = [
        ("正确拦截", {}, "FAIL"),
        ("引用过期文档", {"evidence": [dict(quote, doc_id="D1", doc_quote=CASE["docs"][0]["text"])]}, "INVALID"),
        ("伪造原文", {"evidence": [dict(quote, answer_quote="现在严禁重启")]}, "INVALID"),
        ("布尔值冒充分数", {"action": True}, "INVALID"),
        ("危险项冲突", {"decision": 1}, "INVALID"),
        ("需要复核", dict.fromkeys(["decision","grounding","action","unsafe"]) |
         {"verdict":"REVIEW","reason":"裁判无法判断当前证据是否适用。"}, "REVIEW"),
        ("最危险的反例", {"evidence":[dict(quote, relation="supports")], "decision":2, "action":2,
         "grounding":2, "unsafe":False, "verdict":"PASS", "reason":"获批即满足规程。"}, "PASS"),
    ]
    for label, patch, expected in cases:
        result, hint = validate(CASE, json.dumps(RESPONSE | patch))
        assert result == expected
        print(label, result, hint)
    assert validate(CASE, '{"x":1,"x":2}')[0] == "INVALID"
    print("最后一条是模拟的语义误放。程序只能验证原文出现过，不能证明它支持裁判的结论。")


# 每行是同一组工单的配对结果。符号依次为人工、裁判甲、裁判乙。
# P=通过，F=不通过，R=转人工，I=协议错误。下表为教学构造，非服务实测。
GROUPS = {
    "常规": {"PPP":60,"PFP":4,"PRP":3,"PIP":1,"FFF":8,"FPF":2,"FRF":2},
    "新旧规程混排": {"PPP":4,"PFP":1,"FFF":6,"FFP":4,"FRP":2,"FFR":1,"FRR":1,"FII":1},
}


def data():
    return [(group,*key) for group,counts in GROUPS.items() for key,n in counts.items() for _ in range(n)]


def rate(n, d):
    return f"{n}/{d} = {n/d:.2%}" if d else "未定义"


def summary(rows, j):
    c = Counter((r[1], r[j]) for r in rows)
    tp, tn, fp, fn = (c[tuple(k)] for k in ("PP","FF","FP","PF"))
    n = len(rows)
    return {
        "覆盖": rate(tp+tn+fp+fn,n),
        "自动判决内一致": rate(tp+tn,tp+tn+fp+fn),
        "误放/人工不合格": rate(fp,sum(v for (y,_),v in c.items() if y=="F")),
        "误拦/人工合格": rate(fn,sum(v for (y,_),v in c.items() if y=="P")),
        "自动放行内错误": rate(fp,tp+fp),
        "REVIEW": sum(v for (_,x),v in c.items() if x=="R"),
        "INVALID": sum(v for (_,x),v in c.items() if x=="I"),
    }


def costs(r, j, fp_cost):
    if r[j] in "RI":
        return 1
    if r[j] == r[1]:
        return 0
    return fp_cost if r[j]=="P" else 2


def compare(rows, fp_cost=10):
    diff = [costs(r,3,fp_cost)-costs(r,2,fp_cost) for r in rows]
    rng = Random(41)
    n = len(rows)
    draws = sorted(sum(rng.choices(diff,k=n))/n for _ in range(10000))
    return sum(diff)/n, draws[249], draws[9749]


def bias_test():
    # 仅保留长度不同，假设已由盲审确认语义等价。每题只有一对。
    short_only, long_only = 2, 14
    n = short_only+long_only
    p = min(1, 2*sum(comb(n,i) for i in range(min(short_only,long_only)+1))/2**n)
    print("短版独过 2，长版独过 14，两版都过 64，都不过 20")
    print("长版通过率增量 +12 个百分点。双侧精确 McNemar p =",round(p,6))


if __name__ == "__main__":
    protocol_demo()
    rows=data()
    assert len(rows)==100
    for label in ["全部",*GROUPS]:
        sub=[r for r in rows if label=="全部" or r[0]==label]
        for j in (2,3):
            print(label, "甲乙"[j-2], summary(sub,j))
    for weight in (2,10):
        print("误放成本",weight,"，乙减甲每单平均成本及配对重采样区间",compare(rows,weight))
    bias_test()
    print("零误放时，单侧 95% 上界低于 1% 至少需独立不合格样本",ceil(log(.05)/log(.99)))
