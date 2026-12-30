from create import *
import requests
img=w/'F01.png'
audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
rows=[json.loads(j) for j in re.findall(r'```json\n(.*?)\n```',audit,re.S) if 'card_LY40'in j and 'F01.png'in j]
before,after=rows[-2:]
assert after['response']['returncode']==0 and before['request_id']==after['request_id']
assert [r['sha256'] for r in before['request']['references']]==[sha(x)for x in pictures]
web.mkdir(exist_ok=True,parents=True)
shutil.copyfile(img,web/img.name)
resp=requests.get('http://127.0.0.1:8779/linger13/F01.png')
assert resp.content==img.read_bytes()
print('F01 ready')
