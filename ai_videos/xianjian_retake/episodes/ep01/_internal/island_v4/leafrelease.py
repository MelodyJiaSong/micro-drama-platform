from tidepublish import *
from leafcut import *
import crosscheck,copy
def check():
 f=L/'draft.mp4';crosscheck.Q=L
 crosscheck.inspect('pair',f,2088)
 c=rd(L/'checkpair.json');assert not c['black']and not c['holds']
 assert rd(L/'timing.json')['voice']==wordline
 assert rd(L/'timing.json')['assets']==rd(BR/'timing.json')['assets']
 assert len(rd(L/'script.json')['thoughts'])==2
 assert [x['text']for x in rd(L/'script.json')['thoughts']]==utterances
 q=rd(L/'mix.json')
 assert q['events']==rd(BR/'mix.json')['events'] and len(q['events'])==21
 assert q['game']==sha(gs/'Sounds.mkf')
 stems=wav(str(L/'dialogue.wav'));oldstem=wav(str(BR/'dialogue.wav'))
 assert np.array_equal( portion(stems,0,5.71),portion(oldstem,0,5.71))
 m=stems.copy();m[:span(5.71)]=0
 levels=[]
 if q['serviceTake']:
  assert q['thoughts']==2 and len(rd(DUB/'aligned.json'))==4
  mix=wav(str(f));bed=wav(str(L/'beds.wav'))
  for j,(a,b) in enumerate(vt):
   x,z,y=[portion(w,a,b).ravel().astype('float64')for w in (m,mix,bed)]
   db=float(20*np.log10(np.linalg.norm(x)/np.linalg.norm(y)))
   corr=float(np.dot(x,z)/np.linalg.norm(x)/np.linalg.norm(z))
   print(phrases[j],round(db,1),round(corr,3))
   assert db>6 and corr>.84
   levels.append([a,db,corr])
   portion(m,a,b)[:]=0
 assert np.max(abs(m))==0
 assert np.max(abs(portion(stems,35.63,37.30)))==0
 assert np.max(abs(portion(stems,41.96,87)))==0
 v=rd(BR/'handoff.json')
 assert all(sha(R/r['motion'])==r['sha']for r in v['allowedMotion'])
 sample([('final',f,[213,563,602,647,681,719,759,789,800,821,861,880,912,950,977,1013,1294,1856])],'two_final',310,cols=3)
 save(L/'qc.json',dict(sha=sha(f),ver=sha(f)[:12],received=q['serviceTake'],timedCaptions=wordline,heardLevels=levels,oldvoiceRemoved=True,originalEffects=len(q['events']),keptMotion=[r['sha']for r in v['allowedMotion']]))
def build():
 f=L/'draft.mp4';result=rd(L/'qc.json');assert sha(f)==result['sha']
 src=rd(tpath/'preview.json')
 base=rd(L/'before.json');assert base['sha256']==old
 if src['sha256']==sha(f):return
 assert src==base or ((L/'published.json').exists()and src==rd(L/'published.json') and result['received'])
 q=copy.deepcopy(base);narrated=result['received']
 for row in q['items']:
  row['subtitle']=' '.join(v for a,b,v in wordline if row['t']<b and row['end']>a)
  if row['chapter']=='s32':
   idx=int(row['shot'][2:])
   if idx in [3,4,7,10,11,12]:
    ti,description={3:('落叶逆行','叶子开始逆风移动，逍遥这才察觉不对。'),4:('循着落叶望去','心声收住。等林子安静下来，才见地上的叶丛动了。'),7:('小妖抬头','看清小妖的模样，逍遥吃了一惊。'),10:('架住第一扑','只听见扑击和刀背接住小妖的声音。'),11:('被撞得退了半步','逍遥这才想起自己连一招剑法都没学过。'),12:('咬牙迎战','他重新握稳刀，盯住小妖。最后一个字落下，小妖再次起跳。')}[idx]
    row.update(title=f'S32 · st{idx} · {ti}',detail=description,note=description)
  if row['chapter']=='s31'and row['shot']=='st4':
   row['detail']=row['note']='逍遥看向林口，记住通往海边的小径。'
 q['tagline']=('两段心声已配音' if narrated else '心声暂用字幕 · 待配音')+' · 1 分 27 秒 · 00:20 至 01:20 为动作白模'
 q['notes']=[dict(title='林战 · 两处心声',items=[
 ('本版已混入两段角色录音。' if narrated else '两段新心声目前仅有字幕。登岸对白、配乐和实机音效保留。'),
 '00:24.7　'+utterances[0],
 '00:33.3　'+utterances[1],
 '第一扑和格挡之间不说话。第二扑开始后，战斗全程只留现场声音和音乐。',
 '审看版的飘叶提示不进入两条无声动作参考。风咒特效交由 Seedance 设计。'])]
 for s in [str(q),str(rd(L/'timing.json')),str(rd(L/'plan.json')),(L/'grove.ass').read_text('utf-8-sig')]:
  for oldline in ['我只求一颗仙丹','咦？','回忆·','你不是很想学剑吗','你要教我剑法','再不回去','拼了命','想起那晚的邀约','酒剑仙','往一边躲','藤条得收回去']:
   assert oldline not in s,oldline
 assert all(not x['subtitle'] for x in q['items']if 5.71<=x['t'] and (x['t']>=42 or x['end']<=24.73))
 pictures(q['items'],tpath,sha(f),f);validate(q,2088)
 assert rd(tpath/'preview.json')==src
 install(tpath,f,q)
 save(L/'published.json',q)
 save(L/'board.json',dict(cut=sha(f),usage='review_only',adaptation=q,dialogue=rd(L/'script.json'),version='two-thoughts',submit=False))
 print(url(tpath),q['tagline'],flush=True)
if __name__=='__main__':
 if 'show'in sys.argv:build()
 else:check()

