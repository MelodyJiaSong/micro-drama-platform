from base import *
print(reg["schemaVersion"])
for k,b in reg["buildings"].items():
 print(k,b['title'],','.join(dict.fromkeys(reg['environments'][c]['area']+'='+reg['environments'][c]['areaTitle'] for c in b['cameras'])))

