from tidepublish import *
from ferrypatch import F0,F1,frames,pieces,starts,nr,lines2
def couple():
 for d,j,tag in [(one,'01','a'),(two,'02','b')]:
  mov=Y/(j+'.mp4');src=rd(d/'preview.json');q=copy.deepcopy(src);h=sha(mov)
  assert rd(Y/f'check{tag}.json')['sha']==h
  if q['sha256']==h:continue
  assert rd(Y/(j+'.json'))['source'if j=='01'else 'parent']==q['sha256']
  if j=='01':
   q.update(tagline='5 分 47 秒 · 720p · 配乐与蓝巾随从对白修订')
   q['notes'].insert(0,dict(title='声音修订',items=['追逐、梦醒、出房、客栈来客、讨酒和三更之约用了六段连续配乐。','04:26 起，蓝巾随从的两句拒酒对白用了同一声样的录音。画面和字幕未改。']))
   validate(q,8319)
  else:
   assert round(q['items'][86]['t']*24)==F0 and round(q['items'][88]['t']*24)==F1
   rows=q['items'][:86]
   detail=['把救婶要用的破天锤裹住。','他想起水生叔说亲眼见过仙女，知道该去渡口找谁。','带上包袱，马上出门。','穿过街巷，渐渐听见潮声。','水生叔和张四都在栈桥上。','浪打上木桩，让人看清船家不愿出海的原因。','逍遥先喊住水生叔，求他帮忙。','水生叔怕风浪太大，拒绝了他。张四这才开口。']
   patch=[]
   for r,((k,l,u,fx,ch,ti),sn)in enumerate(zip(pieces,['8','9','10','1','2','1','1a','1b'])):
    t,v=[(F0+x)/24 for x in starts[r:r+2]]
    line=' '.join(x for m,n,x in lines2()if m<(v-F0/24) and n>(t-F0/24))
    if r==7:line=lines2()[-1][-1]
    if r==6:line=' '.join(x[-1]for x in lines2()[2:4])
    patch.append(dict(shot=ch+'_st'+sn,t=t,end=v,title=f'{ch.upper()} · st{sn} · {ti}',chapter=ch,subtitle=line,detail=detail[r],note=detail[r],badge=f'{v-t:.2f} 秒'))
   pictures(patch,two,h,mov)
   rows.extend(patch)
   for x in q['items'][88:]:
    for key in ('t','end','photoAt'):
     if key in x:x[key]+=(frames-9261)/24
    rows.append(x)
   chs={x['id']:x for x in q['chapters']}
   chs['s29']=dict(id='s29',title='S29 · 赶往渡口')
   for ch in chs:chs[ch]['t']=next(z['t']for z in rows if z['chapter']==ch)
   q.update(duration=frames/24,chapters=sorted(chs.values(),key=lambda x:x['t']),items=rows,tagline='6 分 39 秒 · 720p · 17 场 · 渡口修订')
   q['notes'][0]['items'].insert(1,'06:03 起，逍遥想起水生叔说的话。到了渡口，先求水生叔出海，被拒后再转向张四。')
   validate(q,frames)
  assert sha(d/'preview.json')==sha(d/'preview.json') and src==rd(d/'preview.json')
  install(d,mov,q)
 f=D/'README.md';h=sha(f);b=f.read_bytes();old='第 2 集《为婶求药》6 分 26 秒'.encode();new='第 2 集《为婶求药》6 分 39 秒'.encode()
 if old in b:
  assert b.count(old)==1 and sha(f)==h
  tmp=O/'readme.tmp';tmp.write_bytes(b.replace(old,new));tmp.replace(f)
if __name__=='__main__':couple()
