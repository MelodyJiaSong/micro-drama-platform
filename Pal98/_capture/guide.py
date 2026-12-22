from paldata import *
from collections import Counter,defaultdict,deque
def word(i):return words[i] if i<len(words) else '#'+str(i)
def sn(n):return n-65536 if n>=32768 else n
def raw(pc,n=24):
    for j in range(pc,pc+n):
        k,a,b,c=scr[j]
        print(f'{j:5} {k:02x} {a} {b} {c}',msgs[a] if k==65535 and a<len(msgs) else '')
def preview(pc,cut=30,depth=0):
    if not pc or depth>6:return ''
    st=[];seen=set()
    while pc and pc<len(scr) and pc not in seen and len(seen)<130:
        seen.add(pc);op,a,b,c=scr[pc]
        if op in (0,1):break
        if op==2:st.append('↪'+str(a));break
        if op==3 and b==0:pc=a;continue
        if op==4:st.append(preview(a,cut,depth+1))
        if op==7:st.append('战'+str(a))
        if op==10:st.append('?')
        if op==0x59:st.append('→S'+str(a))
        if op==0x46:st.append('@'+str(a*32+c*16)+','+str(b*16+c*8))
        if op==0x1f:st.append('+'+word(a))
        if op==0x20:st.append('-'+word(a))
        if op==0x26:st.append('购'+str(a))
        if op==0x27:st.append('卖')
        if op==0xffff and a<len(msgs):st.append(msgs[a])
        if sum(map(len,st))>=cut:break
        pc+=1
    return ''.join(st)[:cut]
def describe(v,cut=28):
    i,x,y,s,m,a,p,h,z,d=v
    return f'{i} {x},{y} {"." if s<=0 else ("t" if m>=4 else "s")}{m} #{a} :{p} '+preview(p,cut)
def show(s,hidden=False):
    print('Scene',s,scenes[s])
    for i in events(s):
        _,x,y,_,p,h,b,m,a,_,d,*_=ev[i]
        if (p or a) and (hidden or (b>0 and m and p)):print(describe((i,x,y,b,m,a,p,h,0,d)))
if __name__=='__main__':
    for t in sys.argv[1:]:
        if t.startswith('s'):show(int(t[1:]))
        elif t.startswith('a'):show(int(t[1:]),True)
        elif t.startswith('u'):raw(obj[int(t[1:])][2])
        elif t.startswith('o'):print(t,obj[int(t[1:])])
        elif t.startswith('t'):
            i=int(t[1:]);print(i,[word(n) for n in struct.unpack_from('<5H',data[2],10*i)if n and n<65535])
        elif t.startswith('b'):
            i=int(t[1:]);print(i,' '.join(f'{n}{word(n)}({obj[n][1]})'for n in struct.unpack_from('<9H',data[0],18*i)if n))
        else:raw(*map(int,t.split(',')))
