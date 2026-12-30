"""只将 survey.Play 的暂存区指到本状态审查目录。游戏、存档、按键和 trial.py 记录不改。"""
from pathlib import Path
import sys, os, runpy
here=Path(__file__).resolve().parent
area=here.parents[1]
assert here.parent.name=='review' and here.name in ('vow01','wedding01')
sys.path.insert(0,str(area))
sys.path.append(str(Path.cwd()/'.venv/Lib/site-packages'))
import survey
source_game=survey.game
class LocalTemporaryPaths:
    parents=(source_game.parent,here)
    def __truediv__(self,name):
        return source_game/name
survey.game=LocalTemporaryPaths()
if sys.argv[1]=='look':
    saved=survey.source/'s020_s119/ch22/before283.rpg'
    assert sys.argv[2].isalnum()
    dest=here/('scout_'+sys.argv[2])
    dest.mkdir()
    s=survey.Play(saved,dest)
    try:
        for inp in ['R\nG....']+['G'+x+'....' for x in sys.argv[3:]]:
            m,uv=s.act(inp,True)
            print(s.log[-1]['frame'],m,uv)
    finally:
        s.close()
else:
    sys.argv=[str(area/'trial.py'),here.name]+sys.argv[1:]
    runpy.run_path(sys.argv[0],run_name="__main__")
