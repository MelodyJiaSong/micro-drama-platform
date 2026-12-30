from axisplan import *
from tools.production_checklist import ProductionChecklist
import shoot
from tools import reference_use
def approve():
 saved=read(aa/'proposal.json');msg=read(aa/'question.json');rc=read(aa/'blocking.json')
 check=root/rc['evidence'];details=read(check)
 assert msg['grant']==grant and msg['sha']==sha(aa/'proposal.json') and sha(check)==rc['source']and msg['text']==details['question'] and rc['conclusion'].startswith('通过')
 assert all(sha(root/f)==h for f,h in details['refs'].items())
 assert not shot_take.filming_checks(ep,scopekeys)
 assert next(z for z in read(aa/'models.json')['models']if z['id']=='jimeng_video')['available']
 assert shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final')=='720p'
 confirmation=old/'confirmation.json';pr=read(confirmation)
 assert sha(root/pr['review']['path'])==pr['review']['sha256']
 source=read(pp);base=sha(pp)
 orig=aa/'before';orig.mkdir(exist_ok=True)
 for f in [pp,drama/'production_checklist.json',drama/'production_checklist.md']:
  if not (orig/f.name).exists():shutil.copy2(f,orig/f.name)
 for s in source['content']['scenes'][1:]:
  for j in s['groups']:
   k=j['id']
   if k not in scopekeys:continue
   data=saved[k];assert j in (data['old'],data['goal'])
   assert line(j['text'])==line(data['goal']['text'])
   assert data['proposed']in msg['text']
   assert not shot_pack.model_problems(data['goal'],'seedance2.5')
   j.update(data['goal'])
 assert base==sha(pp)
 if source!=read(pp):save(pp,source)
 bound=[ep/'story.json',ep/'filming.json',pp,bp,reg,aa/'proposal.json',aa/'assets.jpg',aa/'question.json',aa/'blocking.json',check,aa/'models.json',src01/'audio_preview.json',root/page(src01)['audio'],confirmation,root/pr['review']['path']]
 packs={}
 for k in scopekeys:
  subprocess.run([sys.executable,'tools/shot_pack.py','sync',str(ep),k],cwd=root,check=True)
  p=live(k);j=jobs()[k];m=read(p/'manifest.json')
  assert shot_pack.state(p,j)=='ok' and (p/'prompt.txt').read_text('utf-8-sig').strip()==saved[k]['proposed'].strip()
  assert not reference_use.inspect_pack(root,ep,p,m)
  for r in m['refs']:
   assert sha(root/r['src'])==sha(p/r['file'])==r['sha256'] and r['sha256']not in read(reg)['review']
   if r['kind']=='audio':assert r['sha256']==pr['voice_samples'][r['key'][1]]['sha256']
   if r['key'].startswith('c1B_'):assert r['src'].endswith('eye_review/X48B.png')
  bound.extend([p/'prompt.txt',p/'manifest.json']+[p/r['upload']for r in m['refs']]+[root/r['src']for r in m['refs']])
  packs[k]=dict(manifest=sha(p/'manifest.json'),prompt=m['prompt_sha256'],uploads=[sha(p/r['upload'])for r in m['refs']],duration=j['duration'])
 assert not shot_take.filming_checks(ep,scopekeys)
 save(aa/'scope.json',dict(authorization=grant,primary=scopekeys,settings=pr['render_options'],packs=packs,source=pr['media_source'],only='客栈局部恢复原生构图，保留定稿对白；每段仅一条。',previous_review=pr['review'],voice=pr['voice_samples']))
 rcpt=[aa/'blocking.json',check,aa/'question.json',aa/'assets.jpg']
 c=ProductionChecklist();c.bind(drama,list(dict.fromkeys(rel(f)for f in bound+[aa/'scope.json'])))
 def mark(k,n,files,by='Codex · 客栈接戏'):
  c.complete(drama,k,[rel(f)for f in files],by,n)
 mark('vision','把掌柜对逍遥的催促、逍遥嘴硬心软和最终的蹲身放回观众视野。',[drama/'README.md',aa/'question.json'])
 mark('story','迎客交差、讨酒被拒、提壶心软。分集事件和因果未动。',[ep/'story.json',*rcpt])
 mark('dialogue','与原拍摄稿逐行比对，说话对象和对白不变。',[aa/'proposal.json',src01/'audio_preview.json',*rcpt])
 mark('audience','独立观众核对本次拍摄稿及实际参考资产缩图，结合上次整集审稿。',rcpt,'独立 Codex '+rc['thread'])
 mark('truth','沿用客栈设定与人物关系，检查店巾形态、白瓷壶、门槛及葫芦归属。',[aa/'scope.json',*rcpt])
 mark('filming','两人站坐高低先交代清楚，再切回头视线。跟拍蹲下，接左方递酒。',[ep/'filming.json',*rcpt])
 mark('assets','与实传包逐一核对图声，无分镜与成片帧作参考。',[aa/'scope.json',aa/'assets.jpg',confirmation])
 mark('audio','沿用 EP01 已听审音轨和已拍对白。各组采用已核验声样。',[confirmation,root/pr['review']['path'],src01/'audio_preview.json'],'用户已听审，沿用')
 mark('release','用户明确质量优先，裁切损失清晰度、人物空间和动作时可补拍。限 scope 中所列各组，本轮各一次。',[aa/'scope.json',confirmation,*rcpt],'用户授权，Codex 核对')
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',aa/'ready.json')
if __name__=='__main__':
 if not (aa/'ready.json').exists():approve()
 assert sha(aa/'ready.json')==sha(drama/'production_checklist.json')
 shoot.work=aa;shoot.groups=scopekeys;shoot.pack=live;shoot.auth=grant;shoot.scope=read(aa/'scope.json')
 for k in scopekeys:
  if not shoot.ledger(k).exists():shoot.guard(k)
 print('all checks ready',flush=True)
 if 'submit'in sys.argv:shoot.main(scopekeys)
