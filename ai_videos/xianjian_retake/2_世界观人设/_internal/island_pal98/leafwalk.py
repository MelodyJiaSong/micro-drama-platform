"""实走水阵可分离区，荷叶传送保留起止，绝不折算为可走直路。"""
from field import flood
from sitewalk import *
targets=[200,203,204,206,207,210,215,219,222,225,226,231,234,237,238,239,242,245,246,247,248]
for j in targets:
 k='lotus'+str(j)
 try:
  if not (root/'game'/k/'grid.json').exists():flood(k,22,j,lambda u,v:20<=u<=139 and -41<=v<=56)
  if not (root/'traversal'/k/'survey.json').exists():acquire(k)
 except Exception as exc:print(j,repr(exc),flush=True)