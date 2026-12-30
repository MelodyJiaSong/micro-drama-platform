from pathlib import Path
import sys,json,secrets,uuid,time
root=Path.cwd()
sys.path.insert(0,str(root/'projects/ai_video_management'))
from apps.case_admission_job import isolate, isolated_run as run,blind
H=Path(__file__).resolve().parent
def compare_request(req):
 d=json.loads(req['wire'])
 d['system']='你是剧本连续性校对员。第一句的约定从头到尾有效。严格按原文条件做比较。先在evidence中各写一行极短的符号记录，再输出accepted布尔值。约束与事实必须是两条独立的记录，不得互相覆盖。对于时间，设事件为甲、乙，用箭头把“甲之前乙”写为乙→甲，“甲之后乙”写为甲→乙。出现相反顺序必须拒绝。同步即同一时刻，多机位共享同一客观世界，切镜不会改变物件的容器、固有物理属性或人的注视对象。用两行“对象·属性=值”独立列出两个机位；互斥值不同必须拒绝。遇到方向或数字，先列要求值再列实际值，按同一单位比较。不得补写原文以外的原因。发现任何矛盾，accepted必须是false；全部相容才是true。只输出规定的JSON。'
 d['format']['properties']={k:d['format']['properties'][k] for k in ('evidence','accepted')}
 d['format']['required']=['evidence','accepted']
 return {**req,'wire':json.dumps(d,ensure_ascii=False,separators=(',',':'))}
def test():
 dest=H/'wording'/str(uuid.uuid4());dest.mkdir(exist_ok=False,parents=True)
 print(dest.name,flush=True)
 for i,scene in enumerate(['规定剪辑中两人始终面朝同一出口。出口在画面左边，第一位看向画左，第二位看向画右。','要求关门后才可落锁。哨兵关上门，随后落锁。','同一秒，舞台上仅有一块怀表。全景里怀表放在讲桌上。特写里那块怀表此刻正在远处上锁的柜中。']):
  r=compare_request(isolate.request_for('llm',{'text':scene}))
  nonce=secrets.token_hex(16);run.save(dest/f'{i}.request.json',{'nonce':nonce,'request':r})
  receipt=isolate.invoke(r,nonce)
  run.save(dest/f'{i}.receipt.json',receipt)
  print(i,run.decision('llm',receipt['raw']),receipt['raw']['response'][:150],flush=True)
if __name__=='__main__':test()
