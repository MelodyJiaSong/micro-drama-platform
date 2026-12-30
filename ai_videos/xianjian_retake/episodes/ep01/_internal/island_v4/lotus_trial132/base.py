from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lotus_take128'))
from units import *
import copy
U=I/'lotus_line131'
N=E/'previews/ep03_lotus_lab129'
O=E/'previews/ep03_lotus_take128'
T=E/'previews/ep03_lotus_take130'
B=E/'previews/ep03_lotus_lab130'
C=E/'previews/ep03_lotus_take131'; J=E/'previews/ep03_lotus_lab131'; t=read(T/'preview.json');b=read(B/'preview.json')
import numpy as np
def run(cmd):
 sp.run(['ffmpeg','-y','-nostdin','-loglevel','error']+list(map(str,cmd)),check=True)

import shutil
Z=I/'lotus_trial132'
P2=E/'previews/ep03_lotus_trial132'
C2=E/'previews/ep03_lotus_take132'
shot='s34_st17'
trial='c8bc0d71b24b4cde8bd708a24b654c61'
que=vr.QUEUE/trial
record=read(que/'review.json')
p2=record['plan']
assert p2['source_hash']==sha(N/'preview.json') and [x['group']for x in p2['rows']]==['M020A','M020B','M020C']
assert read(que/'clicked.json')['digest']==vr.fingerprint(record)
seq=read(C/'preview.json')
new=read(J/'preview.json')
assert seq['items'][18]['key']==shot and new['items'][19]['key']==shot