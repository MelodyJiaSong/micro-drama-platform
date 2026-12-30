from guardbase import *
keys=read(L/'synced.json')['ok']
shots,err=shot_pack.episode_problems(ep)
model=shot_pack.es.settings(shot_pack.es.drama_root(ep)).get('prompt',{}).get('model','seedance2.5')
by={s['id']:s for s in shots};bad={};ok=[]
for k in keys:
 s=by[k];p=shot_pack.shot_dir(ep,s['scene'],s['id'])/shot_pack.PACK
 errors=[v for v in [err,s.get('stale')]if v]+shot_pack.shot_problems(ep,s)+shot_pack.model_problems(s,model)
 for x in s.get('shots',[]):errors+=shot_pack.shot_problems(ep,by[x])
 state=shot_pack.state(p,s)
 if errors or state!='ok':bad[k]=[state,errors]
 else:ok.append(k)
report=dict(ok=ok,failed=bad,staleBoard=[x for x in shot_pack.scene_board_scenes(ep)if x in ['s32','s33']])
save(L/'postcheck.json',report);print(len(ok),bad,report['staleBoard']);assert len(ok)==49 and not bad and not report['staleBoard']
