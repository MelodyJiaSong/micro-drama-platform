"""按真实移动回包遍历外景，触发跨图后重载原存档循路回位。"""
from field import flood
import sys,traceback
trips=[
 ('blossom',23,378,lambda u,v:30<u<161 and -35<v<64),
 ('canal',23,377,lambda u,v:21<u<158 and -40<v<77),
 ('coast',23,375,lambda u,v:10<u<129 and -34<v<66),
 ('cliff',22,195,lambda u,v:72<u<162 and -13<v<122),
 ('blossom_before',22,250,lambda u,v:30<u<161 and -35<v<64),
 ('sanctuary',22,284,lambda u,v:81<u<139 and 10<v<83),
 ('sanctuary_after',23,385,lambda u,v:81<u<139 and 10<v<83),
 ('moat',22,199,lambda u,v:20<u<162 and -40<v<72)]
if __name__=='__main__':
 for name,ch,j,limit in trips:
  if len(sys.argv)>1 and name not in sys.argv[1:]:continue
  try:flood(name,ch,j,limit)
  except Exception:traceback.print_exc()
