from make import *
import re
ids={75:'01a29c8e-df64-7dd1-a76a-50858413cf9e',80:'01a29c8f-0a8a-7a43-87d4-3d04fea82116'}
audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
def recover(i):
 thread=ids[i];log=work/f'ZL{i}.log';out=work/f'ZL{i}.png';codex=Path.home()/'.codex'
 assert not out.exists()and thread in log.read_text(encoding='utf8') and thread in audit
 assert not (codex/'generated_images'/thread).exists()
 history=next((codex/'sessions/2026/12/22').glob('*'+thread+'*.jsonl')).read_text(encoding='utf8')
 assert 'image_generation_call'not in history and '"task_complete"'in history
 txt=work/f'ZL{i}b.txt'
 txt.write_text((work/f'ZL{i}.txt').read_text(encoding='utf8')+'保持眼线水平，鼻尖微微向上，鼻侧线条短、轻巧，注意让上唇的弧度清晰。',encoding='utf8')
 rel=lambda p:str(p.relative_to(root))
 with (work/f'ZL{i}b.log').open('x',encoding='utf8') as dst:
  p=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(txt),'--ref',rel(portrait)],stdout=dst,stderr=subprocess.STDOUT)
 print(i,p.returncode,out.exists(),flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(recover,ids))
