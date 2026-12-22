from b_next import *
cmds=read(dest/'candidate.json');s=cmds['content']['scenes'][0]
board=baseline(bp)
intro=board['scenes'][0]
policy=baseline(reg);fd=baseline(filming); fs=fd['content']['scenes'][0]
hosts=[(work/'retake_B'/'before'/p.name,p) for p in files]
def setup_next():
 changes={25:('绕柱避石',cave+reach,angle,'双脚始终分前后贴实剑身，剑尖卡入裂缝后才脱离。石柱隔断视线，出口在弯后。'),14:('惦记的饭','他把袖口送回她手里，拿回家吃饭的事逗她。看她终于松一口气，才牵起嘴角，眼里仍留着担心。','先看她的反应，再回到他松下来的眉眼。','两人仍在原位，婶婶轻拈着袖角。')}
 changes.update({n:(label,act,cam,room)for n,(label,act,cam)in bed.items()})
 intro['purpose']=fs['purpose']='他连躲两险，最后为了避开落石才把剑卡在岩壁。梦里拿不到剑，醒来还惦记着修好家里的床。'
 hdr={hnum(j):j for j in s['shots']}
 for data in (fs,intro):
  shots={hnum(i):i for i in data['shots']}
  shots[5]['dialogue']=shots[4]['dialogue']
  shots[4]['dialogue']=[] if data is intro else ''
  for n,(label,act,cam,where) in changes.items():
   h=shots[n];h.update(point=label,action=act,beats=act,blocking=where,camera=cam)
   if data is intro:h.update(adaptation=label,handleDuration=hdr[n]['duration'])
  shots[23].update(blocking=boots)
  shots[24].update(blocking='落石封住上方去路，水幕后仍有一道可穿的亮口。'+boots)
 for b,a in zip(intro['shots'],fs['shots'],strict=True):
  assert b['id']==a['id']
  if hnum(a) in [1,23,24]:
   for col in ('action','point','blocking','duration','lighting','camera','beats','background','props'):a[col]=b[col]
  if hnum(a) in changes:a['duration']=b['duration']
 assert fd['approved_revision'] is None and cmds['approved_revision'] is None
 s['source']=shot_pack.scene_revision(fs,fd['source_revision'])
 cmds['source_revision']=shot_pack.fingerprint({'content':fd['content'],'source_revision':fd['source_revision']})
 proxy=dest/'identity';proxy.mkdir(exist_ok=True);(proxy/'upload').mkdir(exist_ok=True)
 shutil.copyfile(look,proxy/'X48B.png')
 rendition=sha(proxy/shot_pack.upload_copy(proxy,dict(file='X48B.png',kind='image',tag='@图片2')))
 assert not {sha(look),rendition}.intersection(policy['review'])
 policy['allowed'][sha(look)]=['identity']
 policy['assets'][rel(look)]=dict(sha256=sha(look),upload=rendition,use='identity',bindings=[[key,'人物定妆']])
 save(dest/'board.json',board)
 for original,current in hosts:assert sha(original)==sha(current),current
 save(reg,policy);save(filming,fd);save(pp,cmds)
 print('updated draft')
if __name__=='__main__':setup_next()
