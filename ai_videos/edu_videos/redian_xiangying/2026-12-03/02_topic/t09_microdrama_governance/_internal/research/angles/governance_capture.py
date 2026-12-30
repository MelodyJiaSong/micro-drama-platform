import datetime
import hashlib
import json
from pathlib import Path
import urllib.request

BASE = Path(__file__).parent
SOURCES = BASE / 'sources'
URLS = {
    'governance_nrta_1201': 'https://www.nrta.gov.cn/col/col112/art/2026/art_b3d6552e972a4bdaaf1143659e9e9fd7.html',
    'governance_nrta_1106': 'https://www.nrta.gov.cn/art/2026/11/6/art_114_74410.html',
    'governance_xinhua_1202': 'https://www2.xinhuanet.com/20261202/5f6ea4b0d229482c9df8e306875549b7/c.html',
    'governance_hongguo_coins_1021': 'https://news.bjd.com.cn/2026/10/21/12003660.shtml',
    'governance_hongguo_reminders_1024': 'https://news.bjd.com.cn/2026/10/24/12006210.shtml',
    'governance_hongguo_timelock_1120': 'https://www.yangtse.com/news/wy/202611/t20261120_414384.html',
    'governance_cnsa_index': 'https://www.cnsa.cn/index.html',
    'governance_nbd_1202': 'https://www.nbd.com.cn/articles/2026-12-02/4665786.html',
}

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

manifest = []
for name, url in URLS.items():
    item = {'worker_id': 'microdrama-governance', 'action': 'public_download', 'start': now(), 'query': None, 'url': url}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(request, timeout=25) as response:
            content = response.read()
            item.update(status=response.status, final_url=response.url, content_type=response.headers.get('Content-Type'))
        target = SOURCES / (name + '.html')
        target.write_bytes(content)
        item.update(result='saved_unverified_html', path=str(target.relative_to(BASE)), size_bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
    except Exception as error:
        item.update(result='failed', error=str(error))
    item['end'] = now()
    with (BASE / 'research_log.jsonl').open('a', encoding='utf-8') as log:
        log.write(json.dumps(item, ensure_ascii=False) + '\n')
    manifest.append(item)
(BASE / 'governance_downloads.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(manifest, ensure_ascii=False, indent=2))
