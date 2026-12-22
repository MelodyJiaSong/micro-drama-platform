from directions import *
import base64
from playwright.sync_api import sync_playwright
import subprocess
C={1:[38,147,214],2:[238,173,48],3:[119,82,141],4:[56,182,183],5:[126,177,94],6:[168,174,173],16:[200,104,84],17:[248,187,77],18:[67,174,151],20:[160,101,183]}
def parse(a):
    return [[int(n),int(x),int(y),float(z),p]for n,x,y,z,p in [it.split(',') for it in a.split(';')]]
def times():
    R=read(BASE/'preview.json')
    windows={k:[min(i['t'] for i in R['items'] if frame_key(i)==k),max(i['end'] for i in R['items'] if frame_key(i)==k)] for k in shots}
    windows.update({'1.1':[0,3],'1.23':[3,10],'1.24':[10,27],'1.25':[27,windows['1.2'][0]]})
    return windows
windows=times()
def layout():
    data={k:[] for k in shots}
    def add(k,t,actors,beat='',plate=None,cam='mid',pot=''):
        a=parse(actors)
        n=plate or shots[k]['plate']
        inks={str(u[0]):C[u[0]] for u in a}
        f=dict(t=t,actors=a,key=k,inks=inks,beat=beat,plate=str(n)+'-'+cam,cam=cam,background=n)
        if k.startswith('3.') or k in ['5.5','5.6','5.7','5.8','5.9','6.1','6.2','6.3','6.4','6.5','6.6']:
            f.update(seated=all(u[-1] in ['seat','beg','give','drink','sip'] for u in a if u[0]==6),gourd='腰')
        if pot:f.update(pot=pot,grip='右')
        data[k].append(f)
    for k,d in shots.items():
        if k in ('1.1','1.23','1.24','1.25','5.6','5.7','5.8','5.9'):continue
        s,e=windows[k]
        cam='wide' if k in ['1.18','1.19','1.22','2.1','2.2','2.3','2.7','2.19','2.20','3.1','4.1','4.5','5.3','6.8','6.9','6.10'] else 'close' if max(abs(v[3]) for v in parse(d['actors']))>1.48 else 'mid'
        add(k,s,d['actors'],cam=cam)
    for t,beat,loc,pose in [
     (0,'影',88,'1,861,581,-.81,look'),(1.5,'追影',88,'1,825,700,-1.35,turn'),
     (3,'唤剑',88,'1,314,629,1.13,cast'),(5.4,'破石',88,'1,225,563,.79,point'),(8,'回旋',88,'1,965,577,-.93,look'),
     (10,'助跑',88,'1,382,602,.91,run'),(11.35,'跃起',88,'1,555,478,.95,launch'),(12.8,'踏剑',88,'1,621,565,1.09,ride'),
     (13.85,'失衡',88,'1,653,552,1.03,balance'),(15.8,'站稳',89,'1,582,483,.78,ride'),
     (17.7,'加速',89,'1,663,564,1.19,soar'),(19.45,'穿云',89,'1,795,432,.42,ride'),
     (22.55,'俯冲',89,'1,679,524,.96,ride'),(24.8,'入洞',90,'1,455,521,.93,soar'),
     (27,'撞壁',90,'1,730,423,.83,fall'),(28.2,'坠落',90,'1,609,732,.89,fall'),
     (29.7,'伸手',90,'1,687,665,.99,beg'),(31.5,'紫袖',90,'1,704,636,-1.05,seat;20,385,713,1.41,offer'),
     (34.46667,'梦醒',28,'1,777,503,-.91,lie;2,341,662,1.24,scold')]:
        add('1.1' if t<3 else '1.23' if t<10 else '1.24' if t<27 else '1.25',t,pose,beat,loc,'wide')
    for k,t,pose,pot in [
     ('5.6',windows['5.6'][0],shots['5.6']['actors'],'李·有酒'),
     ('5.6',289.38,'1,423,619,1.15,pour;6,811,641,-1.31,beg','李·有酒'),
     ('5.6',290.74,'1,434,667,1.1,pour;6,809,644,-1.27,beg','共·有酒'),
     ('5.7',windows['5.7'][0],'1,367,658,1.13,offer;6,811,648,-1.41,sip','道·有酒'),
     ('5.7',292.49,shots['5.7']['actors'],'道·有酒'),
     ('5.7',293.66,'1,411,677,1.24,reach;6,811,665,-1.46,drink','道·空'),
     ('5.8',windows['5.8'][0],shots['5.8']['actors'],'道·空'),
     ('5.8',295.04,'1,437,674,1.19,pull;6,851,654,-1.32,give','共·空'),
     ('5.9',windows['5.9'][0],shots['5.9']['actors'],'李·空'),
     ('5.9',297.01,'1,452,793,1.57,invert;6,988,765,-1.76,seat','李·空')]:
        add(k,t,pose,pot=pot,cam='close' if t>292 else 'mid')
    for k,portion,a in [
     ('1.3',.57,'2,328,599,1,scold;1,724,583,-1.04,kneel'),
     ('1.7',.6,'2,338,625,1.13,wood;1,766,629,-1.12,bow'),
     ('1.11',.62,'2,352,676,1.23,low;1,787,681,-1.25,listen'),
     ('1.12',.48,'2,442,909,1.94,low;1,1052,904,-1.9,low'),
     ('1.13',.52,'2,353,797,1.56,offer;1,801,796,-1.57,shy'),
     ('1.15',.58,'2,337,642,1.14,scold;1,777,642,-1.16,duck'),
     ('1.20',.6,'1,694,625,-1.09,kneel'),
     ('2.1',.5,'16,370,593,.89,cast;18,931,591,-.78,cast;17,650,587,.68,run'),
     ('2.8',.64,'4,989,523,-.66,idle;5,1103,556,-.81,listen;3,794,706,-1.3,point;1,247,712,1.38,towel'),
     ('3.4',.62,'1,271,675,1.26,look;6,857,691,-1.62,seat'),
     ('3.6',.54,'1,238,793,1.58,shy;6,844,717,-1.79,seat'),
     ('3.8',.57,'1,321,679,1.19,turn;6,854,672,-1.39,beg'),
     ('4.11',.52,'1,301,618,1.07,bow;5,587,663,1.25,cup;4,926,635,-1.09,wait'),
     ('4.15',.47,'1,241,718,1.36,low;5,577,681,1.32,sit;4,924,684,-1.35,sit'),
     ('6.3',.5,'1,209,802,1.57,ask;6,760,742,-1.99,beg'),
     ('6.5',.45,'1,295,712,1.44,ask;6,873,694,-1.63,seat'),
     ('6.7',.42,'6,868,633,-1.33,kneel;1,304,678,-1.25,look'),
     ('6.7',.75,'6,840,572,.9,walk;1,283,701,-1.29,turn'),
     ('6.8',.65,'1,312,641,1.13,turn;6,1051,478,.56,walk')]:
        s,e=windows[k];add(k,round(s+(e-s)*portion,5),a,cam='close' if k.startswith(('1.1','3.')) else 'mid')
    return data
def draw():
    data=layout()
    NEXT.mkdir(parents=True,exist_ok=True)
    folder=NEXT/'_internal/boards';folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pl:
        browser=pl.chromium.launch(channel='chrome',headless=True)
        p=browser.new_page(viewport={'width':1280,'height':720})
        for n in sorted({f['background'] for fs in data.values() for f in fs}):
            p.evaluate("([key,src])=>window[key]=src",['bg'+str(n),'data:image/png;base64,'+base64.b64encode(bg(n).read_bytes()).decode()])
        code=(work/'draw.js').read_text(encoding='utf8')
        for n in [88,90,33]:
            frame=p.evaluate(code,dict(clean=True,background=n,url='bg'+str(n)))
            (bg(n).parent/'views').mkdir(exist_ok=True)
            (bg(n).parent/'views'/'set_v2.png').write_bytes(base64.b64decode(frame))
        for key,frames in data.items():
            for idx,f in enumerate(frames):
                name=folder/('s%s_st%s_%02d.png'%(*key.split('.'),idx+1))
                f['image']=rel(name)
                fp=hashlib.sha256((code+str(f)+sha(bg(f['background']))).encode()).hexdigest()
                cache=work/'cache'/name.stem
                if cache.exists() and cache.read_text()==fp and name.is_file():continue
                body=p.evaluate(code,dict(f,url='bg'+str(f['background'])))
                name.write_bytes(base64.b64decode(body));cache.parent.mkdir(exist_ok=True)
                cache.write_text(fp)
        browser.close()
    save(work/'frames.json',data)
    print(sum(map(len,data.values())))
if __name__=='__main__':draw()

