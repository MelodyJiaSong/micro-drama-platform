from revise import *
from cue import adjust
def fix():
 changed=set()
 for k in mapping:
  loc=Path(assets[next(iter(mapping[k].values()))[-1]]['path']).parent
  rows=read(loc/'projection.json')
  for row,pick in zip(rows,scenes[k]['shots'],strict=True):
   old=row['subtitle'];adjust(row)
   pk={a['name']:a['pid'] for a in row['actors']}
   for speaker in row['speakers']:
    if speaker not in pk:pk[speaker]=pick['characterPackages'].get(speaker) or next(p['id'] for p in packs.values() if p['character']==speaker)
   if old!=row['subtitle'] or row.get('off') or pick['speakers']!=row['speakers'] or pk!=pick['characterPackages']:changed.add(k)
   pick.update(speakers=row['speakers'],characterPackages=pk)
 print(sorted(changed))
if __name__=='__main__':
 previous=sha(regpath);before=sha(sel);mapping=read(w/'mapping.json')
 characters()
 for k in read(w/'newkeys.json'):revise(k,mapping)
 fix();Registry.model_validate(reg)
 assert previous==sha(regpath) and before==sha(sel)
 if 'write' in sys.argv:save(regpath,reg);save(sel,doc);save(w/'mapping.json',mapping)

