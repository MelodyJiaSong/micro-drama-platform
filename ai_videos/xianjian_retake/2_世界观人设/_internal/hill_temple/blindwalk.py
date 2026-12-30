"""独立审查的第一段。记录审查者自选按键，先封存纯实机观察，再读任何对照材料。"""
from pathlib import Path
import sys, json, datetime, re, uuid
from play import play, write, read, sha, W, CAP, ROOT
from explore import go,SEEDS
from PIL import Image,ImageDraw,ImageFont
from spatial import TITLES, NODES,SITES
RUN=ROOT/'.audit/adhoc_agents/2026-12-29/hill_temple-20261229-152216'
def now():return datetime.datetime.now().astimezone().isoformat(timespec='milliseconds')
def loc(p):return p.resolve().relative_to(ROOT).as_posix()
def proof(p):return dict(path=loc(p),sha256=sha(p))
def once(p,payload):
    if p.exists():
        if read(p)!=payload:raise FileExistsError(p)
    else:write(p,payload)
def unique(name):
    if not re.fullmatch(r'[a-z0-9_-]{4,63}',name):raise ValueError(name)
    return W/'reviews'/name
def new(name,room,prompt,version):
    assert room in TITLES
    w=unique(name)
    slot,scene,resource=SEEDS[room]
    grid=read(W/f'game/sweep/{room}/grid.json')
    stock=W/f'game/checkpoints/before{slot}.rpg'
    assert not w.exists() and not (RUN/'spawns'/name).exists()
    assert grid['sha']==sha(stock)and grid['pal']==sha(CAP/'pal_rec.exe')
    w.mkdir(parents=True)
    audit=RUN/'spawns'/name;audit.mkdir(parents=True)
    (audit/'prompt.md').write_text(prompt,'utf8',newline='\n')
    identity=dict(worker=name,area=room,version=version,space=NODES[room],instance=SITES[room],slot=slot,scene=scene,map=resource,origin=grid['trace'][0][0],
                  checkpoint=proof(stock),game=grid['pal'],time=now(),prompt=proof(audit/'prompt.md'))
    write(w/'start.json',identity)
    route_map(grid,w)
    return identity
def thread(name,identity):
    assert str(uuid.UUID(identity))==identity and (unique(name)/'start.json').is_file()
    audit=RUN/'spawns'/name
    once(audit/'thread.json',dict(thread=identity,worker=name))
def route_map(grid,w):
    # 仅标实走坐标，不列作者路线、物件名称、审查意见或模型图。
    cells=grid['seen'];sx,sy=grid['trace'][0][0]
    x0=min(p[0] for p in cells);x1=max(p[0] for p in cells);y0=min(p[1]for p in cells);y1=max(p[1]for p in cells)
    pitch=min(38,round(min(1390/(x1-x0+1),976/(y1-y0+1))))
    pad=41;nx=x1-x0+1;ny=y1-y0+1
    target=Image.new('RGB',(nx*pitch+pad*2,ny*pitch+pad*2),'#152029')
    draw=ImageDraw.Draw(target)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    def pt(u,v):
        return (u-x0+.5)*pitch+pad,(v-y0+.5)*pitch+pad
    def block(p,color):
        x,y=pt(*p);r=pitch/2-.33
        draw.rectangle((x-r,y-r,x+r,y+r),color)
    for p in cells:block(p,'#cbd8d6')
    step=1 if pitch>24 else 5
    for u in range(x0,x1+1):
        if u%step:continue
        a,b=pt(u,y0);c,d=pt(u,y1)
        draw.line((a,b,c,d),'#648790')
        draw.text((a,b-24),'%d'%u,font=font,fill='#e1dcca',anchor='mm')
        draw.text((a,d+24),'%d'%u,font=font,fill='#e1dcca',anchor='mm')
    for v in range(y0,y1+1):
        if v%step:continue
        a,b=pt(x0,v);c,d=pt(x1,v)
        draw.line((a,b,c,d),'#648790')
        draw.text((a-24,b),'%d'%v,font=font,fill='#e1dcca',anchor='mm')
        draw.text((c+24,b),'%d'%v,font=font,fill='#e1dcca',anchor='mm')
    for p,k,m,v in grid['exits']:block(p,'#e49c59')
    block((sx,sy),'#ef456a')
    target.save(w/'reachable.png')
def stack(path,steps):
    for a in range(0,len(steps),12):
        frames=steps[a:a+12];n=len(frames)
        sheet=Image.new('RGB',(3*430,((n+2)//3)*301),'#172129')
        dr=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
        for j,it in enumerate(frames):
            frame=path/it['frame']
            im=Image.open(frame).convert('RGB').resize((424,265),Image.Resampling.NEAREST)
            x=(j%3)*430;y=(j//3)*301
            sheet.paste(im,(x+3,y+29))
            dr.text((x+6,y+4),f"{j+a:02}    S{it['map']}   u{it['u']:g},v{it['v']:g}   M{it['resource']:03}",font=font,fill='#faf4e6')
        dst=path/('frames%02d.png'%(1+a//12));sheet.save(dst)
        print(dst)
class Blind:
    def __init__(self,name):
        self.w=unique(name);self.name=name;self.start=read(self.w/'start.json')
        self.k=self.start['area'];self.lock=self.w/'sealed.json'
        self.checkpoint=ROOT/self.start['checkpoint']['path']
        assert proof(self.checkpoint)==self.start['checkpoint']and sha(CAP/'pal_rec.exe')==self.start['game']
        self.grid=read(W/f'game/sweep/{self.k}/grid.json')
        self.seen=set(map(tuple,self.grid['seen']))
        self.index=sorted(self.w.glob('run[0-9][0-9]'))
    def intro(self):
        print(self.name,NODES[self.k],f"S{self.start['scene']}",'出生格',self.start['origin'])
        print(self.w/'reachable.png','灰白可走，红色起点，橙色切图格；横 u 竖 v。')
        print('已测切图键及实际返回场景',self.grid['exits'])
    def game(self,way):
        if self.lock.exists():raise FileExistsError(self.lock)
        assert way
        keys=[];stops=[];p=tuple(self.start['origin'])
        for tag in way:
            if re.fullmatch(r'G[0-3x]+',tag):
                keys.append(tag[1:]);p=None;stops.append(None);continue
            assert p is not None,'直接按键后不能再假设坐标。请将所有 G 按键放在序列末。'
            u,v=map(int,tag.split(','))
            if (u,v) not in self.seen:
                near=sorted(self.seen,key=lambda q:((q[0]-u)**2+(q[1]-v)**2,q))[:8]
                raise ValueError(f'{u},{v} 在游戏实走格以外。附近可达 {near}')
            route=go(p,(u,v),self.seen);p=u,v
            if not route:continue
            keys.append(route);stops.append([u,v])
        assert len(keys)>=2
        for source in self.index:assert read(source/'request.json')['keys']!=keys,'重复路线'
        i=len(self.index);prior=None
        if i:
            previous=self.index[-1]
            prior=proof(previous/'returned.json')
            if not (previous/'seen.md').is_file():raise RuntimeError('先查看上次所有帧，再用 saw 记录你实际看到的景物')
        ticket=self.w/'requests'/('route%02d.json'%(i+1))
        sent=dict(issued=now(),operator=self.name,waypoints=way,keys=keys,prior=prior)
        if i:sent['seen']=proof(self.index[-1]/'seen.md')
        if ticket.exists():raise FileExistsError(ticket)
        once(ticket,sent)
        folder=self.w/('run%02d'%(i+1))
        frames=play(folder,self.checkpoint,keys,author=self.name)
        once(folder/'request.json',sent)
        rows=read(folder/'walk.json')
        stack(folder,rows)
        returned=dict(finished=now(),walk=proof(folder/'walk.json'),session=proof(folder/'session.json'),events=proof(folder/'events.json'),
                 frames=[it['sha256'] for it in rows],sheets=[proof(q) for q in sorted(folder.glob('frames*.png'))])
        once(folder/'returned.json',returned)
        print('进程',read(folder/'session.json')['pid'],'初始格与各停步点',[(a['map'],a['u'],a['v'])for a in frames])
        if any(expect and expect!=[j['u'],j['v']]for expect,j in zip(stops,frames[1:])):print('出现剧情或碰撞，看实际返回。')
    def saw(self,text):
        assert not self.lock.exists() and len(text.strip())>=10
        path=self.index[-1]
        assert (path/'returned.json').is_file()
        with (path/'seen.md').open('x',encoding='utf8',newline='\n')as f:f.write(text.strip()+'\n')
        once(path/'read.json',dict(time=now(),operator=self.name,notes=proof(path/'seen.md')))
    def freeze(self):
        assert not self.lock.exists() and len(self.index)>=2
        f=self.w/'blind.md'
        assert len(f.read_text('utf-8-sig').strip())>=60
        turns=[];routes=[]
        for i,path in enumerate(self.index):
            name=str(i) if i<3 else '2.'+str(i-2)
            after=str(i+1) if i<2 else '2.'+str(i-1)
            g=read(path/'request.json')
            res=read(path/'returned.json')
            actual=read(path/'walk.json')
            seen=read(path/'read.json')
            assert seen['notes']==proof(path/'seen.md')
            assert res['walk']==proof(path/'walk.json')
            assert res['session']==proof(path/'session.json')
            assert [s['sha256']for s in actual]==res['frames']
            assert len({(s['map'],s['x'],s['y'])for s in actual})>=3
            assert all(sha(path/z['frame'])==z['sha256']for z in actual)
            sess=read(path/'session.json')
            assert sess['game']==self.start['game']and sess['checkpoint']==self.start['checkpoint']['sha256']
            assert sess['operator']==self.name and sess['commands'][1:]==[f"G{a}...."for a in g['keys']]
            assert g['issued']<=sess['start']<=res['finished']<=seen['time']
            if i:assert read(self.index[i-1]/'read.json')['time']<=g['issued']
            turns.append(dict(turn=name,request=sha(path/'request.json'),result=sha(path/'returned.json')))
            routes.append(dict(keys=g['keys'],issuedAt=name,reviewedAt=after,returned=res['frames']))
        turns.append(dict(turn=after,request=sha(path/'returned.json'),result=sha(path/'read.json')))
        turns.append(dict(turn='3',request=sha(self.w/'start.json'),result=sha(f)))
        once(self.lock,dict(time=now(),turns=turns,routes=routes,blind=proof(f),game=self.start['game'],start=proof(self.w/'start.json')))
        print('已锁定实机观察与回帧',sha(f))
    def verify(self):
        bag=read(self.lock)
        assert bag['start']==proof(self.w/'start.json') and bag['blind']==proof(self.w/'blind.md') and bag['game']==self.start['game']
        assert len(self.index)==len(bag['routes'])
        for i,path in enumerate(self.index):
            assert bag['turns'][i]['request']==sha(path/'request.json')and bag['turns'][i]['result']==sha(path/'returned.json')
            assert read(path/'read.json')['notes']==proof(path/'seen.md')
            assert read(path/'returned.json')['walk']==proof(path/'walk.json')
        return bag
if __name__=='__main__':
    name,cmd,*rest=sys.argv[1:]
    ticket=Blind(name)
    if cmd=='map':ticket.intro()
    elif cmd=='game':ticket.game(rest)
    elif cmd=='saw':ticket.saw(' '.join(rest))
    elif cmd=='lock':ticket.freeze()
    else:raise KeyError(cmd)
