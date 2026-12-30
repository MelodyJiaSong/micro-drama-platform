"""本组独立后台进程。只读探针，不覆盖已签发工程、存档或审核件。"""
from spatial import *
import subprocess,time
APP=Path('C:/Program Files/Blender Foundation/Blender 5.2/blender.exe')
LOG=REPO/'.audit/hill_temple'
def run(file,args,label,threads=4):
    out=LOG/(label+'.log')
    out.parent.mkdir(parents=True,exist_ok=True)
    print(time.strftime('%H:%M:%S'),label,file,flush=True)
    with out.open('wb')as log:
        result=subprocess.run([APP,'--factory-startup','-b','--disable-autoexec','-t',str(threads),'--python-exit-code','1','-P',HERE/file,'--',*map(str,args)],cwd=REPO,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    print(out.read_text('utf8',errors='replace')[-660:],flush=True)
    if result.returncode!=0:raise RuntimeError((out,result.returncode))
if __name__=='__main__':
    name=sys.argv[1]
    cards=sys.argv[2:]
    for k in cards:
        run('siteprobe.py',[k,'leaves','air'],name+'_'+k)
        run('walkcheck.py',['_build/'+k+'_probe.blend',k,'_build/'+name],name+'_'+k+'_walk',3)
    for k in cards:
        views={'hill':'hill_front hill_reverse hill_wide hill_side hill_plan herb_violet herb_vermilion slope_sign','temple':'temple_wide shrine_hall_reverse temple_front temple_reverse temple_side shrine_hall_side'}[k]
        run('press.py',['_build/'+k+'_probe.blend','_build/'+name,928,12,*views.split()],name+'_'+k+'_press')
