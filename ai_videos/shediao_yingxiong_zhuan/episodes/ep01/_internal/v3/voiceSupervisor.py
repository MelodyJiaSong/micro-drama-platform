"""按三剪顺序只生成已具备选段的混音试样。不覆盖先前锁定的试样。"""
from conformLive import *
def scan_pending():
 todo=[]
 for p in K.glob('*/slate.json'):
  k=p.parent.name
  if (C/'qc'/('record'+k)/'scribe.json').is_file()and not(Z/(k+'.json')).is_file():todo.append(k)
 if todo:scan(todo,True)
def walk(h,only=None):
 notes=selections();sel=ordering(notes);ready=[];records=[];dropped=[]
 seen=set();signed=0;lock=C/h
 for i in range(1,32):
  if only and i not in only:continue
  cast=[x for x in pl if x['part']=='s'+str(i)]
  if not cast:continue
  ids=[x['id']for x in cast];wait=[]
  for key in ids:
   plan=sel[key];k=plan['take'];p=Z/(k+'.json')
   if not p.is_file():wait.append(k);continue
   found=next(e for e in get(p)['edits'] if e['id']==key)
   if not found['usable']and not plan.get('manual'):wait.append(k+'!');continue
   signed+=1
  if wait:
   print('未配',i,' '.join(sorted(set(wait))));dropped.append(i);continue
  p=lock/f's{i}'
  subset={key:sel[key]for key in ids}
  stamp=dict(timeline=sha(V/'timeline.json'),sessions=sha(C/'sessions.json'),performance=subset,code={z:sha(V/(z+'.py'))for z in ['conformLive','placeVoice','conformVoice']})
  if (p/'sheet.json').exists():
   assert stamp==get(p/'sheet.json'),i
  else:
   monitor(h,i);dump(p/'sheet.json',stamp)
  a=get(p/'alignment.json')
  assert [e['id']for e in a['lines']]==ids
  records.extend(a['lines']);seen.update(ids);ready.append(i)
 defects=errors(records)
 print('场',ready,'条',len(records),'备选',signed,'缺',dropped,'时间复查',defects,flush=True)
 dump(lock/'review.json',dict(available=signed,ready=ready,missing=dropped,exceptions=defects,takes=records))
if __name__=='__main__':
 scan_pending()
 walk(sys.argv[1],[int(v)for v in sys.argv[2:]])