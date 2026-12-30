from pathlib import Path
import subprocess as sp,sys,time,ctypes
w=Path(__file__).resolve().parent
kernel=ctypes.windll.kernel32
kernel.OpenProcess.restype=ctypes.c_void_p
proc=ctypes.c_void_p(kernel.OpenProcess(0x100000,False,int(sys.argv[1])))
assert proc.value
last=0
while True:
 n=sum(1 for p in w.glob('*/*/*.png'))
 active=kernel.WaitForSingleObject(proc,0)==258
 if n>=last+5 or not active:
  print('files',n,flush=True)
  done=sp.run([sys.executable,str(w/'migrate.py'),'--save'])
  if done.returncode:
   (w/'pause').write_text('登记复核异常',encoding='utf8')
   raise SystemExit(1)
  last=n
 if not active:break
 time.sleep(35)

