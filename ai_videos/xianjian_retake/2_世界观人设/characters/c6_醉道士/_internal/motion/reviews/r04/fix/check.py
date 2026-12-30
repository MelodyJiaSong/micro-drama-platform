from basis import *
track=js(x/'tracks.json')
dir=x/'check'
state={}
errors=[]
for key,tree in track['tracks'].items():
 d=dir/key
 status=d/'states.tsv'
 if not status.is_file():continue
 tests=rows(status,'\t')
 if len(tests)!=4:continue
 index={}
 normal={}
 for z in tests:
  active=z['mode']=='play';fault=z['fault']=='True'
  ident=('play' if active else 'hold')+('-fault' if fault else '-normal')
  assert ident not in index
  tdir=d/ident
  expect='injected' if fault else 'ok'
  n=1 if fault else tree['frames']
  good=(z['status']==expect and z['got']==z['fault'] and z['playing']==str(active) and z['speed']=='0.250000' and
        z['loop']=='True' and all(z[e]=='True' for e in ('preview','frame','angle','layers','reference','pose','prevideo','recompute')) and
        z['oldY']==z['newY'] and int(z['count'])==n)
  item=dict(record=z,actualRows=len(rows(tdir/'pose.csv')),inputs=sha(tdir/'expected.json'),output=sha(tdir/'pose.csv'))
  settings=js(tdir/'expected.json')
  assert not settings['fx'] and not settings['response'] and settings['adjustment']==1 and abs(settings['handOffset']['x']-.01)<.000001
  good=good and n==item['actualRows'] and abs(float(settings['offsetTime'])-float(z['at'])/30)<.0001
  if fault:good=good and not (tdir/'before-video.json').exists()
  else:
   item['encodingGate']=sha(tdir/'before-video.json')
   base=rows(m/'takes/v009_clean'/key/'pose.csv');test=rows(tdir/'pose.csv')
   altered=[i for i,(a0,a1) in enumerate(zip(base,test)) if a0!=a1]
   peak=int(z['at'])
   measured=max((abs(i-peak) for i in altered),default=-1)
   item['edited']=[len(altered),min(altered,default=-1),max(altered,default=-1),peak in altered]
   item['originalPalmY']=base[peak]['rPalmY'];item['editedPalmY']=test[peak]['rPalmY']
   item['palmDelta']={k:sum((float(test[peak][k+e])-float(base[peak][k+e]))**2 for e in 'XYZ')**.5 for k in ('rPalm','lPalm')}
   good=good and item['encodingGate']==item['inputs'] and peak in altered and measured<=12
   normal[active]=item['output']
  if not good:errors.append((key,ident,item))
  index[ident]=item
 if normal[True]!=normal[False]:errors.append((key,'play vs paused',normal))
 state[key]=dict(states=sha(status),tests=index)
 print(key,'items',len(index),'changes',index['hold-normal']['edited'],'palm',index['hold-normal']['palmDelta'],'original y',index['hold-normal']['originalPalmY'],'new y',index['hold-normal']['editedPalmY'])
print('total',len(state),len(errors))
if errors:print('errors',errors[:2])
if len(state)==21:
 assert not list(dir.rglob('*.mp4'))
 log=next(dir.glob('*.log'))
 assert 'C6 FINISH r04fix' in read(log)
 put(x/'results.json',dict(log=sha(log),measurements=state,errors=errors))
 print('results.json',sha(x/'results.json'))
