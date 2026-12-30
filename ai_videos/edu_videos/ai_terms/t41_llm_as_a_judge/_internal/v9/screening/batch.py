from speak import here,prepare,lines
from concurrent.futures import ThreadPoolExecutor
import sys, subprocess
from pathlib import Path
import threading

stop=threading.Event()
def run(lid):
    if stop.is_set():return
    proc=subprocess.run([sys.executable,str(here/'speak.py'),lid],capture_output=True)
    (here/'audio'/f'{lid}.log').write_bytes(proc.stdout+proc.stderr)
    print(lid,proc.returncode,flush=True)
    if proc.returncode:
        if b"'state': 'failed'" in proc.stderr:
            retry=subprocess.run([sys.executable,str(here/'recover.py'),lid],capture_output=True)
            (here/'audio'/f'{lid}.retry.log').write_bytes(retry.stdout+retry.stderr)
            print(lid,'retry',retry.returncode,flush=True)
        else:stop.set()
if __name__=='__main__':
    prepare()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run,[f'l{k:02}' for k in range(int(sys.argv[1]),int(sys.argv[2])+1) if str(k) in __import__("json").loads((here/"newtext.json").read_text("utf8"))]))
    sys.exit(int(stop.is_set()))
