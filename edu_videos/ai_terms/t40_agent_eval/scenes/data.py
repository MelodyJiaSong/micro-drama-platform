"""Reproduce the episode with Python 3.10+ and no dependencies or network.
Only prewritten Python functions run here. These are fixtures, not model outputs.
"""
from pathlib import Path
import json

def stable(tags):
    return list(dict.fromkeys(tags))

def scan(tags):
    seen = []
    for tag in tags:
        if tag not in seen:
            seen.append(tag)
    return seen

def sort_unique(tags):
    return sorted(set(tags))

def unchanged(tags):
    return tags[:]

def remove_blank(tags):
    return [s for s in tags if s.strip()]

def remove_empty_only(tags):
    return [s for s in tags if s]

def trim_nonblank(tags):
    return [s.strip() for s in tags if s.strip()]

def first_two(tags):
    return tags[:2]

def last_two(tags):
    return tags[-2:]

def take_one(tags):
    return tags[:1]

def group_pairs(tags):
    return [tags[i:i+2] for i in range(0,len(tags),2)]

def drop_tail(tags):
    return [list(pair) for pair in zip(tags[::2], tags[1::2])]

def one_group(tags):
    return [tags[:]] if tags else []

# Each row is a task, three candidate implementations per version.
# Expected outputs are written explicitly, separate from candidate code.
TASKS = [
    ("dedupe", [(["A","B","A"],["A","B"]), (["B","A","B"],["B","A"]), ([],[])],
     [stable,sort_unique,scan], [scan,stable,scan]),
    ("remove_blank", [(["A","","B"],["A","B"]), ([" "," A "],[" A "]), ([],[])],
     [remove_empty_only,remove_blank,remove_blank], [remove_blank]*3),
    ("first_two", [(["A","B","C"],["A","B"]), (["C"],["C"]), ([],[])],
     [last_two,first_two,take_one], [take_one,last_two,last_two]),
    ("pairs", [(["B","A"],[["B","A"]]), (["A","B","C"],[["A","B"],["C"]]), ([],[])],
     [group_pairs,drop_tail,one_group], [drop_tail,one_group,drop_tail])
]

def evaluate(candidate, cases):
    checks = []
    for source, expected in cases:
        got = candidate(source.copy())
        checks.append(dict(input=source, expected=expected, actual=got, ok=got==expected))
    return dict(patch=candidate.__name__,checks=checks,ok=all(c["ok"] for c in checks))

def summarize(runs):
    flags = [[entry["ok"] for entry in row] for row in runs]
    hits = [sum(row) for row in flags]
    return dict(flags=flags,hits=hits,total=sum(hits),attempts=sum(map(len,flags)),
                any3=sum(map(any,flags)),all3=sum(map(all,flags)),tasks=len(flags))

def experiment():
    results = {}
    for col, name in enumerate(["A","B"],2):
        runs=[[evaluate(fn,t[1]) for fn in t[col]] for t in TASKS]
        results[name] = dict(runs=runs,**summarize(runs))
    a,b = results["A"],results["B"]
    assert a["hits"] == [2,2,1,1] and b["hits"] == [3,3,0,0]
    assert (a["total"],a["any3"],a["all3"]) == (6,4,0)
    assert (b["total"],b["any3"],b["all3"]) == (6,2,2)
    assert evaluate(sort_unique,TASKS[0][1][:1])["ok"]
    assert not evaluate(sort_unique,TASKS[0][1])["ok"]
    assert all(evaluate(f,TASKS[0][1])["ok"] for f in (scan,stable))
    return dict(tasks=[x[0] for x in TASKS],results=results,simulated=True)

if __name__ == "__main__":
    report=experiment()
    for name,d in report["results"].items():
        print(name, d["hits"], f'{d["total"]}/{d["attempts"]}',
              f'pass@3: {d["any3"]}/{d["tasks"]}',f'pass^3: {d["all3"]}/{d["tasks"]}')
    Path(__file__).with_suffix(".json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
