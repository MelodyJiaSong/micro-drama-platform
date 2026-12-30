import sys, os, tempfile, json, shutil
from pathlib import Path
folder=Path(__file__).resolve().parent
assert folder.name in ('clearwell01','cutwell01')
sys.path.insert(0, str(folder.parents[1]))
from survey import Play, sha
os.environ['TMP']=os.environ['TEMP']=str(folder)
base_temp=tempfile.TemporaryDirectory
def scoped_temp(*args,**kwargs):
    kwargs['dir']=folder
    return base_temp(*args,**kwargs)
tempfile.TemporaryDirectory=scoped_temp
def read_only_copy(self,target):
    assert self.resolve().is_relative_to(folder)
    return shutil.copyfile(target,self)
Path.hardlink_to=read_only_copy
ticket=json.loads((folder/'ticket.json').read_bytes())
save=Path(ticket['checkpoint']['path']).resolve()
assert sha(save)==ticket['checkpoint']['sha256']
output=folder/'door'
output.mkdir()
commands=sys.argv[1:]
(output/'keys.json').write_text(json.dumps(commands),'utf8')
p=Play(save,output)
try:
    for n,cmd in enumerate(['R\nG....']+['G'+key+'....' for key in commands]):
        m,uv=p.act(cmd,True)
        print(n,cmd.strip().replace('\n','/'),m,tuple(int(i) for i in uv),flush=True)
finally:
    p.close()
