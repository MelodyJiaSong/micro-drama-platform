from pathlib import Path
import sys,subprocess as sp
z=Path(__file__).resolve().parent
def run(f):return sp.run([sys.executable,str(z/f)],check=True)
run('edit.py')
m=sp.Popen([sys.executable,str(z/'mix.py')])
run('render.py')
assert m.wait()==0
run('check_picture.py')