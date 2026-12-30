"""为相同工程、取景与采样提前完成，凭图像和工程摘要避免覆盖已送审帧。"""
from pathlib import Path
import sys,runpy
w=Path(__file__).parent
args=sys.argv[sys.argv.index('--')+1:]
job=args.pop(0);assert job in ['body691','multiview','westprobe696']
sys.argv=[str(w/(job+'.py')),'--scout-cpu','--',*args]
sys.path.insert(0,str(w))
runpy.run_path(sys.argv[0],run_name='__main__')

