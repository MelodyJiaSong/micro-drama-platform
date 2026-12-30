from base import *
import urllib.request as u,concurrent.futures
def check(k):
 h=json.load(u.urlopen("http://127.0.0.1:8766/api/environment-home?drama=xianjian_retake&card="+k,timeout=60))
 assert h["card"]==k
 for name,s in h["projects"].items():
  assert len(s["survey"]["files"])==3 and all(z["fileState"]=="ready" for z in s["survey"]["files"].values()),k
  assert len(s["views"])==6 and s["span"]>0
  assert all(i["fileState"]=="ready" for i in [s["layout"],s["blender"],*s["views"].values()])
 assert all(s["instance"] in h["projects"] for s in h["shots"])
 return len(h["shots"])
with concurrent.futures.ThreadPoolExecutor(3) as ex:
 a=list(ex.map(check,reg["environments"]))
 print(len(a),sum(a))

