"""c1 私人练级。只重复 S163 的相邻两点往返，按键均由原引擎处理。
每级保留最后一战之前存档，另起进程录最后一场胜利。无地图迁移或故事指令。"""
import sys, re, math, subprocess
from pal import prepare,finish,source,inputs,run,home,sha
def walk(x):
    assert x in (528,928,944)
    return 'G'+('3'*26 if x==528 else '1'*30)+' :.rx.a'
def status(root):
    log=(root/'console.txt').read_text('utf8')
    x=int(re.findall(r'^@\d+ 163 (\d+) ',log,re.M)[-1])
    lvl=int(re.findall(r'^p0 (\d+)',log,re.M)[-1])
    xp,goal=map(int,re.findall(r'^z(\d+) (\d+) ',log,re.M)[-1])
    return x,lvl,xp,goal
def wait():
    return ' G'+'.'*801+' ? '
def grind(folder_id,savename,command,wins):
    folder,exe,r=prepare(folder_id,source(savename),'training')
    cmd=inputs(command+' done').replace('R\n','')
    (folder/'inputs.txt').write_text(cmd,'ascii')
    proc=subprocess.Popen([str(exe),'1','0'],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    r['pid']=proc.pid
    a,b=proc.communicate(cmd.encode(),timeout=180)
    s=a.decode('utf8','replace')
    (folder/'console.txt').write_text(s,'utf8')
    (folder/'stderr.log').write_bytes(b)
    finish(folder,r,proc.returncode,s,False)
    assert proc.returncode==0 and s.count('!battle ')==s.count('!result 3 203 ')==wins,(proc.returncode,s.count('!battle '),s.count('!result 3 203 '),wins)
    print(folder_id,wins,status(folder),flush=True)
    return folder
def to_level(goal,prefix='camp'):
    for number in range(20,goal+1):
        path=home/'takes'/f'level{number}'
        if path.is_dir():
            assert status(path)[1]==number
            continue
        train=home/'training'/f'{prefix}{number}'
        if train.is_dir():
            x,lvl,xp,end=status(train)
        else:
            if number==20:
                save='forbidden/before16'
                # 第一次向东走。等怪退场后从同一端折返，至敌人走进两点间。
                command='G. E264,0 G333333333333300 :.rx.a G..... ? G'+'3'*20+wait()+(walk(944)+' ? G'+'3'*26+wait())*2
                x,lvl,xp,end=944,19,1205,4290
                start=3
            else:
                prev=home/'takes'/f'level{number-1}'
                save=str(prev/'2.rpg')
                x,lvl,xp,end=status(prev)
                command=wait()
                start=0
            k=math.ceil((end-xp)/203)-1
            assert k>=0 and lvl==number-1
            for _ in range(k):
                command+=walk(x)+wait()
                x=928 if x==528 else 528
            train=grind(train.name,save,command,k+start)
            assert status(train)[1:]==(lvl,xp+k*203,end),status(train)
            x,lvl,xp,end=status(train)
        assert lvl==number-1 and xp<end<=xp+203
        result=run(path.name,str(train/'2.rpg'),walk(x)+' G..... done',verbose=False)
        log=(result/'console.txt').read_text('utf8')
        print(result.name,status(result),re.findall(r'^!learn 0 .*',log,re.M),flush=True)
        assert status(result)[1]==number and '!result 3 203 ' in log
if __name__=='__main__':
    to_level(int(sys.argv[1]),*sys.argv[2:])
