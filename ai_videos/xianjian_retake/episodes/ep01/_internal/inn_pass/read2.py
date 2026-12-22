from innbase import *
from viewer import ask
keys=[i['id']for i in sc2['groups']]
tag='inn02_corridor_v2'
def review():
 return '本次作为唯一独立观众，只审第二场准备的五条拍摄稿和声音文字、素材。第一场末尾伙计把店巾搭上肩。愿望是看到他讨好三名客人的机灵与市井生活，楼上赏钱的得意和楼下受命赶走醉汉的反差，后面自然接到和醉汉交涉。第一张图是审看用旧走位分镜，个别白巾与脸已过时，不能用于生成。第二张是实际上传物品和人物，其中青年按 X48 B 新定妆，白巾按文稿。图中不含声音。判定新拍摄稿是否有必须修复的情节、动作和连续性矛盾。仅评价这五镜能否开拍，明确判定通过或不通过，若没有必改项写无必改。250字内。不要调用工具。\n'+'\n'.join((p2(k)/'prompt.txt').read_text('utf8')for k in keys)
if __name__=='__main__':
 refs=[];allc=[]
 for j in sc2['groups']:
  p=p2(j['id']);ma=read(p/'manifest.json');q=(p/'prompt.txt').read_text('utf8')
  assert not reference_use.inspect_pack(root,ep,p,ma)
  assert q.strip()==shot_pack.filled(j['text'],j['refs']).strip()
  allc += [i.split('）：')[-1] for i in q.splitlines() if '）：'in i and not i.startswith('声音')]
  for a in ma['refs']:
   f=p/a['upload']
   if a['kind']=='image'and not any(sha(f)==sha(v)for v in refs):refs.append(f)
 cues=page(src2)['cues'];assert [a['text']for a in cues]==allc,(allc,[a['text']for a in cues])
 grid(refs,'finalrefs',282,166,4)
 save(d/'dispatch.json',dict(at=stamp(),message=auth,groups=keys,packs={k:sha(p2(k)/'manifest.json') for k in keys},review=rel(src2),scope='仅第二场，已修订李逍遥 X48 B、白巾、红绳与葫芦，沿用核准对白。'))
 ask(tag,review(),[d/'prev.jpg',d/'finalrefs.jpg'])

