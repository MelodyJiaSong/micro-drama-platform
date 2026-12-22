from river11 import *
run11=rd/'r15';cut11=read(rd/'mix14/edit.json')
g=promptmap();images={};texts=[];packs={};keys=read(run11/'keys.json')
for k in keys:
 j=g[k];p=pack6(k);m=read(p/'manifest.json')
 assert shot_pack.state(p,j)=='ok'and not shot_pack.model_problems(j,'seedance2.5'),k
 r=reference_use.inspect_pack(root,ep,p,m);assert not r,(k,r)
 packs[k]=sha(p/'manifest.json')
 for x in m['refs']:
  if x['kind']=='image':images.setdefault(sha(p/x['upload']),(x['key'].split('_')[0],p/x['upload']))
 texts.append((p/'prompt.txt').read_text('utf8'))
word='\n'.join('%.2f %s %s'%(x['a'],x['speaker'],x['text'])for x in cut11['cues']if x['a']<cut11['split']/24)
brief='你是本轮唯一独立观众。上一集末婶婶叫逍遥去灶间。下面是第2集已有正片的前半对白和收尾新镜头完整拍摄稿及参考缩图。最后另接已在拍摄的无对白镜头，少年奔进客栈。只据所给图文，能否看懂、会不会愿意往下看？尤审码头问虾、插话动机、人物视线、从河岸回街上的过渡和报急。区分确证的必改项和未证实的风险。用通过或不通过开头，给依据，限300字。不调用工具，不读写文件，不声称听过音频或看过视频。\n'+word+'\n'+'\n'.join(texts)
h=hashlib.sha256(brief.encode()).hexdigest()[:12];pics=panel(list(images.values()),run11/('qc_'+h+'_'),275,175,4,20)
tag='ep02_river_tail_'+h;ask(tag,brief,pics);r=read(work/(tag+'.json'));assert sha(root/r['evidence'])==r['source']
save(run11/'cold.json',dict(packs=packs,report=r,brief=h,images=[rel(f)for f in pics]))
