from pathlib import Path
import sys
sys.setrecursionlimit(16000)
file=Path(__file__).with_name("scout690.py")
exec(compile(file.read_text('utf8-sig' if False else 'utf-8-sig').split("if __name__")[0].replace("len(seen)<1000","len(seen)<14300"),str(file),'exec'))
groot=w.parents[2]/'0_research/game_capture/_internal/_internal/palace_survey_v2'
for name,ck,mid in [('shuiyue','altar/1',21),('yuetai','moon/1',17),('qiao','lotus/1',16)]:
 if name in sys.argv[1:]:
  sweep(name,groot/(ck+'.rpg'),[],mid,None)
