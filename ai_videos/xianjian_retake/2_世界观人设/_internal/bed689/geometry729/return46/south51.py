"""对照送审记录的三列南行穿篱及回程，逐段检查实际抵达格。"""
from revisit import *
for col in (101,102,103):
 plan=[(95,18),(103,18),(103,24),(103,31),(col,31),(col,37),(col,38),(col,43),(col,46),(col,51),(col,46),(col,43),(col,38),(col,37),(col,31),(103,31),(103,24),(103,18),(95,18),origin]
 for u in (101,102,103):
  for v in range(47,52):seen.add((u,v))
 play('far'+str(col),list(dict.fromkeys(plan[:10]))+plan[10:])

