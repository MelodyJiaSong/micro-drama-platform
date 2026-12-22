from sluice_views import *
from screen import ffcmd
from tools import shot_pack
def make():
 b=read(delta/'board_packs.json');scene=b['scenes'][0];byid={r['id']:r for r in scene['shots']}
 pages=read(delta/'pages.json')
 data=read(vault/'continuity.json');links=read(vault/'review_navigation.json')
 screen=delta/'edit';movie=screen/'s1_abyss_cut.mp4';edl=read(screen/'edl.json');marks={r['shot'][2:]:r for r in edl['marks']}
 stills=reel/'_internal/frames';stills.mkdir(exist_ok=True)
 pts={'st24':[(4.75,24),(7.1,26),(9.65,27),(11.25,28),(14.2,29),(16.65,30),(19.26,31),(21.88,32),(24.57,33),(27.34,34)],
 'st25':[(28.666666666666668,25),(30,47),(31.8,37),(33.62,38),(34.72,39),(35.77,40)],
 'st6':[(54.84167,6),(57.36,36)],'st19':[(120.75,19),(122.14,43),(123.28,44)],'st20':[(127.08333,20)],'st21':[(129.87533,21),(130.56,45),(132.3,46)]}
 def getframe(k):
  row=marks[str(k)]
  t=row['photoAt']
  if k==36:t=marks['7']['t']-.32
  dst=stills/f'board_{k}.webp'
  ffcmd('-y','-ss',t,'-i',movie,'-frames:v',1,'-quality',91,dst);assert dst.stat().st_size>1400
 with ThreadPoolExecutor(3)as pool:list(pool.map(getframe,[k for group in pts.values() for _,k in group]))
 for k,points in pts.items():
  images=[dict(t=t,original=rel(stills/f'board_{n}.webp'),image=rel(stills/f'board_{n}.webp'),referenceUse='review-only')for t,n in points]
  pts[k]=images
  row=byid[k];row.update(image=stampf(root/images[0]['image']),inserts=[dict(path=f['original'],at=round(f['t']-images[0]['t'],3),label='仅供审看') for f in images[1:]],reviewOnly=True)
  links['frameThumbs']['s1/'+k]=row['image']
  for img in images:
   digest=sha(root/img['image']);assert digest not in policy['allowed']
 scene['purpose']='鬼婆追在身后，风刃断了前路。逍遥入洞后连避三险，最后失手。梦里没拔出剑，醒来倒把家里的床修好了。'
 for name,new in mapping.items():
  page=read(ep/'previews'/name/'audio_preview.json')
  dest=ep/'previews'/new;dest.mkdir(exist_ok=True)
  if dest==reel:page['title']=title
  page.update(version=new,tagline='故事板看表演，模型参考看实际图片。两版共用同一条音轨。',notes=[dict(title='第一场 · 分镜对照',items=['开场留意鬼婆的视线和出招方向。洞内看剑下的深谷与最后的落石。','床脚铜钮先动，随后提销、掀板、盖平、落锁。','主镜与补镜分开列出。沿用旧条显示该素材原来使用的参考，补镜备选仅表示已准备。没有资料包的镜头会留空。'])])
  assert len(page['items'])>=25
  for i in page['items']:
   k=i['shot'];sc=i['chapter']
   if sc=='s1':
    i['referencePacks']=pages[k]
    if k in pts:
     j=byid[k];frames=copy.deepcopy(pts[k]);frames[0]['t']=i['t']
     assert all(i['t']<=x['t']<i['end'] for x in frames)
     i.update(title=k+' · '+j['point'],detail=j['action'],note=j['camera'],frames=frames,image=frames[0]['image'])
   elif sc in ('s2','s3','s4','s5','s6'):
    other=boardmap.get((sc,k),{}).get('generationPacks')
    if other:i['referencePacks']=other
  page['navigation']=[x for x in page['navigation'] if 'storm_'not in x['href']]
  assert (root/page['audio']).is_file()
  for x in page['items'][:25]:
   assert x['referencePacks'][0]['images']
   assert not set(t['image']for t in x['frames']).intersection({r['path']for p in x['referencePacks']for r in p['images']})
  compact(dest/'audio_preview.json',page)
  print(new,(dest/'audio_preview.json').stat().st_size,flush=True)
 for obj in [data,links]:
  for q in obj['scenePreviews']:
   n=Path(q['path']).name
   if n in mapping:q['path']=rel(ep/'previews'/mapping[n])
   if q['id']=='s1':q['title']='S1 · 木头剑 · 双版预览'
 c=get(data,'c40');c.update(summary='梦里的鬼婆沿用婶婶的眉眼、宽颊与发簪。银发、深纹、垂腮和两颗獠牙让她显得年老凶悍。',evidence='角色底片为 S33。她在画左后方追击，只有风刃越过逍遥。洞中呼唤来自梦外的婶婶。')
 d=get(data,'drealm');d['summary']='过水帘后是巨大的地下峡谷。航线始终在半山腰，云层下是一线江河，绕柱后落石突然截断去路。'
 w=get(data,'wedge');w.update(name='床脚铜钮插销',role='暗门锁扣',summary='铁销穿过两道固定铁箍，落在嵌平的铜孔里。提起铜钮才能掀板，按平再落销。',evidence='实机提供床脚与地道的位置。铜钮铁销是为解释开关动作设计的剧版机关。')
 h=get(data,'hatch');h['summary']='与四周木地板共面的暗板。提销掀起后，板下露出窄梯。入口四边保持原来的地平面。'
 for card,assets in [(c,[('婶婶的老年妖妆',woman)]),(d,[('越过石林 · 深谷',ravine)]),(w,[('床脚 · 铜钮与销孔',pin)]),(h,[('合拢 · 木纹齐平',door),('开启 · 下行窄梯',flat)]),(get(data,'bed'),[('床脚 · 合拢',door),('床脚 · 开启',flat)])]:
  if card in [c,w,h]:card['images']=[]
  if card==d:card['images']=[q for q in card['images']if 'bg90'not in q['path']]
  if card==w:card['sources']=[q for q in card['sources'] if 'game_capture'in q['path']]
  card['images']=[dict(label=l,path=rel(p))for l,p in assets]+card['images']
 for group in data['groups']:
  for card in group['cards']:
   for shot in card.get('shots',[]):
    k=shot.get('shot')
    if shot.get('scene')=='s1' and k in pts:
     prompt=byid[k];shot.update(title=k+' · '+prompt['point'],image=prompt['image']['path'])
     if card['id']=='c40':shot['image']=pts['st24'][3]['image']
     if card['id']=='wedge':shot['image']=pts['st21'][1]['image']
 data['preview']=rel(ep/'previews/abyss_photo_review')
 b['version']='abyss_photo_review';b['links'][0]['href']='/episode-preview?path='+data['preview']+'&audio=1'
 b['notes'][0]='故事板只供看戏。模型参考按主镜、补镜和沿用旧条分开显示。卧房用竖直铜钮铁销，地板暗门向上翻。'
 assert b['scenes'][1:]==read(bp)['scenes'][1:]
 assert links['sceneCuts']==read(nav)['sceneCuts']and data['sceneCuts']==read(cc)['sceneCuts']
 for f,obj in [(bp,b),(nav,links),(cc,data)]:
  assert sha(f)==sha(vault/f.name)or read(f)==obj,f
 for f,obj in [(bp,b),(nav,links),(cc,data)]:compact(f,obj)
 for card,path in [(w,oldstop),(h,oldframe)]:
  md=path.parent/(path.stem+'.md')
  if not(vault/md.name).exists():shutil.copy2(md,vault/md.name)
  md.write_text('# '+card['name']+'\n\n[对照动作与镜头](http://127.0.0.1:8766/drama?drama=ai_videos/xianjian_retake&deck=props&id='+card['id']+')\n\n'+card['summary']+'\n\n'+card['evidence']+'\n\n## 拍摄要点\n\n两只固定铁箍夹住一根竖直乌铁圆杆，顶端仅一颗黄铜球钮。铁杆底端插入地板齐平的铜孔。暗板四面没有凸出的围框。道具图不含人手。审批通过的资料包只收无人的物件和场景照。\n','utf8')
 save(delta/'review_stills.json',dict(movie=sha(movie),review={sha(f):rel(f)for f in stills.glob('*.webp')}))
 print('updated',stamp())
if __name__=='__main__':make()

