from survey import *
import collections,csv
sys.path.insert(0,str(Path.cwd()))
from tools import asset_registry as ar,scene_assets as sa
sites='shuiyue island maze mercy lotus tomb shuiyue_after'.split()
def home(env):return 'http://127.0.0.1:8766/drama?drama=ai_videos%2Fxianjian_retake&deck='+env.deck+'&id='+env.card+('&instance='+env.instance if env.instance.endswith('_after') else '')
def run():
 reg=ar.registry(drama);print('统一资产校验通过',flush=True)
 assets={a.id:a for a in reg.assets}
 rows=[];totals={};reports={};checked=set();issues={}
 for ep in (drama/'episodes').glob('*/_internal/scene_assets.json'):
  episode=ep.parents[1];doc=sa.load(episode)
  totals[episode.name]=[len(doc.scenes),sum(len(s.shots) for s in doc.scenes.values())]
  for sid,scene in doc.scenes.items():
   matches=[]
   for shot in scene.shots:
    _,bind=scene.unit(shot.id);use=shot.environment
    if bind and bind.instance in sites or use and reg.environments[use.home].instance in sites:matches.append(shot)
   if not matches:continue
   try:sa.check_sheet(episode,sid,scene)
   except Exception as ex:issues[sid]=str(ex)
   report=sa.environment_report(Path.cwd(),episode,reg,scene,checked)
   reports[sid]=report
   for shot in matches:
    use=shot.environment;_,bind=scene.unit(shot.id)
    sel=reg.environments[use.home].select(bind.instance)
    result=report[shot.id]
    rows.append([sid,scene.title,shot.id,shot.title,bind.instance,use.home,result['space'],home(sel) if sel else '',bool(sel and sel.blender==bind.blender and sel.master==use.master),use.method,assets[use.plate.id].path,shot.actionType,issues.get(sid,''),result['reason']])
 with (root/'逐镜核查.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  writer=csv.writer(fp);writer.writerow('场号 场名 镜号 镜名 实例 机位 空间 主页 实例及母图匹配 方式 底图 动作 分镜异常 拦截'.split());writer.writerows(rows)
 dump(root/'validation.json',dict(registry=sha(drama/ar.CATALOG),space=sha(drama/ar.SPACES),totals=totals,sheets=issues,scenes=reports))
 print(totals,len(reports),len(rows),collections.Counter(i[9]for i in rows),issues,flush=True)
 progress=['# 仙灵岛与水月宫验收表','',f'主版共 {sum(t[0] for t in totals.values())} 场 {sum(t[1] for t in totals.values())} 镜。表中按实例与机位组合计数。未签核的候选版不计通过。','','|资产与主页|实例 / 机位 ID|在库建模|五向原图|实机范围|独审通过轮次|镜头绑定匹配|当前缺项|验收|','|---|---|---|---|---|---|---|---|---|']
 for key in sites:
  for card in reg.buildings[key].cameras:
   env=reg.environments[card].select(key);bound=[i for i in rows if i[4:6]==[key,card]]
   for ref in (env.master,env.layout,env.blender,*env.views.values()):
    if ref:ar.verify_file(Path.cwd(),assets[ref.id])
   progress.append('|'.join(['',f'[{env.title}]({home(env)})',key+' / '+card,env.simulation,str(sum(bool(v) for v in env.views.values()))+'/5',dict(shuiyue='20/21',island='15/16/17',maze='18',mercy='18/19',lotus='20',tomb='20',shuiyue_after='21 二访')[key],'0',str(sum(i[8] for i in bound))+'/'+str(len(bound)) if bound else '无主绑定','、'.join(env.release_gaps(assets)),'未通过','']))
 progress.insert(2,f'本次终验通过 0/{len(progress)-6}。独审仅计本次工程指纹下的完整轮次。')
 (root/'进度.md').write_text('\n'.join(progress),'utf8')
if __name__=='__main__':run()