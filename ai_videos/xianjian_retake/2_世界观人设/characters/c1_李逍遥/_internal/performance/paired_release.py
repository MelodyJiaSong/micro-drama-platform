"""Attended local exports. Only run on the named private scenes, from an already saved editorial build."""
from lab import *
from recamera import again
import traceback
def capture_tag(rev,rows):
    problems=[]
    for n,tags in rows.items():
        for item in tags:
            k,label,*other=item
            try:again(n,k,label+'_'+rev,*other)
            except Exception:
                traceback.print_exc()
                problems.append([n,k,label])
    return problems
def issue(tag,rev,rows,operation='export'):
    deliver(tag,rev,list(rows),operation)
    for n in rows:seal(n,rev,tag)
    problems=capture_tag(rev,rows)
    for n in rows:
        try:proof(n,rev,tag,f'r{n}_{rev}')
        except Exception:
            traceback.print_exc()
            problems.append([n,rev,'reopen'])
    if problems:raise RuntimeError(problems)
def recovery():
    return {1004:[('qi_hurt','qi'),('qi_ally','qa')],1009:[('ning_hurt','ning'),('ning_ally','na'),('duel_base','ng',4)],1010:[('yuan_low','yuan'),('yuan_hurt','ys'),('yuan_ally','ya')]}
if __name__=='__main__':
    import sys
    if sys.argv[1]=='restore':issue('life03','life03',recovery())
