from setup import *
from viewer import ask
from PIL import Image
extra=['ep1_s1_st24','ep1_s1_st25']
text24='''真人古装奇幻电影追逐打斗，山地实景，真实摄影，动作凌厉，正常速度，空气湿润。雨后金色晨光从左侧过来，苍青峡谷、陡峰、远山、千米下的江水和半山薄云。银发高髻、苍白瘦脸、深紫色宽大长袍的老妖婆乘着一股翻涌的云从后方飞速追来。先追拍她的脸和一步向前拧肩发力的动作，目光死死锁住远处目标，抬臂蓄力，紫色大袖被劲风绷紧。镜头从她肩侧跟着挥出的右袖冲出去，一片薄薄的紫黑色弯月形风刃像一把犁，滚动着把白色云海劈开一道清晰的长沟，两侧云墙向外翻卷，瞬间露出万丈深的江谷，飞散的水滴擦过镜头。末尾切回追兵，她冷冷一笑，回臂再次斜向前掷出第二道风刃，刃光照亮皱纹。全程只出现这一位银发老妖。法术有气压、水雾、碎光、反光和体积，色调克制，真实电影，避免霓虹、直射激光与游戏界面。只有风声、布料爆响和法术破空声，绝无台词、配乐、字幕、文字。'''
text25='''真人古装武侠实拍电影。保持清晰的全身全景侧拍。人站在一把飞行的剑上滑行，像脚踩一块悬空滑板。撞壁之前，双脚一前一后踩在同一根银白色长剑的宽平剑身上，红柄拖在脚后面靠画左，剑尖朝画右。双手完全空着，两个手臂展开保持平衡。起幅就拍全青年全身、靴底和整柄飞剑，侧面平视，镜头始终留出脚下空间。摄影机横向跟着他。白色布带高马尾、米色麻布短衫黑色腰带护腕黑长裤和布靴。清晨瀑布后的巨大湿岩廊，背光水雾在左，前方右边是一座湿岩壁，中间有细而深的裂缝，下方是宽阔能落人的石台。前半段略屈膝在剑上飞行，脚下长剑在离岩台两米三的高度疾飞。剑尖卡住后红柄的高度将比这个青年站在岩台上踮脚举手的指尖还高一寸。骤然剑尖扎入右侧石壁裂缝，碎石迸出，剑柄猛震，整柄剑悬空卡在岩石里。此刻他的双脚滑脱，惯性令他从剑身侧前方朝镜头这一侧跌落到下方两米多的宽大岩台，屈膝撑地。镜头留在侧方，让观众在同一画面看到他在石台上抬头看上方的剑，剑仍稳稳地扎在岩缝里，剑柄缓缓停震。整个滑行、剑入石、人落地动作连续，完全看清人和脚下剑的上下关系。真实重心，光来自左后方洞口，湿滑岩石和水汽，深青灰色的阴影，微弱日光照在剑刃上。无对白，只有自然风声、水滴、金属撞石的铮然脆响与落地声，绝无音乐、文字或字幕。'''
def prepare():
 orig=work/'primary';orig.mkdir(exist_ok=True)
 for f in [pp,bp,work/'scope.json',work/'ready.json',drama/'production_checklist.md',drama/'production_checklist.json']:
  if not (orig/f.name).exists():shutil.copy2(f,orig/f.name)
 raw=read(pp);s=raw['content']['scenes'][0]
 keys=[['bg89_云海孤峰'],['c1_李逍遥','c1B_中性正脸','bg90_玄岩深洞','p26_梦中飞剑']]
 for k,keep,act,dur in zip(extra,keys,[text24,text25],[8,9]):
  h=next(x for x in s['shots']if x['id']==k)
  h['duration']=dur;h['refs']=[r for r in h['refs']if r['key']in keep];assert len(h['refs'])==len(keep)
  h['text']='\n'.join([h['id'],f'时长：{dur}秒','比例：16:9','参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in h['refs']),act])
  assert not shot_pack.model_problems(h,'seedance2.5')
  shot_pack.build(pack(k),h)
  assert shot_pack.state(pack(k),h)=='ok'
 save(pp,raw);save(work/'pickup.json',dict(zip(extra,[text24,text25])))
 proof='你是唯一的独立冷眼观众。看两段无对白的补镜稿和对应实拍方案，判断能否剪进下面这场戏，有无主要因果或拍摄问题。上轮审查要求剑柄高过踮脚指尖、踩剑只持续到撞墙，本次已改，请独立核实。第一段希望交代追兵出招，第二段要修正主素材在进洞后突然手握剑的问题。主素材已有年轻人在回避、崖壁坍塌、进洞、落地后踮脚够剑和醒来的画面，补拍只取需要的部分。只根据稿件回答，未看成片。给出通过或不通过和必改项，用一百字以内。不要调用工具。\n'
 ask('action_review2',proof+'\n'.join((pack(k)/'prompt.txt').read_text('utf8')for k in [groups[1],extra[0],groups[2],extra[1]]),[work/'refs.jpg'])
def bind():
 au=read(work/'action_review2.json');assert '通过' in au['conclusion']and '不通过' not in au['conclusion']
 assert sha(root/au['evidence'])==au['source']
 original=read(work/'primary/scope.json');current=copy.deepcopy(original);current.update(primary=extra,based_on=sha(work/'primary/ready.json'),review_id=au['thread'])
 d=read(bp)
 needed=[work/'primary/ready.json',work/'pickup.json',work/'action_review2.json',root/au['evidence'],bp,pp,work/'refs.jpg',work/'audience.json',work/'models.json',actor/'decision.json',old/'confirmation.json',root/original['review']['path']]
 assert sha(root/original['review']['path'])==original['review']['sha256']
 assert not shot_take.filming_checks(ep,extra)
 for k in extra:
  h=next(h for h in s1list['shots']if h['id']==k)
  p=pack(k);m=read(p/'manifest.json')
  assert shot_pack.state(p,h)=='ok' and (p/'prompt.txt').read_text(encoding='utf8').strip()in read(root/au['evidence'])['question']
  assert not guard.inspect_pack(root,ep,p,m)
  needed.extend([p/'prompt.txt',p/'manifest.json'])
  for ref in m['refs']:
   f=p/ref['upload'];needed.extend([root/ref['src'],f]);assert ref['kind']=='image'
   with Image.open(f)as im:im.verify()
  current['packs'][k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),duration=h['duration'],uploads=[sha(p/r['upload'])for r in m['refs']])
  for x in d['scenes'][0]['shots']:
   for g in x['generationPacks']:
    if g['key']==k:g['images']=[dict(path=rel(p/r['upload']),tag=r['tag'],name=r['key'].split('_',1)[-1],role=r['role'],mtime=(p/r['upload']).stat().st_mtime_ns//1000000)for r in m['refs']]
 compact(bp,d)
 save(work/'scope.json',current)
 c=ProductionChecklist()
 scope=work/'scope.json';core=work/'primary/ready.json';aufile=work/'action_review2.json'
 c.bind(drama,list(dict.fromkeys(rel(f)for f in [scope,*needed])))
 for key,reason,by,proof in [
 ('vision','保留追击的气势与够不到剑的笑点。','Codex',core),
 ('story','追击出招与跌落的补镜。仅限 S1，其他不动。','Codex',pp),
 ('dialogue','两条都是无对白的动作，无新台词。','Codex',scope),
 ('audience','独立观众审核本轮补镜与主镜前后关系，结论见审查。','Codex 独立观众 '+au['thread'],aufile),
 ('truth','游戏梦境改编。两段法术、卡剑位置和动作按原方案。','Codex',core),
 ('filming','补足追兵甩袖和飞剑在双脚下的侧面全景。','Codex',bp),
 ('assets','B 版定妆，核对图片、上传内容、净景和长剑，未附表情照或故事板。','Codex',work/'refs.jpg'),
 ('audio','沿用第一场已听审对白，两段补拍只有动作与环境声。','用户已听审，Codex 核对',old/'confirmation.json'),
 ('release','原授权和本轮要求补强追击、重拍第一场。只拍两段动作补镜。','用户授权，Codex 核对',scope)]:
  c.complete(drama,key,[rel(proof),rel(work/'pickup.json')],by,reason)
 c.gate(ep);shutil.copy2(drama/'production_checklist.json',work/'pickup_ready.json')
 print(stamp(),'pickup ready',flush=True)
if __name__=='__main__':
 if 'prepare'in sys.argv:prepare()
 if 'bind'in sys.argv:bind()

