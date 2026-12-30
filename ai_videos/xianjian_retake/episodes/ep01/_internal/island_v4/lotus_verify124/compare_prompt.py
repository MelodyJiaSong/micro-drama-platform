from pathlib import Path
import sys,json,secrets,uuid,time
root=Path.cwd()
sys.path.insert(0,str(root/'projects/ai_video_management'))
from apps.case_admission_job import isolate, isolated_run as run,blind
H=Path(__file__).resolve().parent
def compare_request(req):
 d=json.loads(req['wire'])
 d['system']='你是审片员。材料里描述了同一场戏的约束和实际拍法。只判定其内部是否一致，不改写原文。先输出 evidence，简短列明约束和结果两项原文事实与比较关系，再输出 accepted 布尔值。有任一明确冲突必须 false。核实同一时间同一对象的归属和状态、同一画面的方向和目标、先后顺序及因果是否成立；有数量时按相同单位比较。不得补写未出现的事件来解释矛盾。不同视角本身不构成冲突。若文字没有矛盾才是 true。只输出规定的 JSON 对象。'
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
