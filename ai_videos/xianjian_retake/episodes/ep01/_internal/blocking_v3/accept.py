from shared import *
ct.NEXT=dest
ct.controls()
report=ct.inspect()
save(work/'real.json',report)
bad={k:v[:6] for k,v in report.items() if v}
print(len(report),'live',bad)
assert not bad
