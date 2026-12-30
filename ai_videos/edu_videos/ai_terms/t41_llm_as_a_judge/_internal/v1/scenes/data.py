"""Offline teaching fixtures. No provider calls or model performance claims."""
import json
from pathlib import Path

def always_pass(_):
    return True

def evaluate(human, verdicts):
    if not human or len(human) != len(verdicts):
        raise ValueError("Pair every verdict with one reference label")
    if not all(type(x) is bool for x in human + verdicts):
        raise ValueError("Unexpected verdict: route to review")
    pairs = list(zip(human, verdicts))
    bad = human.count(False)
    good = human.count(True)
    missed = pairs.count((False, True))
    blocked = pairs.count((True, False))
    return dict(n=len(pairs), correct=len(pairs)-missed-blocked,
                good=good, bad=bad, missed=missed, blocked=blocked,
                miss_rate=missed/bad if bad else None,
                false_alarm=blocked/good if good else None)

def experiment():
    human = [True]*90 + [False]*10
    verdicts = [always_pass(i) for i in range(len(human))]
    result = evaluate(human,verdicts)
    assert (result["correct"],result["missed"],result["blocked"]) == (90,10,0)
    assert evaluate([False,True],[False,True])["correct"]==2
    assert evaluate([False,True],[True,False])["blocked"]==1
    assert evaluate([True],[True])["miss_rate"] is None
    return dict(simulated=True,human=human,verdicts=verdicts,summary=result,
        incident=dict(before=8,after=1,status="investigating"),
        paper=dict(source="Zheng et al. Table 2",judge="GPT-4",prompt="default",consistency=65))
if __name__=="__main__":
    result=experiment()
    print(result["summary"])
    Path(__file__).with_suffix(".json").write_text(json.dumps(result,indent=2),encoding="utf8")
