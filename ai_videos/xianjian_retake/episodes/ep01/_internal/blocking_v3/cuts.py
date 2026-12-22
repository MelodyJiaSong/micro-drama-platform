from sheet import *
data=read(work/'frames.json')
for sc in ['1','23','4','56']:
    batch=[(k+' '+str(i+1),f['image']) for k,fr in data.items() for i,f in enumerate(fr) if k.split('.')[0] in sc]
    sheet(batch,'cuts'+sc,228,5)
