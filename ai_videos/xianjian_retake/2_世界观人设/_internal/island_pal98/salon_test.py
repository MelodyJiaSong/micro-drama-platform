"""仅试装，不保存工程。"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from levels import load,save,D
from niche import *
from supports import cast_visible,touch
from bronzework import burner,hall_finish
from retinue import resting
_,m,s=load('north02','shuiyue_after')
hall_finish(s,m,True)
burner(s,m)
chest(s,m,True)
for k in ['palace','hallway']:touch(s,m,k)
q=resting(s,m)
save(D/'reconciliation/north02/positions_revised.json',q)
