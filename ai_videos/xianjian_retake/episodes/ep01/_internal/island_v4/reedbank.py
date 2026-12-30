from scout import *
W=I/'island_release'
for p in [E/'previews'/k/'preview.json'for k in ['first_meeting_zl75','ep03_island_full']]:
 q=rd(p)
 assert '我姥姥，她最讨厌' in str(q)
 for x in q['items']:
  if x['chapter']in ('s38','s39'):
   for k,t in x.items():
    if isinstance(t,str):
     for a,b in [('只问一句。问完就还。','先把衣裳放好，再问她。'),('拿人家的东西求人，真糊涂。','糟了，她一定是误会了。'),('一时情急，取走蓝衣','风掀蓝衫，他伸手接稳'),('捧着衣裳，开口求药','还了外衫，开口求药'),('逍遥把衣裳放回树桩','衣裳已在树桩上')]:t=t.replace(a,b)
     x[k]=t
 tmp=p.with_suffix('.new');wr(tmp,q);tmp.replace(p)
if not (W/'round4').exists():shutil.copytree(W/'stage',W/'round4')
f=I/'reedcompile.py';s=f.read_text('utf8').replace("sha(W/'round3'/f.name))","sha(W/'round3'/f.name),sha(W/'round4'/f.name))");f.write_text(s,'utf8')
f=I/'reedtail.py';s=f.read_text('utf8')
for a,b in [
('停下来四顾，低声读出地名','见路旁旧石碑有古刻，视线沿行款移过，低声读出地名。只取碑侧的刻痕，正面不入镜'),
('他先抬手张口想喊住她求丹，一阵风声盖住声音，还未成句。','他先抬手想示意，欲言又止，双唇紧闭。'),
('原要放回，又想借这机会问药，迟疑一瞬。','他急着把衣物送回原位。'),
('左侧青年背对水边，一边把蓝色白花纹外衫往树桩送，一边急急求药。她拒绝时，衣服已经放回，他窘迫低头，手从树桩撤开，从未用衣物交换。','在姑娘质问时切回树桩，青年已把蓝衫放回白花簪旁，空手撤开。她问完，他才背对泉水拱手开口求药。她拒绝，切他窘迫低头。'),
('她先望见树桩上只剩发簪。|灵儿向左质问。|他背对她求药。|她护着师父的遗物，拒绝。|蓝衫已放回，他羞愧地撤开手。','她先望见树桩上只剩发簪。|灵儿质问，蓝衫已被他放回原处。|还好外衫，他空手拱手求药。|她护着师父的遗物，拒绝。|蓝衫与发簪都留在桩上，他窘迫地低头。'),
('身后极近的两响','身后同一方向极近的一束双闪两响，动作保持连续')]:
 assert a in s,a
 s=s.replace(a,b)
f.write_text(s,'utf8')
