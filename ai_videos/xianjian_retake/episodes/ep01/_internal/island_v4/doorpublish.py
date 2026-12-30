from doorjoin import *
from tidepublish import url
def main():
 q=rd(one/'preview.json');h=sha(movie)
 qc=rd(Z/'checkdoor.json');edits=rd(Z/'patch.json')
 assert qc['black']==[3115]and not qc['holds']and qc['sha']==h and qc['frames']==8319
 if q['sha256']==h:return
 assert q['sha256']==sha(R/q['video'])==priorhash
 assert rd(Z/'opening.json')['musicIn']*24==round(q['items'][20]['t']*24)==900
 save(Z/'before.json',q)
 q['tagline']='5 分 47 秒 · 720p · 梦中追逐无配乐'
 q['links']=[x for x in q['links']if x['label']!='游戏原声 · 追逐选曲']
 for x in q['links']:
  if '视线对比' in x['label']:x['label']='第二场视线对比 · 早期剪辑记录'
 q['notes'][0]=dict(title='开场声音',items=['梦中追逐只留脚步、风声、鬼婆的笑声、落石和撞击。剑卡住以后，先听见婶婶喊他。',q['notes'][0]['items'][1]])
 q['notes'][1]=dict(title='镜头变化',items=['02:16　先看三位住客，再跟着李大娘的手势看他们转身。','03:19　酒剑仙靠着右门柱。逍遥开口赶人，镜头落在门槛边那只鞋上。','04:44　脚步声带出白瓷酒壶，酒剑仙闻到酒香，在原处抬起头。'])
 it={x['shot']:x for x in q['items']}
 def cut(s,t,f):
  a,b=it[s],it[t];a['end']=b['t']=f/24
  for x in (a,b):x['badge']=f"{x['end']-x['t']:.2f} 秒"
 cut('s1_st2','s1_st3',900);cut('s3_st2','s3_st3',4792);cut('s3_st5','s3_st6',5076)
 cut('s5_st3','s5_st4',6912);cut('s5_st4','s5_st5',6950)
 for key,frame,line in [
 ('s2_st3',3285,'三个客人在客房门外等着。'),
 ('s2_st5',3408,'李大娘伸手往里一请，三位客人随她的手势转身。'),
 ('s3_st3',4821,'老道仍靠着门柱，抬起双手，笑着摇头。逍遥停下来听他解释。'),
 ('s3_st4',4970,'老道靠在柱子上，仰头讨酒。'),
 ('s3_st5',5044,'逍遥一听要酒，连忙摆手拒绝。'),
 ('s3_st6',5098,'一只鞋还搁在门槛边。老道仰着脸，伸手央求。'),
 ('s5_st3',6881,'脚步声下了楼，逍遥手中提着白瓷酒壶。'),
 ('s5_st4',6942,'门槛边传来一声吸鼻子声，酒剑仙仰起头。'),
 ('s5_st5',6982,'老道倚着右门柱，朝提着酒壶走近的逍遥求一口酒。')]:
  it[key].update(photoAt=frame/24,note=line,detail=line)
 rows=[x for x in q['items']if any(round(x['t']*24)<z['end']and round(x['end']*24)>z['start']for z in edits)]
 for x in rows:assert x['t']<=x.get('photoAt',x['t'])<x['end']
 pictures(rows,one,h,movie)
 validate(q,N)
 assert rd(one/'preview.json')==rd(Z/'before.json')
 install(one,movie,q)
 res=rd(one/'preview.json')
 assert sha(R/res['video'])==h==res['sha256']
 save(Z/'release.json',dict(sha=h,before=priorhash,manifest=sha(one/'preview.json'),qc=qc,changes=edits,marks=[x['shot'] for x in rows],sound=rd(Z/'opening.json')))
 print(url(one),res['editVersion'],[x['shot']for x in rows])
if __name__=='__main__':main()
