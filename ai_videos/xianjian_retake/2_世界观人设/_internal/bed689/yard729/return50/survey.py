from pathlib import Path
import json,sys,re,collections
w=Path(__file__).resolve().parent;b=w.parents[1]
f=json.loads((w/'m50_yuhang.json').read_text("utf8"))
objs=f['objects']
for k,z in objs.items():
 if re.fullmatch(r'提梁|提梁手握|汲水桶|洗衣桶|洗衣盆(\.00[1-4])?|院东木桶|井绳|洗衣布(\.00[1-4])?|西舍 · [南北]扇|对门深影|小屋篱笆|口沿横竹[甲乙]|门前青石|东街压口条石|水面(\.00[1-4])?|门石|晾布(\.001)?|横匾|檐外新柳|大陶缸|门边储水缸|素纱灯(\.001)?|青石街砖.039|叠砌井砖.058|庭门地槛|晶液|井石苔痕',k):print(k,z[:3],z[4],z[7:9])
print('furn',collections.Counter(k.split('.')[0]for k,v in objs.items() if re.search('桶|井|湿|影|瓦|墙|巷|灯|盆|苔|竿|草苫|西舍|晾衣|树根|扎绳',k)))
print('light',[(k,v[:4])for k,v in f['lights'].items() if v[0]=='SUN' or (v[1][1]<-11.8 and v[1][1]>-40)])
print('collections',collections.Counter(c for z in objs.values() for c in z[8]).most_common(30))
print('events',json.loads((b/'yard729/events.json').read_text('utf-8-sig'))['outside'])
print('apron',[(k,z[:3],z[4])for k,z in objs.items() if z[0][0]<5.7<z[1][0] and z[0][2]<4.27<z[1][2] and -13<z[0][1]<-12])
print('textures')
for k,t in f['materials'].items():
 if re.search('井|湿布|盆|潮|街砖|老青石|巷湿|素纱|光纸|外墙|地砖|青石|苔|樟干|湿石|柳叶|街石|门板|旧X$',k) and not re.search('[1-9]$',k) and t:
  print(k,[[s[0],{q:qv for q,qv in s[1].items() if q in ('Roughness','Metallic','Normal','Strength','Distance','Base Color','Scale','Emission Strength','IOR','Transmission Weight')}] for s in t.values() if s[0] in ('BSDF_PRINCIPLED','BUMP','TEX_NOISE')][:5])
