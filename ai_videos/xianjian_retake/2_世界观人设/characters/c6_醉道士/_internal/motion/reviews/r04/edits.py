from links import *
import csv
for s,f in zip(S,[82,250,288]):
 key=s.name[:5];pr=m/'takes/r04_edit7'/key
 a=list(csv.DictReader((pr/'r04-edit.csv').open(encoding='utf-8-sig')))
 print(key,[(q['frame'],q['mode'],q['rY'],q['lY'],q['dr'],q['dl']) for q in a if int(q['frame'])==f or q['mode']=='remote' and float(q['dl'])>0.0005])
 grid(key+'_edit',[(p.stem,p) for p in sorted(pr.glob('r04-*.png'))],2,760,430)
 print('base==rerun',sha(pr/'pose.csv')==sha(m/'takes/r04_open7'/key/'pose.csv'))
