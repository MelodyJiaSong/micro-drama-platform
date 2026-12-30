"""Reproduce the query and the deliberately weak keyword baseline offline."""
from pathlib import Path
import json
import sqlite3

def experiment():
    rows=[('Lin','09:00'),('Lin','14:00'),('Zhou','16:00')]
    queries=['SELECT COUNT(*) FROM logins','SELECT COUNT(DISTINCT user_id) FROM logins']
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE TABLE logins(user_id TEXT NOT NULL, login_time TEXT NOT NULL)')
        db.executemany('INSERT INTO logins VALUES (?,?)',rows)
        counts=[db.execute(q).fetchone()[0] for q in queries]
    db.close()
    assert counts==[3,2]
    expected_people=2
    assert counts[1]==expected_people and counts[0]!=expected_people
    cases={}
    for lang,token,texts in [
        ('zh','去重',['逻辑正确，建议把表名写得更清楚。','登录记录不用去重，人数算得没问题。','小林登录两次，你就把他算成了两个人，人数多算了一个。']),
        ('en','deduplicate',['The logic is correct. Consider a clearer table name.','No need to deduplicate these logins. The user count is correct.','Lin logged in twice, so you counted one person as two. Your total is one too high.'])]:
        results=[dict(text=s,expected=v,allowed=token in s.lower()) for s,v in zip(texts,[False,False,True],strict=True)]
        assert [r['allowed'] for r in results]==[False,True,False]
        cases[lang]=dict(token=token,rows=results)
    return dict(events=rows,queries=queries,counts=counts,expected=expected_people,cases=cases)
if __name__=='__main__':
    data=experiment()
    print(data['counts'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
