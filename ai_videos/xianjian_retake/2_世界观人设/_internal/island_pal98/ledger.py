"""分项进度投影。只读正式图册和审查原件，绝不签发或改变审核记录。"""
from stock import *
from datetime import datetime
from urllib.parse import urlencode
import hashlib,sys,re
def loadfile(p,otherwise=None):return json.loads(p.read_text('utf-8-sig'))if p.is_file()else otherwise
def short(k):return k if len(k)<27 else k[:14]+'…'+k[-7:]
def url(k,params):return 'http://127.0.0.1:8766/drama?'+urlencode(dict(drama='ai_videos/xianjian_retake',deck=k,**params))
def versions():return loadfile(root/'deliveries.json',{})
dims='原著还原度 空间结构与尺度 家具和道具 材质与光影 电影美术质量 基础拍摄可用性 环境资产完整性 页面及工程可用性'.split()
criteria=['实机两路与地标、方位一致，分开观察和推断','连通、尺寸、层级、人体比例与通行净空','数量、位置、朝向、状态和使用余量','对照同机位反射、纹理、曝光和明暗','多角度构图、生活细节、纵深及近景','替身站转、通行、可达、遮挡及广中近反打实测','正式模型、五向、状态、版本与交接完整','管理页实开、五向放大、实例下载、工程与依赖可用']
weights=[20,20,10,15,15,10,5,5]
states=['待审','证据不足','未通过','通过']
order=['shuiyue','shuiyue_after','shuiyue_cut','shuiyue_wedding','lotus','island','island_robe','maze','maze_six','maze_open','mercy','tomb','tomb_after']
def rel(f):return Path(f).resolve().relative_to(root).as_posix()
def table(head,body):
 return ['|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|']+['|'+'|'.join(str(i).replace('|','／').replace('\n',' ')for i in r)+'|'for r in body]
def ratio(n,d):return f'{n}/{d}（{100*n/d:.2f}%）'if d else '0/0（尚无样本）'
def sites():
 nodes=loadfile(drama/ar.SPACES)['nodes']
 for inst in order:
  home=official(inst)
  out=OrderedDict()
  for c in members(inst):
   e=reg['environments'][c];a=e['area']
   space=next(k for k,v in nodes.items()if v.get('area')==a and v.get('site')==home)
   out.setdefault(space,[]).append(c)
  for space,cards in out.items():yield inst,space,nodes[space]['title'],cards
def digest(p):
 with Path(p).open('rb')as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def check(f):return f['sha256']==digest(Path(f['path']))
def excerpt(value):
 # 只处理给读者的投影，审查人原文、链接、文件摘要保存在原始签署中。
 text=str(value)
 text=re.sub(r'!?\[([^\]\n]*)\]\([^\n)]+\)',r'\1',text)
 return re.sub(r'(?i)(?:https?://|www\.)[a-z0-9_/.?%~:&=+,#@!\-]+','该页实测地址（见对应资产入口）',text)
def verify_targets(content):
 import walk_nav
 expected={v['url']for v in walk_nav.catalog().values()}|{'http://127.0.0.1:8766/xianjian-island-98/index.html'}
 anchors=set(re.findall(r'(?<!!)\[[^]\n]*\]\(([^)\n]+)\)',content))
 assert anchors==expected,(anchors-expected,expected-anchors)
 residue=re.sub(r'(?<!!)\[[^]\n]*\]\([^\n)]+\)','',content)
 assert not re.search(r'(?:https?://|www\.)',residue,re.I),'正文中存在可自动识别的网址'
def partstatus(folder,report,inst,space):
 raw=folder/'acceptance_v2.json'
 if raw.is_file():
  a=loadfile(raw);entries=a.get('items')if isinstance(a,dict)else None
  if entries and a.get('instance')==inst and a.get('space')==space and len(entries)==8 and digest(raw)in report:
   return [(r['status'],' · '.join(excerpt(r.get(k,''))for k in ('issue','depends','evidence','retest')))for r in entries],raw
 p=folder/'acceptance_v2.md';text=report
 if p.exists():
  assert digest(p)=={'gate02':'fe9a19ab4ed33eaae8532c6bae1d8e918b8cd67d80b919946d17da069f011583','aftergate01':'ce081b3cf8871e4a82383c1e2c95e0fcc3edd3849c9be085b05cdb62c6816d59'}[folder.name]
  text=p.read_text('utf-8-sig')
 else:p=folder/'report.md'
 rows=[]
 for i,d in enumerate(dims,1):
  m=[l for l in text.splitlines()if l.startswith('|')and d in l and any(s.strip()in states for s in l.split('|'))]
  assert len(m)==1,(d,len(m))
  cols=[c.strip()for c in m[0].split('|')];v=next(v for v in cols if v in states)
  rows.append((v,' · '.join(cols[cols.index(v)+1:-1])))
 return rows,p
def report_for(inst,space,kit,attempt):
 d=root/'review'/attempt;rc=loadfile(d/'receipt.json')
 assert rc
 assert all(check(rc[k])for k in ('audit','interaction','report')) and all(check(r)for r in rc['routes'])
 audit=loadfile(d/'audit.json');j=loadfile(d/'interaction.json')
 assert audit['identity']==space==j['identity'] and j['thread']==audit['thread']and audit['thread']and len(j['routes'])==2
 assert audit['report']==j['report']==rc['report']['sha256'] and j['baseline']==digest(d/'baseline.md')
 assert audit['evidence']==digest(d/'evidence.txt') and audit['bundle']==digest(d/'bundle.json')
 report=(d/'report.md').read_text('utf-8-sig')
 assert re.search(r'(?m)^status:\s*complete\s*$',report)
 observed={r['sha256']for r in audit['inputs']}
 assert kit['project']['sha256']in observed and kit['instance']==inst and kit['space']==space
 for rec in kit['cameras'].values():
  assert all(f['sha256']in observed for f in rec['views'].values())
 rows,p=partstatus(d,report,inst,space)
 assert len(rows)==8 and all(v in states for v,_ in rows)
 return dict(name=attempt,thread=audit['thread'],doc=rel(p),receipt=rel(d/'receipt.json'),hash=digest(d/'receipt.json'),rows=rows)
def valid_state(inst,card,kit,assets,edition):
 env=reg['environments'][card]
 item=env if env['instance']==inst else env.get('variants',{}).get(inst,{})
 block=reg['buildings'].get(inst,{})
 if not block or not item or not edition:return None
 if not block['blender']['sha256']==edition==item['blender']['sha256'] or item['layout']!=block['layout']:return None
 if not all(item['views'].values())or not item['master']==item['views'][labels['front']]:return None
 for v in directions:
  r=item['views'][labels[v]];p=assets[r['id']]['path']
  if Path(p).resolve()!=file(key_of(inst,card),v).resolve() or not Path(p).is_file():return None
  if kit:
   k=kit['cameras'][card]['views'][labels[v]]
   if r['sha256']!=k['sha256']or k['path']!=p:return None
 if kit and (kit['layout']['sha256']!=block['layout']['sha256']or kit['project']['sha256']!=edition):return None
 return item
def edition_kit(records,initial):
 current=initial
 for rec in records:
  if rec['op']!='change':continue
  src=root/rec['fromKit'];nxt=root/rec['kit']
  assert src==current and digest(src)==rec['fromKitSha'] and digest(nxt)==rec['toKitSha'],(src,current,nxt)
  old,new=loadfile(src),loadfile(nxt)
  assert (old['instance'],old['space'])==(new['instance'],new['space'])
  assert old['project']['sha256']==rec['from'] and new['project']['sha256']==rec['to']
  assert sorted(set(rec['impact']))==rec['impact'] and set(rec['impact'])<=set(range(1,9))
  current=nxt
 return current
def chain(records,start,source,dest):
 active=source
 for rec in records[start+1:]:
  if rec['op']!='change':continue
  if root/rec['fromKit']!=active:return False
  active=root/rec['kit']
 return active==dest
def update():
 from reader_notes import change_notes,evidence_copy,published
 from bundles import scope
 assets={r['id']:r for r in reg['assets']}
 inventory=[];evidence=[];angles=[];tally=Counter();done=Counter();folders=versions()
 entries=loadfile(root/'review/history_v2.json',{});warn=[];subtotals=[0]*8;checked={};closed=Counter()
 for inst,space,title,cards in sites():
  key=inst+'/'+space;area=reg['environments'][cards[0]]['area']
  g,ch,cp,_,detail=scope(inst,area)
  done[space]+=1
  initial=root/'kits/v2'/(inst+'_'+area+'.json');k=edition_kit(entries.get(key,[]),initial);kit=loadfile(k,{})
  folder=folders.get(inst);base=root/(folder or '待装配')
  pre=base/(inst+'_scout.json');post=base/(inst+'_technical.json');lod=base/'lod'/inst/'inspection.json'
  sim=loadfile(pre,{});tech=loadfile(post,{});levels=loadfile(lod,{});ver=sim.get('project')
  built=bool(ver and ver==tech.get('project')==levels.get('project') and not tech['issues'] and not levels['issues'] and 'cast'in tech and len(levels['levels'])==4)
  tally['built']+=built;size=0;wides=0;cat=[];missing=[]
  for c in cards:
   doc=reg['environments'][c];f=key_of(inst,c);pictures=[]
   for v in directions:
    link=file(f,v);tally['need']+=1
    if link.exists():
     size+=1;tally['ready']+=1;wides+=v=='wide'
     pictures.append('['+labels[v]+']('+rel(link)+')')
    else:
     missing.append(c+labels[v]);pictures.append('缺'+labels[v])
   state=valid_state(inst,c,kit,assets,ver)
   if state:cat.append(state);tally['card']+=1
   link=url(doc['deck'],dict(id=c,instance=inst))
   angles.append([key,'['+doc['title']+']('+link+')',c,'待审在库'if state else'选图中',*pictures])
  schema=bool(built and len(cat)==len(cards))
  tally['schema']+=schema
  home=url('library',dict(kind='background',space=official(inst),instance=inst))
  issue=[];fix=[];status=[('待审','尚无独立依据')]*8;by=[None]*8;reviewers=[];final=False
  for idx,item in enumerate(entries.get(key,[])):
   if item['op']=='change':
    assert item.get('reason')and item.get('impact')and item.get('from')and item.get('to')
    for j in item['impact']:status[j-1]=('待审',item['reason']);by[j-1]=None
    fix.append(item['reason']);final=False
    continue
   fp=root/item.get('kit',rel(initial))
   if not fp.exists()or not (root/'review'/item['name']/'receipt.json').exists():continue
   try:
    spec=loadfile(fp)
    if item.get('kitSha'):assert digest(fp)==item['kitSha']
    result=report_for(inst,space,spec,item['name'])
    if item.get('receipt'):assert item['receipt']==result['hash']
    if not schema or not chain(entries[key],idx,fp,k)or not kit or kit['project']['sha256']!=ver:raise ValueError('依赖已换版，须逐项核定影响')
   except Exception as exc:
    warn.append((key,item['name'],type(exc).__name__,str(exc)[:180]));continue
   reviewers.append(result)
   if item['op']=='final':
    assert all(v=='通过'for v,_ in status)
    assert result['thread']not in [b['thread']for b in by if b]
    final=all(v=='通过'for v,_ in result['rows'])
   for i in item.get('items',range(1,9)):
    if item['op']=='final'and result['rows'][i-1][0]=='通过':continue
    status[i-1]=result['rows'][i-1];by[i-1]=result
  score=0
  if reviewers:tally['review']+=1
  for i,(v,t)in enumerate(status):
   if v=='通过':score+=weights[i];subtotals[i]+=1
   elif v in ('未通过','证据不足'):issue.append(str(i+1)+' '+dims[i])
  if score==100:tally['full']+=1
  if final:assert score==100;tally['final']+=1;closed[space]+=1
  if final and schema and all(r.get('inspection') and r.get('status')=='current'for r in cat):tally['live']+=1
  if not built:issue.append('工程复测与精度分级')
  if missing:issue.append('缺 '+'、'.join(missing))
  if not schema:issue.append('候选未校验入库')
  if not reviewers:issue.append('独立首审待收据')
  if score==100 and not final:issue.append('独立终审')
  if not kit and schema:issue.append('待冻结审查材料')
  tally['score']+=score
  title='['+title+']('+home+')' if schema else title
  model='['+folder+']('+rel(base/(inst+'.blend'))+')'if ver else '总装分件中'
  lead='['+str(ch)+'·'+str(cp)+'](traversal/'+g+'/survey.json)'
  proof='[测量]('+rel(post)+')' if tech else '待测'
  page=status[7][0]
  inventory.append([title,key,lead,model,f'{size}/{len(cards)*5}',f'{wides}/{len(cards)}',proof,'候选通过'if schema else'待核',page,str(len(reviewers)),str(score)+'%','通过'if final else'待审','、'.join(issue)or'无'])
  evidence+=['','## '+key+' · '+str(score)+'%','',title+' · '+lead+' · '+model+' · '+proof,'','当前问题　'+('、'.join(issue)or'无'),'',*change_notes(entries.get(key,[]),bool(reviewers))]
  if ver:evidence+=['工程 SHA256　'+ver,'','交接　米制世界坐标、原点和机位见 [勘景记录]('+rel(pre)+')。'+('相关证据、机位和复测条件见 [锁定清单]('+rel(k)+')。' if kit else '尚待锁定清单。'),'']
  for rr in reviewers:evidence+=['['+rr['name']+']('+rr['doc']+') · '+rr['thread']+' · [收据]('+rr['receipt']+') '+rr['hash'],'']
  evidence+=table(['项','判据','状态','独立签署','依赖、证据、实测及复核方式'],[[str(i+1)+' '+d+' '+str(weights[i])+'%',criteria[i],status[i][0],('['+by[i]['name']+']('+by[i]['doc']+')')if by[i]else'待审',evidence_copy(status[i],entries.get(key,[]))]for i,d in enumerate(dims)])
  checked[key]=dict(status=[s for s,t in status],score=score,review=[r['name']for r in reviewers],model=built,schema=schema,final=final,issues=issue)
 n=len(inventory);cnt=sum(done[s]==closed[s]for s in done)
 assert len(checked)==n and sum(weights)==100
 summary=f'综合加权 {tally["score"]/n:.2f}%（{tally["score"]}/{100*n}）。最终验收空间 {ratio(cnt,len(done))}。独立终审 {ratio(tally["final"],n)}，正式发布 {ratio(tally["live"],n)}。'
 doc=['# 仙灵岛与水月宫 · 资产分项验收 v2','',datetime.now().strftime('%Y-%m-%d %H:%M')+' 更新。'+summary,'',f'从正式层级按空间和 Instance 去重，{len(done)} 个空间、{len(order)} 个状态工程、{n} 张表、{8*n} 个分项、{len(angles)} 组机位。待审和缺证项目暂按零分计入。空间的全部适用状态均终审通过后才计入完成。','',f'建模及实测重开 {ratio(tally["built"],n)}，候选图 {ratio(tally["ready"],tally["need"])}。已核候选结构并在库 {ratio(tally["schema"],n)}，机位 {ratio(tally["card"],len(angles))}。独立审查覆盖 {ratio(tally["review"],n)}，八项全过 {ratio(tally["full"],tally["review"])}。','']
 doc+=table(['分项','权重','锁定通过'],[[d,str(weights[i])+'%',ratio(subtotals[i],n)]for i,d in enumerate(dims)])
 doc+=['','原始审查与旧版本全部保留。仅继承锁定清单内有效的独立证据。单项更新按依赖记录重开。影像接戏、镜头链接、复杂动作和 Unity 不属本批任务。替身实测只说明静态几何和空间余量。','', *published(versions()),'系统发布条件单列。工具版本见 [校验冲突](review/系统条件.md)。旧版宫门 [首次退回](review/gate01/report.md) 供追溯。','','## 空间和状态','']
 doc+=table(['资产主页','实例 / 空间','实机','模型','图片','全景','替身','schema','页面工程','审查数','得分','终审','待办'],inventory)
 doc+=['','## 机位与高清原图','']+table(['实例 / 空间','主页','机位','状态',*labels.values()],angles)
 doc+=['','## 验收明细','','每个通过项锁定在该项审查人的原始收据与证据上。变更只影响所列的依赖项。']+evidence
 if warn:doc+=['','## 未采信的材料','']+table(['对象','记录','类型','原因'],warn)
 # 证据文件仅列相对路径。可点击的链接与常驻资产树使用同一地址。
 doc[4:4]=['[勘景对照 · 点击查看五向原图、实渲与试位](http://127.0.0.1:8766/xianjian-island-98/index.html)\u3000左栏依次展开「AI Videos → 仙剑奇侠传 → 1_资产库 → 场景背景 → 仙剑世界 → 仙灵岛」，选择「勘景对照」。','']
 content=re.sub(r'\[([^\]\n]*)\]\((?!http://127\.0\.0\.1:8766/(?:drama\?|xianjian-island-98/index\.html\)))([^)\n]+)\)',r'\1 `\2`','\n'.join(doc))
 verify_targets(content)
 (root/'进度.md').write_text(content+'\n','utf8')
 dump(root/'review/tally_v2.json',dict(counts=tally,passed=subtotals,rows=checked,warnings=warn))
 print(summary,subtotals,dict(tally),warn,flush=True)
if __name__=='__main__':update()
