from rustle import *
def show():
 q=copy.deepcopy(base);h=sha(movie3)
 assert rd(U/'checkshore.json')['sha']==h and rd(U/'mix.json')['audio']==sha(U/'full.wav')
 if rd(tpath/'preview.json')['sha256']==h:return
 assert q==rd(tpath/'preview.json') and q['sha256']==baseh
 q['duration']=count/24
 pending=rd(U/'script.json')['voicePending']
 q['tagline']='1 分 45 秒 · 靠岸与入林 · 林战动作预演 · 雾中荷塘'+(' · 新台词暂用字幕' if pending else '')
 q['notes']=[dict(title='从海上到密林',items=['00:05　张四提醒快到岛了。船头靠上木栈桥，他隔着水叮嘱逍遥早去早回。','00:28　脚步停下，路边一簇蕨叶动了一下。逍遥觉得被盯着，接着才发现落叶在逆风飞。','00:49　小妖抬头。等他看清是什么，才迎来第一扑。','01:39　荷塘里的石柱在雾中分岔，镜头只带出一尊远处的石像。']),dict(title='声音与画面',items=(['“快到了”和新增的心声暂用字幕。靠岸道别有声。']if pending else [])+['登岛、战斗和荷塘分别使用游戏原曲 070、037、077，都从原曲起点开始。扑击、格挡和风咒沿用实机声音。','入林前后的画面供审片。无声动作参考仍是两段各 30 秒的白模。'])]
 rows=[]
 for i,(p,l,n,fx,ti,dt)in enumerate(blocks):
  a=marks[i];b=marks[i+1]
  rows.append(dict(shot='st'+str(i+1),chapter='s31',title=f'S31 · st{i+1} · '+ti,note=dt,detail=dt,t=a/24,end=b/24,badge=f'{(b-a)/24:.2f} 秒',photoAt=((a+b)//2)/24))
 for x in q['items'][6:]:
  for k in ('t','end','photoAt'):
   if k in x:x[k]+=shift
  rows.append(x)
 for x in rows:
  x['subtitle']=' '.join(w for a,b,w in slots if a<x['end'] and b>x['t'])
 q['items']=rows
 q['chapters'][0]['title']='船近仙灵岛 · 草丛异动'
 for c in q['chapters']:c['t']=next(x['t']for x in rows if x['chapter']==c['id'])
 pictures(rows,tpath,h,movie3);validate(q,count)
 assert rd(tpath/'preview.json')==base
 install(tpath,movie3,q)
 save(U/'published.json',q);save(U/'board.json',dict(cut=h,usage='review_only',adaptation=q,dialogue=rd(U/'script.json'),submit=False,version='rustle',keepMotion=rd(BR/'handoff.json')['allowedMotion']))
 print(url(tpath),h[:12],len(rows))
if __name__=='__main__':show()
