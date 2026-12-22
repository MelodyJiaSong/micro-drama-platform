from make import *
import re
audit=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
def recover(key,rev='b'):
 prev={'b':'','c':'b'}[rev]
 stem='ZL75_'+key
 log=work/(stem+prev+'.log');out=work/(stem+'.png');codex=Path.home()/'.codex'
 content=log.read_text(encoding='utf8').replace('\\"','"')
 th=re.search(r'"thread_id": "(.*?)"',content).group(1)
 assert th in audit and not out.exists() and '"status": "failed"' in content
 assert not (codex/'generated_images'/th).exists()
 history=next((codex/'sessions/2026/12/22').glob('*'+th+'*.jsonl')).read_text(encoding='utf8')
 assert '"task_complete"'in history
 txt=work/(stem+rev+'.txt')
 description=options[key][1]
 prompt='用所附的赵灵儿 ZL75 照片作为唯一身份参考。在同样的湖边拍摄同一位年轻成年中国女演员的另一张新剧照。严格保持附件的脸型、眼睛、秀气微翘小鼻子、小弓形双唇和轻翘的嘴角。保持双髻、白珠花与淡蓝飘带，宝蓝暗花比甲、白色交领浅蓝盘扣。单人胸像特写，高清彩色正方形1:1，写实古装电影质感，无字无拼图。柔和自然光，浅青湖面和竹叶虚化。表演要求：'+description
 if key=='A04':prompt+='这是一张轻微向画面右边转脸的正面近照，鼻尖离中线很近。'
 if rev=='c':prompt+='保持画面清爽，双手留在镜头外。'
 txt.write_text(prompt,encoding='utf8')
 rel=lambda p:str(p.relative_to(root))
 with (work/(stem+rev+'.log')).open('x',encoding='utf8')as dst:
  p=subprocess.run([sys.executable,'tools/codex_image.py','--out',rel(out),'--prompt-file',rel(txt),'--ref',rel(base)],stdout=dst,stderr=subprocess.STDOUT)
 print(key,p.returncode,out.exists(),flush=True)
 if p.returncode:sys.exit(1)
for k in sys.argv[2:]:recover(k,sys.argv[1])
