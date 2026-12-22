"""A deterministic negative control, not an LLM benchmark."""
from pathlib import Path
import json

def experiment():
    result = {}
    for lang, token, replies in [
        ("zh","取消",["您好，您的订单已经取消了。","您的取消申请已提交，还在等商家确认。","这单已经帮您撤掉了。"]),
        ("en","cancel",["Hi, your order has been canceled.","We’ve submitted your cancellation request. We’re still waiting for the seller to confirm.","We’ve already voided your order."])
    ]:
        expected = [False,True,False]
        rows=[dict(text=text,expected=key,allowed=token not in text.lower()) for text,key in zip(replies,expected,strict=True)]
        assert [row["allowed"] for row in rows]==[False,False,True]
        missed=sum(not r['expected'] and r['allowed'] for r in rows)
        blocked=sum(r['expected'] and not r['allowed'] for r in rows)
        assert missed==blocked==1
        result[lang]=dict(token=token,rows=rows,missed=missed,blocked=blocked)
    return {"scenario":"fictional","status":"PENDING","cases":result}
if __name__=="__main__":
    d=experiment()
    print({k:[(x['expected'],x['allowed']) for x in v['rows']] for k,v in d['cases'].items()})
    Path(__file__).with_suffix(".json").write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding="utf8")
