from boards import *
from zipfile import ZipFile
m=read(cc)
t=card(m)
for k,x in t.items():print(k,len(str(x)),str(x)[:130])
print('shots',[(x['scene'],x['shot'],Path(x['image']).name)for x in t['shots']])
print('nav',[(x['id'],Path(x['path']).name) for x in read(nav)['scenePreviews'] if 'arc_v' in x['path']or 's4' in x['id']][-28:])
print('ref',collections.Counter(x['path']for n in range(1,11) for r in read(old(n)/'audio_preview.json')['items'] for k in r.get('referencePacks',[])for x in k['images'] if 'c34' in x['path'] and 'lock60' not in x['path']))
for f in [cc,nav,sb,fp,pp,ep/'_internal/reference_use.json']:
 body=f.read_text(encoding='utf8')
 print(f.name,[(key,body.count(key))for key in ['ZL60','zl60','lock60','c34_','ZL10','arc_v5','赵灵儿']])
 if f.name=='reference_use.json':
  j=body.index('赵灵儿'); print(body[j-150:j+180])
for n in range(1,11):
 data=read(old(n)/'audio_preview.json')
 print(n,[x['file']for x in data['downloads']],sum(len(r['frames'])for r in data['items']))
 for f in data['downloads']:
  if 'cast' in f['file']:
   with ZipFile(old(n)/f['file'])as zip:
    print([x for x in zip.namelist() if x.startswith('c34/')]);s=zip.read('index.html').decode();print(s[s.index('<article id="c34"'):].split('</article>')[0][:600])
s=(p/'arc_v4_cast/index.html').read_text(encoding='utf8')
print(s[s.index('<article id="c34"'):].split('</article>')[0][:1100])
