from maps import *
reg=json.loads((e/'_internal/reference_use.json').read_text('utf8'))
print(reg.keys())
for a in [plate(n) for n in (66,78,79,60,59,57,6,61)]+[person(n) for n in people]:
 h=sha(a);print(a.name,reg['allowed'].get(h),reg['review'].get(h),[f.get('original',f['image']) for i in j['items'] for f in i['frames'] if sha(Path(f.get('original',f['image'])))==h][:1])
