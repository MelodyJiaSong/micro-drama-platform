from inventory import *
from urllib.parse import quote
import urllib.request
sys.path.insert(0,str(Path.cwd()))
from tools.preview_handoff import check
from tools.visual_usage import VisualUsage
from playwright.sync_api import sync_playwright
from urllib.parse import unquote
links={'136':read(u/'links.json')}
root=u
hist={s['id']:s for g in (cur,read(p/'ep03_lotus_take115/preview.json'))for s in g['seedance']['groups']}
def reason(f):
 try:check(read(f),Path.cwd(),spatial=True)
 except ValueError as x:return str(x)
 return None

reg=read(e/'_internal/reference_use.json')
with sync_playwright()as pw:
 br=pw.chromium.launch(channel='chrome',headless=True,args=['--autoplay-policy=no-user-gesture-required'])
 for m in ['136']:
  folder=p/'ep03_lotus_take136';pa=folder/'preview.json';bo=folder/'audio_preview.json'
  z=read(pa);bd=read(bo);gs=z['seedance']['groups']
  deny=reason(pa);denyAudio=reason(bo);print('checks',deny,denyAudio,flush=True)
  
  try:VisualUsage(Path.cwd(),pa.resolve(),z).check()
  except ValueError as err:gate=str(err)
  else:raise AssertionError('旧包意外获准')
  assert z['sha256']==sha(z['video']) and bd['sha256']==sha(bd['audio'])
  assert gs==bd['seedance']['groups']
  served=set();views=set();active=0;total=0
  for gr in gs:
   assert sha(gr['promptPath'])==gr['promptSha256']
   assert Path(gr['promptPath']).read_text('utf8')=='\n'.join([gr['prefix'],*[j['text']for j in gr['shots']],gr['suffix']])
   src=hist[gr.get('sourceGroup',gr['id'])]
   assert all(src[ky]==gr[ky]for ky in ('prefix','promptSha256','promptPath','suffix','space'))
   assert len(src['inputs'])==len(gr['inputs'])
   for n,ref in enumerate(gr['inputs']):
    assert all(ref[key]==value for key,value in src['inputs'][n].items() if key not in ('referenceUse','purpose'))
    u=ref['path'];assert sha(u)==ref['sha256']
    assert Path(u).stat().st_size==ref['bytes']
    served.add(u);total+=1
    if ref['sha256']in reg['review']:
     assert z['seedance']['visualUsage'][u]['referenceUse']=='preview-only';active+=1
   for r0 in gr['shots']:
    ix=r0['item']-1;vitem=z['items'][ix];bitem=bd['items'][ix]
    assert [vitem[k]for k in ('key','t','end')]==[bitem[k]for k in ('key','t','end')]
    reb=next(r for r in gr['inputs']+gr['space'].get('localReferences',[]) if r['tag']==r0['staging']['view'])
    assert reb['path']==bitem['image'] and reb['sha256']==sha(reb['path'])
    for row,d in [(vitem,z),(bitem,bd)]:
     entry=d['seedance']['visualUsage'][row['image']]
     assert entry['sha256']==sha(row['image']) and entry['sha256']in reg['review'] and entry['referenceUse']=='preview-only'
    views.add(bitem['image'])
  print('files',m,total,active,len(views),deny,denyAudio,flush=True)
  page=br.new_page(viewport={'width':1432,'height':940});page.set_default_timeout(14000)
  errors=[]
  def observe(r):
   if r.status>=400 and not(r.status==404 and any(s in unquote(r.url)for s in ['filming.json','favicon'])):errors.append([r.status,unquote(r.url)[-90:]])
  page.on('response',observe);page.on('pageerror',lambda err:errors.append(str(err)[:120]))
  assert page.goto(links[m]['points']['34'],wait_until='domcontentloaded').ok
  v=page.locator('.ep-player video').first;v.wait_for(state='attached')
  page.wait_for_function("v=>v.readyState>=2 && v.currentTime>54",arg=v.element_handle())
  v.evaluate('v=>{v.pause();v.volume=.57;v.playbackRate=1.25}')
  page.wait_for_timeout(260)
  state=lambda:v.evaluate('v=>[v.currentTime,v.paused,v.playbackRate,v.volume]')
  start=state()
  for label in ['Seedance 镜头与参考','完整预览','Seedance 镜头与参考']:
   page.get_by_role('button',name=label,exact=True).click()
   assert state()==start,(start,state())
  select=page.locator('.sd-select select').first
  prompts={};warnings=[]
  for grp in gs:
   gid=grp['id']
   if select.input_value()!=gid:select.select_option(gid)
   page.wait_for_function('id=>document.querySelector(".sd-select select").value===id',arg=gid)
   page.wait_for_timeout(108)
   actual='\n'.join(page.locator('.sd-prompt .sd-text p').all_text_contents())
   assert actual==Path(grp['promptPath']).read_text('utf8')and hashlib.sha256(actual.encode('utf8')).hexdigest()==grp['promptSha256'],(gid,actual[:90])
   assert page.locator('.sd-files:not(.sd-local) button').count()==len(grp['inputs'])
   assert page.locator('.sd-local button').count()==len(grp['space'].get('localReferences',[]))
   if '用途待核对'in page.locator('.sd-pane').inner_text():warnings.append(gid)
   prompts[gid]=grp['promptSha256']
  select.select_option('M023R133');page.wait_for_timeout(180)
  assert 'M023R133'not in warnings and '生成参考'in page.locator('.sd-pane').inner_text()
  page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(450)
  narrow=page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2')
  report=dict(preview=sha(pa),board=sha(bo),matchingHistoricalInputs=total,uniqueOriginals=len(served),blockedRefs=active,reviewOnlyBoardFrames=len(views),historicalWarningGroups=warnings,prompts=prompts,blocked=deny,boardBlocked=denyAudio,authorizationBlocked=gate,optionalHTTPFailures=errors,narrow=narrow)
  write(root/'details.json',report);print(m,len(prompts),len(warnings),narrow,errors[:3],gate[:58],flush=True);page.close()
 br.close()
