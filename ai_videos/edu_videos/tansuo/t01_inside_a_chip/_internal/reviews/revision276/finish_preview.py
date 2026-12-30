"""Wait for the active voice batch, recover its explicit failures, then render."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
P=HERE.parents[2]
run=P/'audio/reference276/run.json'
deadline=time.monotonic()+1800
while True:
    state=json.loads(run.read_text(encoding='utf8'))
    if 'failures' in state:break
    if time.monotonic()>deadline:raise RuntimeError('Original batch not finished; do not replay')
    time.sleep(5)
if state['failures']:
    saved=run.with_name('run.initial.json')
    if not saved.exists():shutil.copyfile(run,saved)
    print('Recover explicit terminal failures only; completed receipts are retained.',flush=True)
    subprocess.run([sys.executable,'-X','utf8',str(HERE/'build_audio.py')],check=True)
state=json.loads(run.read_text(encoding='utf8'))
assert not state['failures'] and len(state['jobs'])==len(state['changed_lines'])+len(state['reused_previous_lines'])
print('All current voice receipts ready; assembling annotated cut.',flush=True)
subprocess.run([sys.executable,'-X','utf8',str(HERE/'assemble_preview.py')],check=True)
print('CURRENT PREVIEW RENDER COMPLETE',flush=True)
