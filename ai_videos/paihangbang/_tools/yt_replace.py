"""非公开视频替换已迁入发布中心；以服务任务 ID 指定目标，不读写旧 uploads.json。"""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.publisher_client import PublisherClient

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('task_id')
    p.add_argument('--reason', required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    client = PublisherClient()
    task = client.request('POST', 'actions', {'action': 'delete_private', 'parent_id': a.task_id, 'reason': a.reason})
    if a.execute:
        task = client.request('POST', 'tasks/' + task['id'] + '/execute')
    print(json.dumps(task, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
