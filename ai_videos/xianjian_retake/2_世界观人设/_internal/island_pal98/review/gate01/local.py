import sys, runpy, tempfile
from pathlib import Path
dest=Path(__file__).resolve().parent
game_src=dest.parents[1]
sys.path.insert(0,str(game_src))
td=tempfile.TemporaryDirectory
def inside(*args, **kwargs):
    kwargs['dir']=dest
    return td(*args,**kwargs)
tempfile.TemporaryDirectory=inside
if sys.argv[1]=='probe':
    from survey import Play,source
    run=Play(source/'s020_s119/ch22/before269.rpg',dest/sys.argv[2])
    try:
        for k in ['R\nG....']+['G'+z+'....' for z in sys.argv[3:]]:
            print(k,run.act(k,True))
    finally:
        run.close()
else:
    sys.argv[0]=str(game_src/'trial.py')
    runpy.run_path(sys.argv[0],run_name='__main__')
