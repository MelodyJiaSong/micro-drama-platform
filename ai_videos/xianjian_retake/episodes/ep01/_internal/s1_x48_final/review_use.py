from common_s import *
from tools import reference_use as rules
from collections import defaultdict
from urllib.parse import quote
import copy
f=ep/'storyboard/storyboard.json';directory=drama/'2_世界观人设/_internal'
cc=directory/'continuity.json';nav=directory/'review_navigation.json'
reel=ep/'previews/x48_photo_review';r=read(reel/'audio_preview.json')
snapshot=work/'visual_split'
snapshot.mkdir(exist_ok=True)
def backup(file):
 if not (snapshot/file.name).exists():shutil.copyfile(file,snapshot/file.name)
def small(file,data):
 temp=file.with_suffix('.save.tmp')
 temp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
 print(file.name,temp.stat().st_size,flush=True);assert temp.stat().st_size<1000000
 temp.replace(file)
for file in (f,cc,nav):backup(file)
doc=read(snapshot/f.name); now=read(nav); book=read(cc)
photos={(i['chapter'],i['title'].split()[0]):i for i in r['items']}
assert len(photos)==399
def pic(path):return dict(path=path,mtime=int((root/path).stat().st_mtime*1000))
restricted={}
def add(path):
 if path and (root/path).is_file():restricted[rules.fingerprint(root/path)]=path
for c in doc['scenes']:
 for h in c['shots']:
  pair=(c['id'],h['id']);item=photos[pair]
  add(h['image']['path'])
  for i in h.get('inserts',[]):add(i['path'])
  for v in item['frames']:
   add(v['original']);add(v['image'])
  add(item['image'])
  h['image']=pic(item['frames'][0]['original']);h['reviewOnly']=True
  h['inserts']=[dict(path=v['original'],at=round(v['t']-item['t'],2),label='仅供审看')for v in item['frames'][1:]]
  h.pop('framePrompt',None)
  h['sourceLinks']=[t for t in h.get('sourceLinks',[]) if not t['url'].startswith('/episode-preview?')]
  now['frameThumbs']['/'.join(pair)]=pic(item['image'])
  if pair in [('s1','st24'),('s1','st25')]:
   key='g2'if h['id']=='st24'else 'g3'
   h['sourceLinks'].append(dict(label='白模 · 空间备选，未上传',url='/api/media?path='+quote(rel(work/'layout'/(key+'.png')))))
doc['version']='x48_photo_review';doc['notes'][0]='真人分镜和播放器画面仅供审看。人物定妆、净景、道具等实际生成参考单列。白绿人偶仅作空间备选。'
doc['links']=[dict(label='本剧真人分镜与对白',href='/episode-preview?path='+rel(reel)+'&audio=1')]
for g in book['groups']:
 for card in g['cards']:
  for k in card.get('shots',[]):
   item=photos.get((k.get('scene'),k.get('shot')))
   if item:k['image']=item['frames'][0]['original']
book['preview']=rel(reel)
# The board shows a copy of the independently approved, unoccupied courtyard.
# Retain the exact verified background and filename binding for generation only.
plate=drama/'2_世界观人设/background/yuhang/bg26_小巷民宅/bg26_小巷民宅.png'
assert sha(plate)==sha(ep/'scenes/s8/shots/st5/planning/inserts/st5_cut1.png')=='46210055723680334e4fbfb751b0e11a8b479d1a3e350e4cb85fee50407f6e78'
shared={sha(plate):restricted.pop(sha(plate))}
assets={};authorized=defaultdict(set);packs=[]
for s in read(ep/'prompts.json')['content']['scenes']:
 for h in s['shots']+s.get('groups',[]):
  p=shot_pack.shot_dir(ep,s['id'],h['id'])/shot_pack.PACK
  man=read(p/'manifest.json')
  assert man['key']==h['id']
  packs.append((p,man))
  for rr in man['refs']:
   if rr['kind']!='image':continue
   src=rr['src']
   use={'characters':'identity','background':'plate','props':'prop'}[src.split('/')[3]]
   ident=rules.fingerprint(root/src);up=rules.fingerprint(p/rr['upload'])
   assert ident==rr['sha256']==rules.fingerprint(p/rr['file'])
   assert (use=='identity' and rr['role'].endswith('三视图'))or(use=='prop'and rr['role']=='道具定型')or(use=='plate'and rr['role']=='场景净景'),src
   assert ident not in restricted and up not in restricted, (src,restricted.get(ident),restricted.get(up))
   a=assets.setdefault(src,dict(sha256=ident,upload=up,use=use,bindings=[]))
   assert a['upload']==up
   b=[rr['key'],rr['role']]
   if b not in a['bindings']:a['bindings'].append(b)
   authorized[ident].add(use)
for key in ['g2','g3']:
 image=work/'layout'/(key+'.png');ident=sha(image);authorized[ident].add('layout')
 assets[rel(image)]=dict(sha256=ident,upload=ident,use='layout',bindings=[['space_'+key,'仅空间调度']],shots=['ep1_s1_'+key])
policy=dict(shared=shared,review=restricted,assets=assets,allowed={k:sorted(v) for k,v in authorized.items()})
print('packs',len(packs),'assets',len(assets),'review',len(restricted),flush=True)
save(snapshot/'proposal.json',doc);save(rules.policy_for(ep),policy)
for p,man in packs:
 problems=rules.inspect_pack(root,ep,p,man)
 assert not problems,(str(p),problems)
print('all inspected',flush=True)
if 'push' in sys.argv:
 small(f,doc)
 for filename,obj in [(cc,book),(nav,now)]:
  current=read(filename)
  obj['sceneCuts']=current['sceneCuts'];obj['casting']=current['casting'] if 'casting' in current else None
  if obj['casting'] is None:obj.pop('casting')
  small(filename,obj)

