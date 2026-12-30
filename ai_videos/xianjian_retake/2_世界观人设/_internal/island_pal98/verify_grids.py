"""由当前存档在真实引擎内重走各点。既有网格只用于选路，成功落点一律取引擎返回值。"""
import sys,json
sys.dont_write_bytecode=True
from sitewalk import root,drama,game,source,Play,dirs,sha,dump,check_grid
from return_walk import walk
def sample(stage,graph_name,rpg,number,ch=22):
    original=json.loads((root/'traversal'/graph_name/'survey.json').read_bytes())
    sourcefile=source/'s020_s119'/('ch'+str(ch))/('before'+str(rpg)+'.rpg')
    target=root/'traversal'/stage
    if (target/'survey.json').exists():
        assert json.loads((target/'survey.json').read_bytes())['sha']==sha(sourcefile)
        return
    assert not (target/'play.json').exists(),stage
    v=set(map(tuple,original['seen']))
    walls=set(map(tuple,original['blocked']))
    # 进入内殿会自动切到剧情事件。门廊单独从门内量到事件线之前。
    local_hall=stage in ('entry277','entry381')
    if local_hall:
        v={q for q in v if q[1]>=66 and q[1]<=79}
        walls={q for q in walls if q[1]>=66 and q[1]<=79}
    known={(tuple(x),key):tuple(y)for x,key,y in original['trace']}
    p=Play(sourcefile,target)
    try:
        m,base=p.act('R\nG....',True)
        print(stage,m,base,base in v,flush=True)
        assert m==number and base in v,(m,base,number)
        stack=[(base,None)]
        visited={base};blocked=set();trace=[]
        def step(a,k,to):
            area,b=p.act('G'+str(k)+'....',len(trace)%31==0)
            assert area==number and (b==to or b==a),(area,a,k,b,to)
            trace.append([a,k,b])
            return b
        while stack:
            here,_=stack[-1]
            for key,(x,y) in enumerate(dirs):
                goal=here[0]+x,here[1]+y
                if goal in visited or goal in blocked:continue
                if goal in walls and known.get((here,key))==here:
                    result=step(here,key,goal)
                    if result==here:blocked.add(goal)
                    else:visited.add(result);stack.append((result,key));break
                    continue
                if goal not in v:continue
                if not local_hall and (known.get((here,key))!=goal or known.get((goal,(key+2)%4))!=here):continue
                result=step(here,key,goal)
                if result==here:blocked.add(goal);continue
                visited.add(result);stack.append((result,key));break
            else:
                here,way=stack.pop()
                if way is not None:
                    goal=stack[-1][0]
                    assert step(here,(way+2)%4,goal)==goal
        out=dict(map=m,checkpoint=sourcefile.relative_to(drama).as_posix(),sha=sha(sourcefile),engine=sha(game/'pal_rec.exe'),seen=sorted(visited),blocked=sorted(blocked),trace=trace)
        check_grid(out)
        print(stage,'探测成功',len(visited),'阻挡',len(blocked),'不计入',len(v-visited),flush=True)
        dump(target/'survey.json',out)
    finally:p.close()
if __name__=='__main__':
    configs={'court268':('stonegate',268,20),'pool256':('grove17_day',256,17)}
    configs.update(entry277=('sanctuary_stable',277,21),entry381=('sanctuary_after',381,21,23))
    configs.update(west197=('moat',197,18),post198=('moat',198,18),open248=('canal',248,19),
        door269=('stonegate',269,20),hall277=('sanctuary_stable',277,21),
        altar278=('sanctuary_stable',278,21),baths283=('sanctuary_stable',283,21),
        pill285=('sanctuary_stable',285,21),door380=('grove_after',380,20,23),hall381=('sanctuary_after',381,21,23))
    for stage in sys.argv[1:]:
        try:
            if stage in configs:sample(stage,*configs[stage])
            for i in (1,2):walk(stage,i)
        except Exception:
            import traceback
            traceback.print_exc()
