"""Shared Kimi/Codex entry: retrieve evidence and persist a delivery receipt."""
import argparse
import json
import os
import sys
import urllib.request
import urllib.error

def main():
    parser = argparse.ArgumentParser(description='读取本仓库的可追溯会话经验；不会启动模型或修改制作文件')
    sub = parser.add_subparsers(dest='command', required=True)
    recall = sub.add_parser('recall')
    recall.add_argument('--scope', default='repository')
    recall.add_argument('--query', required=True)
    thread = os.environ.get('CODEX_THREAD_ID', '')
    recall.add_argument('--session', default='codex:' + thread if thread else '')
    args = parser.parse_args()
    payload = {'scope': args.scope, 'query': args.query, 'session': args.session, 'consumer': 'shared-cli'}
    request = urllib.request.Request('http://127.0.0.1:8790/api/memory/recall', data=json.dumps(payload).encode(),
                                     headers={'Content-Type': 'application/json', 'X-RSI-Client': 'local-ui'})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        print(exc.read().decode(), file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print('记忆服务不可用；未读取经验，也未产生回执。请在 UI 检查服务：' + str(exc), file=sys.stderr)
        return 1
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
