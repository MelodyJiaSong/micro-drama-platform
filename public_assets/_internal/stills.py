"""Run an explicitly named local finite still-image list, one request at a time.

A started entry remains reserved across disconnects and errors. A fresh job never replaces an old one.
Use project tooling for every request. The tool owns the mandatory external-service audit.
"""
from __future__ import annotations

import argparse
import json
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
import time

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
WEB=ROOT/'ai_videos/_shared/_internal/public_assets'
LOG=WEB.parent/'request_log.md'
STATUS=ROOT/'.cache/public_assets/requests'


def run(row):
    key=row['id']
    stem=f"{key}_{row['angle']}_v{row['version']}"
    if not re.fullmatch(r'ENV[0-9]{3}_[a-z0-9]+_v[1-9][0-9]*',stem):
        raise ValueError(stem)
    out=WEB/(stem+'.png')
    prompt=BASE/'prompts'/(stem+'.txt')
    marker=STATUS/(stem+'.json')
    if out.exists():
        print('present',stem,flush=True)
        return
    if marker.exists() or out.name in LOG.read_text(encoding='utf8'):
        print('reserved: inspect outcome, do not resubmit',stem,flush=True)
        return
    if not prompt.read_text(encoding='utf8').strip():
        raise ValueError(prompt)
    args=[sys.executable,'tools/codex_image.py','--out',out.relative_to(ROOT).as_posix(),
          '--prompt-file',prompt.relative_to(ROOT).as_posix()]
    for ref in row['refs']:
        if not re.fullmatch(r'[a-z0-9]+_v[1-9][0-9]*',ref):raise ValueError(ref)
        filename=WEB/(key+'_'+ref+'.png')
        if not filename.is_file():
            print('not run: missing reference',stem,filename.name,flush=True)
            return
        args+=['--ref',filename.relative_to(ROOT).as_posix()]
    job=dict(target=stem,prompt_sha256=sha256(prompt.read_bytes()).hexdigest(),
             start=time.time(),refs=row['refs'],state='reserved')
    with marker.open('x',encoding='utf8') as f:
        json.dump(job,f,indent=2)
    print('started',stem,flush=True)
    with (STATUS/(stem+'.log')).open('xb') as log:
        code=subprocess.call(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    job.update(finish=time.time(),return_code=code,state='received' if out.is_file() and not code else 'inspect')
    marker.write_text(json.dumps(job,indent=2),encoding='utf8')
    print(job['state'],stem,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('batch')
    args=parser.parse_args()
    if not re.fullmatch(r'[a-z0-9_-]+',args.batch):raise ValueError(args.batch)
    STATUS.mkdir(exist_ok=True,parents=True)
    rows=json.loads((BASE/'batches'/(args.batch+'.json')).read_text(encoding='utf8'))
    for row in rows:run(row)
