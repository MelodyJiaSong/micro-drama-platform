"""以原版程序重走入口的两个方向再绕行全殿，保留全部实际返回值，不拼接读档后的轨迹。"""
from pathlib import Path
import sys,hashlib,json
sys.path.insert(0,str(Path.cwd()))
from tools.environment_review import check_grid
file=Path(__file__).with_name("scout690.py")
exec(compile(file.read_text('utf-8-sig').split('   def reset(')[0]+'''
   try:
    start0=initial();print(key,start0,flush=True)
    original=w/'game/walkable_shuiyue.json'
    tape=json.loads(original.read_bytes())
    assert (mid,start0)==(tape['map'],(111,79))
    stops=[i for i,row in enumerate(tape['trace'][1:],1)if tape['trace'][i-1][2]!=row[0]]
    assert len(stops)==1 and len(tape['trace'])-stops[0]==3
    keys=[3,1]+[x[1]for x in tape['trace'][:stops[0]]]
    trace=[];seen={start0};blocked=set()
    pos=start0
    for i,cmd in enumerate(keys):
     m,hit=do('G'+str(cmd)+'....')
     assert m==mid,(m,hit)
     dx,dy=[(0,1),(-1,0),(0,-1),(1,0)][cmd]
     dest=(pos[0]+dx,pos[1]+dy)
     if hit==pos:blocked.add(dest)
     else:
      assert hit==dest,(i,hit,dest)
      seen.add(hit)
     trace.append([pos,cmd,hit]);pos=hit
     if i%500==0:print("STEP",i,len(seen),len(blocked),flush=True)
    assert set(map(tuple,tape['seen']))==seen and set(map(tuple,tape['blocked']))==blocked
    row=dict(map=mid,checkpoint=tape['checkpoint'],sha=hashlib.sha256(seedfile.read_bytes()).hexdigest(),warmup=warmup,seen=sorted(seen),blocked=sorted(blocked),trace=trace,replay=hashlib.sha256(original.read_bytes()).hexdigest(),engine=hashlib.sha256((p/'pal_rec.exe').read_bytes()).hexdigest())
    encoded=json.dumps(row,ensure_ascii=False,indent=1)
    a,b=check_grid(json.loads(encoded));print(len(a),len(b),len(trace),pos,flush=True)
    dest=w/'game/walkable_shuiyue_single.json'
    if dest.exists():assert dest.read_text('utf8')==encoded
    else:dest.write_text(encoded,'utf8')
   finally:
    if q.poll()is None:q.stdin.write(b'Q\\n');q.stdin.flush();q.wait(timeout=10)
''',str(file),'exec'))
sweep("shuiyue",w.parents[2]/'0_research/game_capture/_internal/_internal/palace_survey_v2/altar/1.rpg',[],21,None)
