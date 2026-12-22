from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
d=Path(__file__).resolve().parent
f=d/'edit2/s2_welcome_cut.mp4'
def snap(ss):
 out=d/'eyes'/f'{ss:.2f}.png';out.parent.mkdir(exist_ok=True)
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',str(ss),'-i',f,'-frames:v','1',out],check=True)
def grid(name,times):
 with ThreadPoolExecutor(5) as pool:list(pool.map(snap,times))
 txt=d/'eyes'/(name+'.txt');txt.write_text(''.join(f"file '{ss:.2f}.png'\n"for ss in times),'utf8')
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-f','concat','-safe','0','-i',txt,'-vf',f'scale=456:256,tile=3x{(len(times)+2)//3}','-frames:v','1','-q:v','2',d/(name+'.jpg')],check=True)
if __name__=='__main__':
 grid('look1',[8.14,8.66,9.04,11.46,12.54,13.74,14.05,14.64,15.36,15.83,16.39,16.71])
 grid('look2',[17.41,18.54,19.91,20.39,21.58,22.86,24.8,26.55,28.73,31.24,32.33,33.67])
 grid('look3',[34.79,36.52,37.84,38.94,40.81,41.56,58.29,59.55,61.73])
