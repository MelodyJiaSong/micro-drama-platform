from river11 import *
w11=run11
pa=read(pp)
ref13={r['key']:r for r in pa['content']['scenes'][12]['groups'][0]['refs']}
reg0=read(reg)
D=[(18,1,1,2,11),(18,2,3,6,18),(18,3,7,11,24),(22,1,1,5,15),(22,2,6,6,5)]
speakers={'李逍遥':'c1','张四':'c29','水生叔':'c9','香兰':'c19'}
img={'c1':'X48Bv3','c9':'c9v4','c29':'c29v4','c19':'c19v3','bg23':'portv4','bg56':'bg56','bg48':'bg48','bg8':'gatev4'}
label={'c1':'李逍遥','c9':'水生叔','c29':'张四','c19':'香兰','bg23':'水陆码头','bg56':'两市交界','bg48':'东市河岸','bg8':'客栈前坪'}
order={(18,1):['bg23','c1','c29'],(18,2):['bg23','c1','c9'],(18,3):['bg23','bg48','c1','c9','c29'],(22,1):['bg56','bg48','c1','c19'],(22,2):['bg8','c1']}
shotmap={(int(i['chapter'][1:]),int(i['shot'][2:])):i for i in book['items']if i['chapter']in ('s18','s22')}
words={(int(i['chapter'][1:]),int(i['shot'][2:])):(i['who'],i['text'])for i in book['cues']if i['chapter']in ('s18','s22')}
words[18,1]=('李逍遥','张四哥，今天有鲜虾吗？')
act={
 (18,1):'鱼棚无虾，伙计来到邻近短木栈桥。先沿水面看小船和岸上的空篓，再看米衣伙计隔着两步向刚靠岸的张四询问。声音先入，张四闻声回头。接听者的肩背在画边，张四望向他答话，最后低头看瘪下去的渔网。',
 (18,2):'张四说一条也没捞到。守在近桥边的水生叔听到两个人谈出海，摘下肩上的网绳，顺口叫住正要离开的伙计，凑近一点神秘地说起昨天海上的见闻。先看两人在一条栈桥上的相对位置，切斗笠下渔人说到仙女时发亮的眼睛，留住青年忍笑的反应。被他打趣，渔人反倒收起笑认真辩解。只拍两人，张四留在岸上画外。',
 (18,3):'青年带笑接话，斗笠渔人转向远处，坚持说是亲眼见过。短暂顺着视线看水面晨雾中的青山，不出现仙女。张四从桥根的石阶上接过话，先看一眼前景两人再说，提及老婆婆时有些窘，避开青年的目光。青年回头向他问，最后半句望向海面，笑意慢慢收住。留出末尾三秒实拍走位：青年转身由桥板走上石岸，沿岸进左侧市街，机位保持在岸侧，水面退到身后。两位渔人都留在码头。',
 (22,1):'接着上一段上岸，开头青年从画右沿石岸走向左侧市街，后方还看得到水面。听到脚步，先见深蓝衣香兰从街巷的左边向右跑来，隔着几步急喊，青年停步找她。保持两人同时入画让她在离他一步时刹住、喘气，手留在自己身侧。青年追问时切向他脸上的笑意骤失，反打姑娘喘定说清急讯，青年应声后从她身边错开向左奔出。最后让镜头跟上他迈出的前两步。她不拉扯他。',
 (22,2):'只有一个青年。石井在左前景，木楼正门敞开，摄影机从青年右后方跟他跑过院口和石井，顺着向左前方的惯性斜穿前坪。他毫不迟疑地跑进敞开的客栈正门，跟焦停在门槛，留下院里的余响。'
}
axis={(18,1):'伙计站短桥口画左看右，张四在画右石堤边看左，青绿窄头带，长发褐衣。',(18,2):'伙计画左看右，斗笠水生叔画右看左，桥面水平，两人的脚都踏在木板上，江水在桥外。',(18,3):'沿用短桥，青年画左看画右的斗笠水生叔。张四青绿发带、无帽，留在桥根左后方石堤，不与水生叔交换造型。张四插话时用三人同框明确新视线，青年转向岸边再接话。',(22,1):'街巷通向左侧客栈，水在右后景。深蓝单髻香兰在左面向右，米衣青年在右面向左，视线相接。沿两人连线同侧拍正反打。',(22,2):'青年跑离摄影机，井在左，门在前。镜头绝不穿过门板。'}
def refs(ids,people):
 r=[]
 for cid in ids:
  if cid=='c1':r.append(ref13['c1B_选角近照'])
  path=ref11[img[cid]];item=reg0['assets'].get(path)
  key,role=item['bindings'][0]if item else (cid+'_'+label[cid],label[cid]+'三视图'if cid[0]=='c'else '场景净景')
  r.append(dict(key=key,role=role,kind='image',path=path))
 for name in dict.fromkeys(people):
  cid=speakers[name]
  path=ref13[cid+'_'+name+'_audio']['path']if cid in ('c1','c19')else names[name]['screenTestAudio']
  r.append(dict(key=cid+'_'+name+'_audio',role=name+'的声音',kind='audio',path=path))
 return r
def job(s,j,l,h,dur,group=True):
 key='ep1_s%d_'%s+('g%d'%j if group else 'st%d'%l)
 seq=[words[s,i]for i in range(l,h+1)if (s,i)in words]
 rs=refs(order[s,j],[v[0]for v in seq])
 tags='、'.join(chr(96)+z['key']+'=>@'+chr(96)for z in rs)
 ins=act[s,j]if group else shotmap[s,l]['detail']
 if (s,l)==(18,1)and not group:ins='沿水面望向石岸和空鱼篓。逍遥在画外问船家有没有鲜虾。'
 if (s,l)==(18,11)and not group:ins+=' 他继而离开短桥，踏上通往市街的石岸。'
 audio='普通话，声样仅确定本人音色。每人看向当下交谈对象，先听清再接话，只有说话者对口型。每句只说一次，依次为：'if seq else '无人说话，只留跑步声、衣料摩擦声和短促呼吸。'
 brief='\n'.join([key,'时长：%d秒'%dur,'比例：16:9','参考：'+tags,'真人实拍古装电影。清早，淡金色侧逆光，阴影通透，旧木和青灰石板低饱和，脸部肤色自然，真实镜头景深与运动模糊，避免磨皮。定妆图仅锁定五官、服装，演员有自然呼吸和微表情。青年用选角近照的脸、三视图的米衣和高束发，白店巾搭右肩。红果已收进腰侧素布袋，双手空着，无兵器。','空间与连续性：'+axis[s,j],'表演：'+ins,'以人物察觉、视线和转身推动镜头变化，保持动作连续，不看摄影机，人物手部自然，不做刻意摆拍。',audio,*[n+'：'+t for n,t in seq],'仅自然同期声，不加配乐、解说、字幕、题字、标识或水印。'])
 g=dict(id=key,text=brief,refs=rs)
 if group:g.update(duration=dur,shots=['ep1_s%d_st%d'%(s,k)for k in range(l,h+1)])
 assert not shot_pack.model_problems(g,'seedance2.5')
 return g
def compile11():
 fi=read(ep/'filming.json');p=copy.deepcopy(pa);rr=copy.deepcopy(reg0)
 keys=[];timing={};allj=[]
 for s in [18,22]:
  n='s'+str(s);scene=next(i for i in fi['content']['scenes']if i['id']==n)
  sh=[];gs=[];scene['groups']=[]
  for k,j,l,h,dur in D:
   if k!=s:continue
   g=job(s,j,l,h,dur);keys.append(g['id']);gs.append(g)
   timing[g['id']]=dict(shots=['st%d'%z for z in range(l,h+1)],seconds=dur,story=act[s,j],lines=[words[s,i]for i in range(l,h+1)if (s,i)in words])
   scene['groups'].append(dict(id='g%d'%j,shots=timing[g['id']]['shots']))
   for i in range(l,h+1):
    orig=shotmap[s,i];st=scene['shots'][i-1];assert st['id']=='st%d'%i
    a=orig['detail']
    if (s,i)==(18,1):a='由水面转向岸上的空鱼篓，逍遥向张四问虾。'
    if (s,i)==(18,11):a+=' 青年离开木桥，上石岸走向市街。'
    if (s,i)==(22,1):a='青年正从石岸转入街口。'+a
    st.update(action=a,beats=a,point=orig['title'].split(' · ',1)[1],blocking=axis[s,j],duration=round(orig['end']-orig['t'],5),dialogue=[dict(speaker=words[s,i][0],text=words[s,i][1],direction='望向正在交谈的人') ] if (s,i)in words else [])
    sh.append(job(s,j,i,i,max(4,math.ceil(st['duration']+.4)),False))
  ps=dict(id=n,source=shot_pack.scene_revision(scene,fi['source_revision']),groups=gs,shots=sh)
  existing=next((z for z in p['content']['scenes']if z['id']==n),None)
  if existing:assert existing==ps,(n,'changed elsewhere')
  else:p['content']['scenes'].append(ps)
  allj+=gs+sh
 for z in allj:
  for x in z['refs']:
   path=x['path'];f=root/path;assert f.exists(),path
   if x['kind']!='image':continue
   h=finger(f);assert h not in rr['review'],path
   if path not in rr['assets']:
    use='plate' if x['key'].startswith('bg')else'identity'
    dest=w11/'samples'/h;(dest/'upload').mkdir(exist_ok=True,parents=True)
    if not(dest/f.name).exists():shutil.copy2(f,dest/f.name)
    dst=dest/shot_pack.upload_copy(dest,dict(kind='image',file=f.name,tag='@图片1'))
    assert sha(dst)not in rr['review']
    rr['assets'][path]=dict(sha256=h,upload=sha(dst),use=use,bindings=[[x['key'],x['role']]])
    rr['allowed'].setdefault(h,[])
    if use not in rr['allowed'][h]:rr['allowed'][h].append(use)
   m=rr['assets'][path];assert m['sha256']==h and [x['key'],x['role']]in m['bindings'],path
 save(w11/'keys.json',keys);save(w11/'timeline.json',timing)
 for f,z in [(reg,rr),(ep/'filming.json',fi),(pp,p)]:
  bak=back6(w11,f);assert sha(f)==sha(bak)or read(f)==z,f
  if read(f)!=z:save(f,z)
 print('compiled',len(allj),keys,flush=True)
 for z in allj:
  assert shot_pack.run(ep,z['id'],True,True)==0,z['id']
 shots,problem=shot_pack.episode_problems(ep);assert not problem
 for x in allj:
  z=next(y for y in shots if y['id']==x['id'])
  assert not z.get('stale') and shot_pack.state(pack6(z['id']),z)=='ok'
  assert not shot_pack.run(ep,z['id'],False,True)
 print('verified',len(allj),flush=True)
if __name__=='__main__':compile11()
