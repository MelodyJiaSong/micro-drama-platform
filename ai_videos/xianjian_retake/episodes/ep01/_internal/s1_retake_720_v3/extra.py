from screen import *
pending=set(sys.argv[1:])
def scan(k):
    analyze(k)
    if k not in ['st1','st24']:print(k,transcript(k,clip(k))['text'],flush=True)
futs=[]
with ThreadPoolExecutor(2) as pool:
    for i in range(180):
        for k in list(pending):
            p=work/'ledger'/('ep1_s1_'+k+'.json')
            if not p.exists():continue
            try:d=read(p)
            except:continue
            if d['status'] in ('stored','failed'):
                pending.remove(k)
                if d['status']=='stored':futs.append(pool.submit(scan,k))
        if not pending:break
        time.sleep(7)
    for f in futs:f.result()
