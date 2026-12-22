import argparse
import json
import os
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('audit')
parser.add_argument('agent')
parser.add_argument('reply')
args = parser.parse_args()
audit = Path(args.audit)
result_path = audit / 'result.json'
result = json.loads(result_path.read_text(encoding='utf-8'))
(audit / 'reply.md').write_text(args.reply + '\n', encoding='utf-8')
result['actual_agent_id'] = args.agent
result['reply_source'] = 'actual native fresh-context agent final reply'
result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
env = os.environ | {'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}
process = subprocess.run(result['reply_command'], env=env, capture_output=True, text=True, encoding='utf-8')
print(process.stdout)
print(process.stderr)
raise SystemExit(process.returncode)
