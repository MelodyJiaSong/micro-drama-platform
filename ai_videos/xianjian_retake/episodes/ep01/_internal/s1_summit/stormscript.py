from stormsound import *
base=folder/'before'
take={'stop':folder/'stopB.png','reply':folder/'replyB.png','emerge':folder/'emerge.png','strike':folder/'strike.png'}
ref=dict(key='c40_罗刹鬼婆',path=rel(ghost),role='罗刹鬼婆定妆',kind='image')
villain='云先向两侧裂开。贴云逆拍，罗刹鬼婆突然冲到近前。银发高髻，黑色双角贴向脑后，灰白双颊爬满细裂纹。她几乎不眨眼，浅金竖瞳锁住前方，唇间露出两颗短牙。'
first='她右袖横扫，袖口绷紧的一瞬，极薄的紫黑风刃已经贴着云顶掠出。'
second='她根本没看第一击的去处，目光已经越过他。切山谷侧全景，她抬腕一带，紫袖卷起第二道风刃，'
ang='机位留在床尾这一侧。双人中景看清抬铲的手腕与完整的铲柄，再从婶婶肩后看他回话。脸朝镜头偏右约三十度，能看见两只眼睛。'
gesture='他手刚摸到空腰带，婶婶右手的锅铲已经横在两人之间。他上身微微一仰，睁大眼看铲面，脱口一声“哎”。她把铲子放回右腿旁。他抬眼看她，嘴角先翘起来，露出一点酒窝，笑着讨那次拔剑的机会。'
place='他在画左床边，婶婶在画右过道，铲子始终离脸至少半臂。木剑斜靠床头矮柜，没人去拿。'
dodge='迎风掠过山肩，脚下露出千米江谷。他刚一笑，身后陡然一声尖啸。'+villain+first+'他双足压剑侧倾，风刃擦过后靴，把脚下的云海剖开。他扭头找追兵。'+second+'越过他削断前方瀑布上方的岩檐。乱石堵住前路，水帘下还有一道缝。他压低剑尖，贴崖钻进洞口。'
def source(f):return read(base/f.name)
def snapshot_storm():
 base.mkdir(exist_ok=True)
 for f in (bp,pp,filming,cc,nav,reg):
  if not (base/f.name).exists():shutil.copyfile(f,base/f.name)
def match(s,old,new):
 assert s.count(old)==1,old
 return s.replace(old,new)
def shot_details(sc):
 for h in sc['shots']:
  k=h['id']
  if k=='st16':h.update(point='锅铲抢了先',action=gesture,beats=gesture,camera=ang,blocking=place)
  if k=='st24':
   h.update(point='两击封路',action=dodge,beats=dodge,camera='从松梢拉出大远景。迎面看清鬼婆的眼睛，贴剑看第一击擦过，再用侧全景交代第二击、落石和水帘下的出口。',cast=['c1','c40'])
  if k in ('st16','st24') and 'adaptation' in h:h['adaptation']=h['point']
def alter(j):
 k=j['id'].split('_')[-1];t=j['text']
 if k in ('g2','st24'):
  refs=j['refs']
  assert all(r['kind']=='image'for r in refs)
  refs.append(dict(ref))
  lines=t.splitlines()
  lines[3]='参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)
  t='\n'.join(lines)
  if k=='g2':
   t=match(t,'反向长焦中景揭开追兵，一名瘦削的银发高髻紫衣老妖婆破云追来，右边大袖横甩，甩出一弯极薄的暗紫风刃，镜头跟刃而去。',villain+first+'镜头跟刃而去。')
   t=match(t,'回看妖婆紧逼，再次向前挥袖，第二击越过他，',second+'越过他，')
  else:
   t='\n'.join(lines[:4])+'\n真人古装奇幻电影，真实山地，雨后左侧金色晨光，苍青峡谷，半山薄云。自左向右追击，全程只出现这一位紫袍鬼婆，定妆照只管外貌。'+villain+first+'镜头贴着云顶追出去，云海被犁开一道长沟，水雾向两边翻卷，谷底一线江流露出来。切回她，双眼不再追随第一道刃光，径直看向更远处。切到山谷侧全景，她抬腕一带，第二道风刃从右袖飞出，削断右侧瀑布上方的岩檐。山石腾空，水沫被掀起，树梢成片伏倒。只在击中时有一线紫光。保留袖口爆响、裂石声和远处回音。无对白、配乐、字幕、文字或水印。'
 if k=='st16':
  t=match(t,'侧拍举铲与缩颈，铲尖留在画面里。',ang)
  t=match(t,'他向床沿退，婶婶从通道侧经过。锅铲始终与脸留有距离。',place)
  t=match(t,'铲子沿弧线抬起，停在他面前。他没能拔剑，反倒缩了脖子。',gesture.replace('脱口一声“哎”','脱口惊呼'))
 if k=='g7':
  t=match(t,'中景看全手腕和铲柄。他缩脖子，没拔成，笑着抗议。她把铲放回右腿旁，终于笑起来。','双人中景看全手腕和铲柄。他上身微微一仰，睁大眼看铲面，脱口惊呼。她放下铲子，垂在右腿旁。切到她肩后的近景，他抬眼看她，面朝镜头偏右约三十度，两只眼睛都看得清。他嘴角一翘，露出一点酒窝，笑着讨那次拔剑的机会。她终于被逗笑了。')
 j['text']=t
 assert not shot_pack.model_problems(j,'seedance2.5')
def prepare_edit():
 snapshot_storm()
 fd=source(filming);prompt=source(pp)
 fs=fd['content']['scenes'][0];s=prompt['content']['scenes'][0]
 shot_details(fs)
 for j in s['shots']+s['groups']:alter(j)
 s['source']=shot_pack.scene_revision(fs,fd['source_revision'])
 prompt['source_revision']=shot_pack.fingerprint({'content':fd['content'],'source_revision':fd['source_revision']})
 proxy=folder/'identity';(proxy/'upload').mkdir(parents=True,exist_ok=True)
 shutil.copyfile(ghost,proxy/'night.png')
 uploaded=sha(proxy/shot_pack.upload_copy(proxy,dict(file='night.png',kind='image',tag='@图片1')))
 policy=source(reg);policy['allowed'][sha(ghost)]=['identity']
 policy['assets'][rel(ghost)]=dict(sha256=sha(ghost),upload=uploaded,use='identity',bindings=[[ref['key'],ref['role']]])
 for f in list(take.values())+[folder/'stop.png',folder/'reply.png']:
  if f.is_file():
   assert sha(f)not in policy['allowed']
   policy['review'][sha(f)]=rel(f)
 for f,d in [(reg,policy),(filming,fd),(pp,prompt)]:
  assert sha(f)==sha(base/f.name)or read(f)==d
  if read(f)!=d:save(f,d)
 print('new scope',[(j['id'],len(j['refs'])) for j in s['shots']+s['groups'] if j['id'].split('_')[-1]in ('g2','st24','g7','st16')])
if __name__=='__main__':prepare_edit()

