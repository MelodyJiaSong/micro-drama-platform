from read2 import *
import shoot
from tools.production_checklist import ProductionChecklist
shoot.work=d;shoot.groups=keys;shoot.pack=p2;shoot.auth=auth;shoot.scope=read(d/'scope.json')
assert sha(d/'ready.json')==sha(drama/'production_checklist.json')
ProductionChecklist().gate(ep)
shoot.main(keys)
