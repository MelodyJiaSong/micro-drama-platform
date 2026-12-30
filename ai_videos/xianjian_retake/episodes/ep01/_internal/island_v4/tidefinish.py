from tidepublish import *
from tidemix import sound_mix
from crosscheck import inspect
import crosscheck
if __name__=='__main__':
 if 'camera'in sys.argv:
  p=O/'camera.txt'
  src=p.read_text('utf8').replace('xyz(-1.15,-10.76,2.0);lens=29.','xyz(-1.86+.93*smooth(85,135,ff),-11.06+.72*smooth(85,135,ff),2.31-.57*smooth(85,135,ff));lens=29.')
  p.write_text(src,'utf8')
  subprocess.run([sys.executable,I/'tideblocks.py','33'],check=True)
  film()
 sound_mix()
 crosscheck.Q=Y
 inspect('c',O/'draft.mp4',total)
 show()
