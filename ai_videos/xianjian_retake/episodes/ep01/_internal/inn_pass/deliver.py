from boards import *
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import zipfile
def main():
 rows=read(bp);navi=read(nav);world=read(cc);rules=read(reg)
 @lru_cache(None)
 def digest(p):return sha(root/p)
 reports={}
 cold=next(work.glob('inn_final_a_*.json'));fresh=work/'inn_two_episodes_v1.json'
 for r in [cold,fresh]:
  rc=read(r);assert rc['conclusion'].strip('*').startswith('通过')and rc['source']==sha(root/rc['evidence'])
  for p,h in read(root/rc['evidence'])['refs'].items():assert digest(p)==h
 assert '无阻断问题'in read(cold)['conclusion']
 assert set(read(d/'speech_test.json'))=={'final1','final2','late','episode2'}
 assert all(x['ratio']>.95 for x in read(d/'speech_test.json').values())
 for n in ('s1','s2','s1-s6','s7-s16'):
  folder=navitems[n];off=d/'offline'/folder.name;result=read(off/'results.json')
  assert result['zip']==sha(folder/'review_inn2.zip')==sha(off/'review_inn2.zip')
  assert zipfile.ZipFile(folder/'review_inn2.zip').testzip() is None
  reports[n]=result
 print('validated all exports',stamp())
 updates={}
 for n in ('s1-s6','s7-s16','s1-s47',*['s'+str(x)for x in range(1,17)]):
  folder=navitems[n];q=read(dest/(folder.name+'.json'))
  f=folder/'audio_preview.json';park(f)
  if n in ('s1-s6','s7-s16'):
   for i in q['items']:
    sc=rows['scenes'][int(i['chapter'][1:])-1]
    shot=next(p for p in sc['shots']if p['id']==i['shot'])
    if i['chapter']in ('s1','s2'):
     pic=still(root/i['image'])
     for fr in i['frames']:
      h=digest(fr['image']);assert h not in rules['allowed']
      rules['review'][h]=fr['image']
     shot.update(image=pic,reviewOnly=True)
     if i['chapter']=='s2':shot.update(point=i['title'].split(' · ')[-1],adaptation=i['detail'])
     navi['frameThumbs'][i['chapter']+'/'+i['shot']]=pic
     for g in world['groups']:
      for card in g['cards']:
       for v in card.get('shots',[]):
        if v.get('scene')==i['chapter']and v.get('shot')==i['shot']:v.update(image=pic['path'],title=i['title'])
    if n=='s1-s6':
     for gp in shot.get('generationPacks',[]):gp['images']=packpics(gp['key'])
    else:shot['candidateReferences']=i['referencePacks']
    for group in i['referencePacks']:
     assert all(digest(v['path'])not in rules['review'] for v in group['images']),group['key']
    sub=read(dest/(navitems[i['chapter']].name+'.json'))
    thumb=next(v for v in sub['items']if v['shot']==i['shot'])
    assert thumb['image']==i['image'] and thumb['referencePacks']==i['referencePacks']
  updates[f]=q
 for i,key in enumerate([name1,name2],1):
  nm='s'+str(i);f=ep/'previews'/key;page0=read(d/(key+'.json'));assert digest(page0['video'])==page0['sha256']
  note=['','00:33 梦话保留音高，缩短八帧。01:10 与 01:34 留出松开衣领的动作。','00:17 两位随从从首领后面先后进房。00:50 听见关门再数钱，最后看醉汉倚着门柱。'][i]
  page0['notes']=[dict(title='本版审看',items=[note])]
  for doc in (navi,world):
   doc['sceneCuts']=[x for x in doc['sceneCuts'] if x['id']!=nm]+[dict(id=nm,title=page0['title'],path=rel(f))]
   for v in doc['sceneCuts']:
    if v['id']=='s1-s6':v['title']='第 1 集 · 三更之约 · 历史粗剪 v1（旧）'
   for v in doc['scenePreviews']:
    if v['id']==nm:v['title']=['','S1 · 木头剑 · 双版与白模','S2 · 五百文 · 双版预览'][i]
  updates[f/'preview.json']=page0
  receipt=dict(status='pending_director_review',title=page0['title'],sha256=page0['sha256'],duration=page0['duration'],cuts=rel(f/'_internal/edl.json'),check=rel(f/'_internal/qc.json'),scope='ep01/'+nm,preflight=rel((t if i==1 else d)/'ready.json'),independent=rel(cold),speech=rel(d/'speech_test.json'),audio='已回听。第一场用现有拍摄声低弦和铜管、游戏音乐、床边配乐。新曲没有用到。第二场为拍摄声、游戏主题、原有服务配乐。',authorization=auth if i==2 else '仅改剪',credits=sum(read(j)['credits']for j in (d/'ledger').glob('*.json')) if i==2 else 0)
  updates[f/'_internal/delivery.json']=receipt
 for f,o in [(bp,rows),(cc,world),(nav,navi),(reg,rules)]:
  park(f);updates[f]=o
 for f,v in updates.items():
  if f.exists():park(f)
  p=f.with_suffix('.innpass.tmp');compact(p,v);assert read(p)==v;p.replace(f)
 for f in [ep/'README.md',drama/'README.md']:
  park(f)
  doc=f.read_text('utf8').replace('previews/s1_stride_cut)','previews/s1_pulse_cut)').replace('起跑新版 · 导演审看','追影与梦醒 · 导演审看').replace('下表中的整集预览仍用前一版。','下表第一、二集为本次有声故事板。').replace('previews/ep01_blocking_v3)','previews/abyss_review_s1_s6&audio=1)').replace('previews/ep02_s7_s16)','previews/x48_review_s7_s16&audio=1)').replace('05:35','05:44')
  if f==ep/'README.md' and name2 not in doc:doc=doc.replace('## 当前分集审看','## 当前分集审看\n\n[第二场 · 五百文 · 导演审看](http://127.0.0.1:8766/episode-preview?path='+rel(ep/'previews'/name2)+')')
  f.write_text(doc,'utf8')
 save(d/'reviewed.json',dict(at=stamp(),films=rel(cold),episodes=rel(fresh),bundles=reports,receipts={rel(f):sha(f)for f in updates},scope='新拍第二场、第一场改剪、两集有声故事板。其余为历史版本。'))
 print('urls ready',stamp())
if __name__=='__main__':main()
