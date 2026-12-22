import csv, io, json, subprocess, sys
from contextlib import redirect_stdout
from pathlib import Path
from collections import Counter
from runpy import run_path
from judge_lab import data, compare, CASE, RESPONSE, validate

folder = Path(__file__).resolve().parent
rows = data()
lab = (folder/"lab.md").read_text("utf8")
with (folder/"pairs.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["case_id","slice","human","A","B"])
    for n, row in enumerate(rows,1):
        writer.writerow([f"demo-{n:03}",*row])
for j, judge in [(2,"甲"),(3,"乙")]:
    for key, truth in [("P","合格"),("F","不合格")]:
        counts=Counter(r[j] for r in rows if r[1]==key)
        line="|".join([judge,truth,*[str(counts[c]) for c in "PFRI"],str(sum(counts.values()))])
        assert "|"+line+"|" in lab, line
assert compare(rows,10)==(.23,-.31,.79)
assert compare(rows,2)==(-.09,-.23,.05)
assert validate(CASE,json.dumps(RESPONSE))[0]=="FAIL"
log=io.StringIO()
with redirect_stdout(log):
    run_path(str(folder/"judge_lab.py"),run_name="__main__")
(folder/"results.txt").write_text(log.getvalue(),encoding="utf8")
subprocess.run(["node",str(folder/"build.cjs")],check=True)
