from build6 import *
from package6 import package
for k in map(int,sys.argv[1:]):
 build(k);critic(k)
 if read(dat(k)/'review.json')['report']['conclusion'].strip('*').startswith('通过'):package(k)
