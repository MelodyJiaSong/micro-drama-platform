import argparse
from pathlib import Path
import re

parser=argparse.ArgumentParser()
parser.add_argument('role',choices=['lin','kai'])
parser.add_argument('line')
args=parser.parse_args()
topic=Path(__file__).resolve().parents[2]
role={'lin':{'zh':'林','en':'Lin'},'kai':{'zh':'凯','en':'Kai'}}[args.role]
for lang,name in [('zh','script.md'),('en','script.en.md')]:
 print(lang)
 for line in (topic/name).read_text(encoding='utf-8').splitlines():
  if line.startswith('## '):print(line)
  match=re.match(r'^- (l\d+): \[([^\]]+)\] (.+)$',line)
  if not match:continue
  lid,speaker,text=match.groups()
  if speaker!=role[lang]:print(f'{lid} [{speaker}] {text}')
  else:print(f'{lid} [{speaker}] [masked]')
  if lid==args.line:break
