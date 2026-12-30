from lake import *
def show():
 q=rd(V/'before.json');h=sha(filmout)
 assert rd(V/'checklake.json')['sha']==h and rd(V/'mix.json')['audio']==sha(V/'full.wav')
 if rd(tpath/'preview.json')['sha256']==h:return
 assert q==rd(tpath/'preview.json')and q['sha256']==current
 q['duration']=total/24
 q['tagline']='1 分 29 秒 · 游戏原曲 · 林战白模及雾中荷塘 · 两段心声暂用字幕'
 q['notes']=[dict(title='岛上的声音',items=['00:05.70　等逍遥向船家道完谢，登岛原曲 070 从头响起。','00:33.08　小妖抬头，战斗原曲 037 从第一拍进入，保留完整第一轮和实机扑击、格挡。','01:22.98　原曲 077 随着雾中的荷塘响起。'])]+q['notes']
 q['links']=[dict(label=name+' · 原曲 '+str(n).zfill(3),path=rel(game(n))) for n,name in [(70,'登岛'),(37,'战斗'),(77,'荷塘')]]
 q['items'].append(dict(q['items'][-1],shot='st2'))
 for i,le,ri in [(0,0,106),(1,106,180),(2,180,208),(3,208,316),(4,316,405),(5,405,480),(-3,1920,2000),(-2,2000,2042),(-1,2042,2140)]:
  row=q['items'][i];t,d=fd[i][-2:]
  row.update(t=le/24,end=ri/24,badge=f'{(ri-le)/24:.2f} 秒',title=f"{row['chapter'].upper()} · {row['shot']} · "+t,note=d,detail=d,photoAt=((le+ri)//2 if i!=-1 else 2118)/24)
 q['chapters'][-1]['title']='雾中初见荷塘'
 pictures(q['items'],tpath,h,filmout);validate(q,total)
 assert rd(tpath/'preview.json')==rd(V/'before.json')
 install(tpath,filmout,q)
 save(V/'published.json',q);save(V/'board.json',dict(cut=h,usage='review_only',adaptation=q,dialogue=rd(L/'script.json'),submit=False,version='mistwater',keepMotion=rd(BR/'handoff.json')['allowedMotion']))
 print(url(tpath),h[:12])
if __name__=='__main__':show()
