from airdraft import *
def align():
 fs=rd(FI);p=rd(PR);h={t:sha(t)for t in [FI,PR]}
 def patch(k,a,b):
  for s in sc(fs,k)['shots']:
   for key in ['point','action','beats','blocking']:s[key]=s[key].replace(a,b)
  for s in sc(p,k)['shots']+sc(p,k)['groups']:s['text']=s['text'].replace(a,b)
 sc(fs,33)['purpose']='叶妖先卷起旋风，再趁他失去平衡甩出双藤。逍遥吃过硬挡的亏，终于看准反击时机。'
 sc(fs,38)['purpose']='石径被封，逍遥循水声来到桃花泉。察觉有人沐浴，他赶忙背过身，接住被风掀起的外衫。'
 sc(fs,39)['purpose']='他把外衫放回花簪旁，空手求丹。灵儿让他退远，趁他背对泉水取衣离开。'
 patch(38,'他赶紧把衣物放回。始终背向水面。','他伸手把外衫送回树桩，衣角还在手里。始终背向水面。')
 patch(39,'树桩只剩白花簪，青年正把接住的外衫往回送。','近景，蓝衫落回树桩，青年松手，白花簪始终没动。')
 patch(39,'在姑娘质问时切回树桩，青年已把蓝衫放回白花簪旁，空手撤开。','她看清他已经空手，仍很警惕。')
 patch(39,'衣裳怎么不见了','衣物放回原处')
 patch(39,'她先望见树桩上只剩发簪。','蓝衫落回白花簪旁，青年松开衣角，双手退出画面。')
 patch(39,'还好外衫，他空手拱手求药。','他背向泉水，空手作揖，恳求她赐药。')
 patch(43,'两根高耸白柱夹着一线远海','两座高耸的石峰夹着一线远海')
 for k in [33,38,39,43]:
  sc(p,k)['source']=sp.scene_revision(sc(fs,k),fs['source_revision'])
 for file,data in [(PR,p),(FI,fs)]:
  tmp=file.with_suffix('.aircontinuity');wr(tmp,data);assert h[file]==sha(file);tmp.replace(file)
if __name__=='__main__':
 align()
 storyboard()

