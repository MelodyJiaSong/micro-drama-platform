import sqlite3
from collections import Counter

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(id INTEGER PRIMARY KEY, amount INTEGER NOT NULL);
CREATE TABLE items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders);
INSERT INTO orders VALUES(1,100),(2,60);
INSERT INTO items VALUES(1,1),(2,1),(3,2);
CREATE VIEW detail AS SELECT o.id, o.amount FROM orders o JOIN items i ON o.id=i.order_id;
""")
queries = [
    "SELECT SUM(amount) FROM orders",
    "SELECT SUM(amount) FROM detail",
    "SELECT SUM(DISTINCT amount) FROM detail",
    "SELECT SUM(amount) FROM (SELECT DISTINCT id, amount FROM detail)",
]
for amount, expected in [(60,[160,260,160,160]), (100,[200,300,100,200])]:
    db.execute("UPDATE orders SET amount=? WHERE id=2", (amount,))
    totals = [db.execute(q).fetchone()[0] for q in queries]
    assert totals == expected
    print(amount, totals)

# Synthetic examples. Slots 1 and 2 swap in the second call.
def decide(ab, ba):
    first = {1:"A", 2:"B", 0:"tie"}[ab]
    second = {1:"B", 2:"A", 0:"tie"}[ba]
    return first if first == second else "conflict"

assert [decide(*pair) for pair in [(1,1),(2,2),(1,2),(2,1)]] == ["conflict","conflict","A","B"]
sample = [(2,1,"B")]*36 + [(1,2,"A")]*36 + [(1,2,"B")]*8 + [(0,0,"tie")]*10 + [(1,1,"A")]*10
results = [(decide(x,y),human) for x,y,human in sample]
auto = [(winner,human) for winner,human in results if winner in ("A","B")]
consistent = sum(w != "conflict" for w,_ in results)
matched = sum(w == h for w,h in auto)
assert (consistent,len(auto),matched) == (90,80,72)
print(Counter(w for w,_ in results),consistent/len(results),len(auto)/len(results),matched/len(auto))
