from support8 import proof
from recut import *
def retry(j):
 evidence=proof(j)
 dest8=v8/f'face{j}.png';alt=v8/f'onlyLY{j}.png'
 assert not dest8.exists() and not (v8/f'face{j}_el.job.json').exists()
 save(v8/f'prior{j}.json',dict(confirmed=evidence,reason='同服务后续第 1/6 组已成功，原组明确失败无回图，原入口复试一次。',request=rel(alt)))
 boards.w=v8
 boards.make(alt.stem,(v8/f'face{j}.txt').read_text(encoding='utf8'),refs8(j))
 if alt.exists():promote(alt,dest8)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(retry,map(int,sys.argv[1:])))
