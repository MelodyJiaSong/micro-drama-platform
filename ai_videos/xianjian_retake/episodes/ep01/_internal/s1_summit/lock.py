from common_s import *
from PIL import Image
from setup import back
ss=ep/'previews/ep01_blocking_v3_s1/audio_preview.json'
prior=old/'confirmation.json';pr=read(prior)
assert sha(root/pr['review']['path'])==pr['review']['sha256']
assert '无影响拍摄的必改项'in read(work/'audience.json')['conclusion']
assert sha(root/read(work/'audience.json')['evidence'])==read(work/'audience.json')['source']
a=Path(root/pr['review']['path']).parent/'_internal/zh.srt';b=(root/read(prev/'audio_preview.json')['audio']).parent/'zh.srt'
assert sha(a)==sha(b)and len(read(ss)['cues'])==38
assert shot_take.stage_resolution({},'final')=='720p' and not shot_take.filming_checks(ep,groups)
assert len(read(work/'plan.json')['shots'])==len(groups)==8
asset=next(drama.glob('2_*/characters/c1_*/_internal/recast_X48/B_selected'))
record=read(asset/'decision.json')
assert record['choice']=='X48 B'
board=ep/'storyboard/storyboard.json';d=read(back(board))
assert read(board)['scenes'][1:]==d['scenes'][1:]
records={};bound=[prior,a,b,ss,board,ep/'prompts.json',ep/'filming.json',work/'audience.json',work/'models.json',work/'plan.json',root/pr['review']['path'],asset/'decision.json',work/'refs.jpg',root/read(prev/'audio_preview.json')['audio']]
for job in s1list['groups']+s1list['shots']:
 k=job['id'];p=pack(k);m=read(p/'manifest.json');text=(p/'prompt.txt').read_text(encoding='utf8')
 duration=int(text.splitlines()[1][3:-1])
 assert shot_pack.state(p,job)=='ok'and text.strip()==shot_pack.filled(job['text'],job['refs']).strip()
 assert 4<=duration<=30 and '比例：16:9'in text
 rec=[p/'prompt.txt',p/'manifest.json']
 for r in m['refs']:
  f=p/r['upload'];assert '/2_世界观人设/' in r['src'] and sha(root/r['src'])==sha(p/r['file'])==r['sha256']
  if r['kind']=='audio':assert pr['voice_samples'][r['key'][1]]['sha256']==r['sha256']
  if r['kind']=='image':
   with Image.open(f)as im:im.verify()
   if r['key'].startswith('c1_'):assert r['sha256']==record['sheet']
   if r['key']=='c1B_中性正脸':assert r['sha256']==record['identity']
  rec+=[root/r['src'],f]
 if k in groups:
  proof=read(root/read(work/'audience.json')['evidence'])['question']
  assert text.strip()in proof
  bound+=rec
 records[k]=dict(prompt=m['prompt_sha256'],manifest=sha(p/'manifest.json'),duration=duration,uploads=[sha(p/r['upload']) for r in m['refs']])
for h in d['scenes'][0]['shots']:
 n=int(h['id'][2:])
 for g in h['generationPacks']:
  q=pack(g['key']);m=read(q/'manifest.json');g['images']=[dict(path=rel(q/r['upload']),tag=r['tag'],name=r['key'].split('_',1)[-1],role=r['role'],mtime=(q/r['upload']).stat().st_mtime_ns//1000000)for r in m['refs']if r['kind']=='image']
 change={24:'逍遥踏剑穿云。银发老妪从左后方甩袖，紫光击碎山脊封死上方的路，他只好钻入右下方的洞口。',25:'剑尖撞进岩缝，红柄一震。两脚向前滑脱，他跌在岩台上，仰头伸手够剑，紫袖压下，切回被面抓空。',6:'他按床沿，木楔松出来一点，余光瞥向地上的木屑。',7:'他扶床起身站稳。她瞥了一眼柜旁的木剑，地上还留着木屑。',8:'婶婶左手掸去他右肩木屑，给他理好领子。',15:'她松手，他退半步摸向空腰带。她看穿了他的心思，右手的锅铲刚好抬起。'}
 change.update({1:'崖侧松林。人已经在跑，后方银剑掠过松针。',23:'靴底踏稳，飞剑带人冲出崖边，松枝划过镜头。',24:'峡谷展开。老妖从身后甩袖，第一击险擦过剑尾劈开云雾。第二击炸开瀑布上方的岩檐，逍遥屈膝压低剑尖，抢进水幕后的洞口。',25:'瀑布后是急弯。剑尖扎在斜缝中，人向前滑脱跌在岩台上。手指差一寸够不到红柄，紫袖遮光，接清晨攥被角的手。'})
 if n in [1,23,24,25]:
  h.update(point={1:'剑追上脚步',23:'一跃踏实',24:'两击封路',25:'剑停人未停'}[n],camera={1:'贴地侧跟，不停下来等剑。',23:'全身一跃，落脚就越过崖线。',24:'从松梢冲到远景，再回切老妖、侧避和洞口全景。',25:'侧全景保持人剑同框，切指尖，再借衣袖遮挡转回卧房。'}[n],lighting='雨后浅金日光从左侧照入，背阴青灰，入洞后天光从背后收窄。',duration={1:1.5,23:5.5,24:24,25:15}[n])
  h['blocking']='松树在左，瀑布和洞口在右，第二击落在岩檐，洞口在落石下方。' if n==24 else ('飞剑向画右，裂隙卡住剑尖，红柄朝左伸出，岩台在剑下。' if n==25 else '向右跑动，剑从左后追到脚下。')
 if n in change:h['action']=h['beats']=change[n]

 if 2<=n<=18:h['blocking']='逍遥在画左，婶婶在画右，右手只拿锅铲，左手掸肩。木剑留在床头柜旁。'
 if n==7:h['camera']='双人中景完整看他站起，顺婶婶视线切木剑和木屑。'
temp=work/'board.tmp';temp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8',newline='\n')
assert temp.stat().st_size<1000000
temp.replace(board)
scope=work/'scope.json'
save(scope,dict(authorization=auth,primary=groups,packs=records,settings=pr['render_options'],source=pr['media_source'],review=pr['review'],subtitles=sha(a),face=record,voice=pr['voice_samples'],only='只拍 S1，成片仅供本机审看，保留旧片和其他场次。'))
c=ProductionChecklist()
if c.load(drama)['inputs'].get(rel(scope))!=sha(scope):c.bind(drama,list(dict.fromkeys([rel(scope)]+[rel(f)for f in bound])))
def mark(key,note,evidence,by='Codex · S1 X48 核对'):
 if c.load(drama)['items'][key]['status']=='pending':c.complete(drama,key,[rel(f)for f in evidence],by,note)
 print(stamp(),key,flush=True)
plan=work/'plan.json';aud=work/'audience.json'
mark('vision','用拔不出剑的梦和修床的动作，拍出这个想出门又舍不得家的年轻人。',[drama/'README.md',plan])
mark('story','只拍第一场。封路入洞，卡剑跌下，唤醒，卧房斗嘴，拿家常饭哄婶婶，修床带巾离开。',[plan,board])
mark('dialogue','原对白与已听版本一致。保留梦话原句，动作留足后期剪接余量。',[a,b,ss,plan])
mark('audience','独立观众看过八段拍摄稿和实际造型、道具、场景缩图，故事通过，无必改。建议与回复原文见证据。',[aud,root/read(aud)['evidence']],'独立 Codex '+read(aud)['thread'])
mark('truth','游戏来源保留，修床与紫袖封路属剧版补叙，崖侧双击属于本次改编。木剑和梦剑分开，锅铲由婶婶持有。',[origin/'continuity_audit.json',plan,ss])
mark('filming','八段主表演，快速起飞、两次法术、险峰瀑布，镜头跟着动作走。连续踏剑、卡剑、人滑落、扶床到站稳都交代接触与重心。',[plan,board,scope])
mark('assets','X48 B 三视图与中性肖像指纹、S33、李大娘 L4 及原逍遥声样已核。未上传故事板，原授权仅限内部。',[scope,prior,asset/'decision.json',work/'refs.jpg'])
mark('audio','已核对整集听审回执与影片指纹，整集字幕相同，第一场对白和声音参考均沿用。',[prior,root/pr['review']['path'],a,b,scope],'用户既有整集听审，Codex 核对')
mark('release','用户确认李逍遥 B、赵灵儿 A 后明确要求重拍第一场并剪辑，沿用 Seedance 2.5 720p 16:9，只拍本场八段和必要补镜。',[scope,prior,aud],'用户授权，Codex 核对')
c.gate(ep);shutil.copy2(drama/'production_checklist.json',work/'ready.json')
print(stamp(),'ready',flush=True)

