from shared import *
import layout as old_layout
from layout import windows,parse,C,shots
from playwright.sync_api import sync_playwright
import base64
# Design in a 1280 by 720 world. View changes move subjects and set together.
def storyboard():
    data=old_layout.layout()
    def change(k,i,poses):
        data[k][i]['actors']=parse(poses)
    def insert(k,pos,poses,beat,view=None):
        a,b=windows[k]; t=round((a+(b-a)*pos)*30)/30
        assert all(abs(f['t']-t)>.25 for f in data[k]), (k,t)
        f=deepcopy(max((s for s in data[k] if s['t']<t),key=lambda s:s['t']))
        f.update(t=round(t,7),beat=beat,actors=parse(poses))
        if view:f['view']=view
        data[k].append(f);data[k].sort(key=lambda f:f['t'])
    change('1.25',0,'1,530,404,.77,impact')
    change('1.25',1,'1,597,664,.76,fall')
    change('1.25',2,'1,501,650,.96,stretchUp')
    change('1.25',3,'1,497,643,1.03,stretchUp;20,973,675,-1.29,offer')
    change('1.25',4,'2,325,566,.99,pan;1,502,319,.87,lie')
    change('1.2',0,'2,327,575,1.02,pan;1,506,318,.87,lie')
    change('1.3',0,'2,327,575,1.02,pan;1,609,493,-1.01,sit')
    change('1.3',1,'2,321,583,1.04,pan;1,651,596,-1.04,slip')
    change('1.4',0,'2,325,604,1.10,pan;1,682,624,-1.13,seat')
    change('1.5',0,'2,309,610,1.10,pan;1,700,624,-1.12,kneel')
    change('1.7',0,'2,371,604,1.07,wood;1,754,632,-1.16,kneel')
    change('1.7',1,'2,378,608,1.10,wood;1,751,633,-1.18,bow')
    for k in ['1.9','1.10','1.11','1.12','1.13','1.14']:
        for i,f in enumerate(data[k]):
            for a in f['actors']:
                a[1:4]=[760,648,-1.20] if a[0]==1 else [458,635,1.11]
    for k in ['1.11','1.12']:
        for f in data[k]:
            for a in f['actors']:
                if a[0]==2:a[-1]='low'
    change('1.16',0,'2,381,639,1.15,scold;1,755,649,-1.22,duck')
    change('1.17',0,'1,756,645,-1.2,shy;2,388,638,1.15,pan')
    change('1.21',0,'1,697,617,-1.07,kneel')
    change('1.22',0,'1,815,595,1.05,towel')
    for k in ('2.1',):
        change(k,0,'16,372,594,.84,rope;18,925,593,-.83,rope;17,648,522,.71,jump')
        change(k,1,'16,372,594,.84,rope;18,925,593,-.83,rope;17,649,595,.71,walk')
    for k in ['2.2','2.7','2.19','4.5','5.3']:
        data[k][0]['background']=6
        a=data[k][0]['actors'][0]
        a[1:4]=[718,403,.59] if k!='2.2' else [477,319,.51]
    for k in ['2.9','2.10','2.11','2.12','2.13','2.14','2.15','2.16','2.17']:
        for f in data[k]:
            for a in f['actors']:
                a[1:4]=([436,636,1.13] if k!='2.17' else [537,644,1.15]) if a[0]==1 else [804,634,-1.17]
    change('2.20',0,'6,696,456,-.48,seat;2,918,585,-.92,ask;1,344,600,.97,walk')
    change('4.11',0,'5,589,632,1.11,sit;4,897,631,-1.1,wait;1,260,619,1.07,tray')
    change('4.11',1,'5,589,632,1.11,sit;4,897,631,-1.1,wait;1,275,649,1.08,bow')
    change('4.14',0,'5,605,641,1.15,sit;4,941,635,-1.12,wait;1,295,641,1.15,boast')
    # Keep a single axis for the seated guest and the door. Change scale with the lens.
    for k,fset in data.items():
        for i,f in enumerate(fset):
            for a in f['actors']:
                n,x,y,z,p=a
                if k.startswith('3.') or k in ('2.21','2.22','5.5','5.6','5.7','5.8','5.9','6.1','6.2','6.3','6.4','6.5','6.6','6.7','6.8','6.9'):
                    if n==6 and p not in ('kneel','walk'):
                        a[1:4]=[847,631,-1.24]
                    elif n==1:
                        a[1:4]=[421 if k in ('5.6','5.7','5.8','5.9') else 376,640,(1 if z>0 else -1)*1.14]
                if k=='4.7' and n==1:a[3:]=[1.05,'ask']
                if k=='4.7' and n==2:a[-1]='pan'
                if k=='6.7' and i==1 and n==6:a[1:4]=[847,627,-1.19]
                if k=='6.7' and i==2 and n==6:a[1:4]=[865,607,.99]
    # Time these inserts to breaths, replies and changes of intention in the original mix.
    extra=[
    ('1.23',.15,'1,298,622,1.09,cast','应声',[518,370,1.4]),
    ('1.23',.52,'1,251,600,.83,point','石开',[780,470,1.65]),
    ('1.24',.044,'1,458,594,.98,sprint','蹬地',[474,474,1.38]),
    ('1.24',.128,'1,584,488,1.00,land','收膝',[652,408,1.22]),
    ('1.24',.28,'1,652,544,.97,brace','压低重心'),
    ('1.24',.62,'1,878,389,.34,ride','掠过山巅'),
    ('1.24',.81,'1,589,506,.68,soar','洞口'),
    ('1.25',.23,'1,442,658,.79,kneel','落地'),
    ('1.25',.7,'1,497,648,1.05,stretchUp;20,885,670,-1.35,offer','拦住',[747,319,1.36]),
    ('1.2',.44,'2,326,581,1.04,pan;1,509,315,.87,lie','抓了个空',[591,300,1.66]),
    ('1.4',.46,'2,327,611,1.12,pan;1,689,628,-1.11,seat','认出婶婶',[561,375,1.43]),
    ('1.6',.53,'2,318,612,1.08,pan;1,713,623,-1.1,kneel','木剑露出',[611,518,1.73]),
    ('1.7',.31,'2,373,607,1.09,wood;1,752,632,-1.16,kneel','循剑看他',[485,353,1.43]),
    ('1.8',.54,'2,460,639,1.11,dust;1,757,645,-1.19,shy','替他掸肩',[636,306,1.68]),
    ('1.10',.49,'1,760,648,-1.20,shy;2,458,635,1.11,fold','笑意收住',[484,260,1.87]),
    ('1.12',.76,'1,760,648,-1.20,listen;2,458,635,1.11,low','听见风声',[718,295,1.64]),
    ('1.13',.79,'2,458,635,1.11,offer;1,760,648,-1.20,low','捏住袖角',[619,308,2.08]),
    ('1.14',.55,'2,458,635,1.11,low;1,760,648,-1.20,ask','等她回答',[643,304,1.67]),
    ('1.15',.33,'2,343,635,1.11,pan;1,759,640,-1.19,draw','腰间空空',[706,390,1.75]),
    ('1.17',.55,'1,756,645,-1.2,shy;2,388,638,-1.15,pan','门外有客',[525,331,1.25]),
    ('1.19',.49,'1,602,598,1.06,kneel','偷看暗门',[738,478,1.47]),
    ('1.21',.51,'1,689,616,-1.05,kneel','把楔子塞回',[520,514,1.82]),
    ('1.22',.6,'1,939,599,.97,walk','出门'),
    ('2.2',.52,'1,615,357,.55,walk','寻声'),
    ('2.7',.56,'2,829,468,.72,walk','转下楼梯'),
    ('2.12',.5,'3,804,634,-1.17,point;1,436,636,1.13,bow','等他点头',[497,308,1.67]),
    ('2.14',.58,'3,804,634,-1.17,money;1,436,636,1.13,offer','交到掌心',[627,321,1.91]),
    ('2.17',.42,'1,541,640,1.15,money','铜钱坠手',[650,345,1.72]),
    ('2.19',.58,'1,835,477,.71,walk','朝楼下去'),
    ('3.1',.48,'6,847,631,-1.24,seat;1,422,642,1.14,pause','一步之差',[600,514,1.68]),
    ('3.5',.56,'6,847,631,-1.24,seat;1,374,642,1.14,ask','回望门槛',[555,374,1.33]),
    ('3.9',.42,'6,847,631,-1.24,seat;1,378,639,-1.14,look','想到后厨',[426,286,1.55]),
    ('4.3',.55,'5,454,633,1.14,stretch;4,909,636,-1.1,sit','看向门外',[780,353,1.35]),
    ('4.5',.48,'1,841,477,.72,run','下楼'),
    ('4.7',.54,'2,756,603,-1.03,pan;1,358,630,1.11,ask','挑中一盘',[624,443,1.39]),
    ('4.8',.6,'1,732,646,-1.13,pot','望向门外',[629,366,1.54]),
    ('4.12',.52,'5,569,636,1.13,cup;4,924,631,-1.1,sit;1,282,635,1.11,towel','皱眉',[601,404,1.55]),
    ('4.16',.53,'5,641,622,1.08,sit;4,939,630,-1.09,sit;1,299,632,1.1,bow','扣盖',[475,443,1.74]),
    ('5.1',.48,'4,880,629,-1.1,sit;5,411,623,1.17,offer','撕下鸡腿',[633,454,1.49]),
    ('5.3',.51,'1,832,467,.72,pot','藏住壶'),
    ('5.5',.58,'1,396,641,1.14,pot;6,847,631,-1.24,beg','循着香气',[739,408,1.51]),
    ('5.6',.30,'1,409,640,1.14,pot;6,847,631,-1.24,beg','揭盖',[566,407,1.56]),
    ('5.7',.60,'1,421,640,1.14,reach;6,847,631,-1.24,drink','来不及拦',[644,364,1.41]),
    ('5.9',.75,'1,421,640,1.14,invert;6,847,631,-1.24,seat','等不到第二滴',[582,390,2.06]),
    ('6.1',.49,'1,378,641,1.14,pot;6,847,631,-1.24,beg','比个大圈',[740,414,1.44]),
    ('6.2',.54,'1,489,639,1.12,kneel;6,847,631,-1.24,seat','放在门槛',[593,520,1.65]),
    ('6.6',.51,'1,425,639,1.14,ask;6,847,631,-1.24,seat','当了真',[526,337,1.48]),
    ('6.7',.21,'6,847,631,-1.24,seat;1,386,641,-1.14,shy','回头看柜台',[620,366,1.2]),
    ('6.7',.585,'6,852,621,-1.13,bow;1,376,641,-1.14,listen','扶柱而起'),
    ('6.9',.48,'1,524,618,1.09,look','只剩空壶',[655,478,1.62])]
    for row in extra:insert(*row)
    for k,fs in data.items():
        for i,f in enumerate(fs):
            f['number']=i
            # Bind each cut to the actual subjects placed in that drawing.
            f['inks']={str(a[0]):old_layout.C[a[0]] for a in f['actors']}
            f['layout']=f['cam']
            if 'view' not in f:
                if k in ['1.9','1.10','1.12','1.14','1.16','2.9','2.10','2.11','2.13','2.15','3.3','3.4','3.6','3.8','6.3','6.5']:
                    f['view']=[(552 if i or k in ['1.9','2.11','2.15'] else 696),360 if k.startswith(('3.','6.')) else 303,1.35 if k.startswith(('3.','6.')) else 1.48]
                elif k in ['1.13','1.11','1.15','1.17','2.12','2.16','6.1','6.2'] and i>0:f['view']=[614,349,1.35]
                else:f['view']=[640,360,1]
            if k=='5.7' and not f['beat']:f['view']=[724,387,1.25 if not i else 1.55]
            if k=='5.9' and i==1:f['view']=[625,366,1.4]
            if k in ['1.25','1.2'] and f['background']==28 and not i:f['view']=[620,337,1.11]
            if k=='6.7' and i==len(fs)-1:f['actors'][-1][3]=-1.14
            for a in f['actors']:
                if k in ('1.8','1.9','1.10') and a[0]==2 and (i or k!='1.8'):a[1]=525;a[-1]='dust'
                if k=='5.8' and f['pot'].startswith('共') and a[0]==1:a[-1]='pour'
                if k in ('2.14','2.15'):a[1]=469 if a[0]==1 else 776
                if k in ('2.2','2.7','2.19','4.5','5.3'):
                    a[2]=round(247+(a[1]-452)*.50)
                    a[3]=abs(a[3])
                if k=='1.2' and a[0]==1 and i:a[2]=302
                if k=='1.25' and a[0]==1 and f['beat']=='撞壁':a[2]=384
            if k=='1.23' and f['beat']=='石开':f.update(actors=[],inks={},insert=True)
            alt={'收膝':[625,346,1.16],'紫袖':[680,355,1.06],'拦住':[729,333,1.31],'抓了个空':[606,310,1.44],'捏住袖角':[613,315,1.75]}
            if f['beat'] in alt:f['view']=alt[f['beat']]
            if k in ['1.6','1.15','1.21','3.1','3.9','4.7','4.12','4.16','5.1','5.5','5.6','5.9','6.1','6.9'] and i>0:
                if f['beat'] in ('木剑露出','把楔子塞回','一步之差','腰间空空','等不到第二滴'):
                    f['insert']=True
                    if f['beat']=='等不到第二滴':f['view']=[606,375,2.23]
                    if f['beat']=='木剑露出':f['view']=[612,550,2.12]
                    if f['beat']=='腰间空空':f['view']=[670,409,1.99]
                else:f['view']=[min(max(f['view'][0],534),687),341,1.255]
            if k=='5.7' and i:f['view']=[690,359,1.42]
            if k=='4.8':f['view']=[652,336,1.27 if i else 1]
            if k=='4.11' and i:f['view']=[571,396,1.18]
            if k=='6.7' and i in (1,2,3):f['actors'][1][-1]=['turn','low','shy'][i-1]
            if not i:
                if k=='3.9':f['view']=[596,357,1.16]
                if k=='3.4':f['view']=[777,391,1.25]
                if k=='3.6':f['view']=[675,350,1.12]
                if k=='6.1':f['view']=[662,331,1.17]
                if k=='6.5':f['view']=[751,395,1.2]
                if k=='6.6':f['view']=[560,334,1.125]
                if k=='5.7':f['view']=[675,362,1.07]
            if k=='5.7' and i==3:f['view']=[601,342,1.27]
            if k=='5.9' and i==2:f['view']=[674,324,1.60]
            f['plate']=str(f['background'])+'-'+str(f['view'])
            if f.get('pot') and k=='5.7' and f['beat']=='来不及拦':f['pot']='道·有酒'
            if k=='6.7':f['seated']=any(a[0]==6 and a[4]=='seat' for a in f['actors'])
            f['referenceUse']='review-only'
    return data

def render(select):
    data=storyboard()
    boards=dest/'_internal/boards'
    boards.mkdir(exist_ok=True,parents=True)
    three=root/'projects/ai_video_management/apps/ui/node_modules/three/build'
    old_data=read(work/'frames.json') if (work/'frames.json').exists() else {}
    from compile_blocks import plate
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
        pg=b.new_page()
        pg.on('pageerror',lambda e:print(e))
        pg.on('console',lambda msg: print(msg.text[:400]) if msg.type=='error' else None)
        def serve(route):
            file=route.request.url.rsplit('/',1)[-1]
            if not file:return route.fulfill(content_type='text/html',body='<script type="module" src="/render.js"></script>')
            assert file in ('three.module.js','three.core.js','render.js'),file
            route.fulfill(content_type='text/javascript',path=(work if file=='render.js' else three)/file)
        pg.route('http://stage.test/**',serve)
        pg.goto('http://stage.test/')
        pg.wait_for_function('!!window.place',timeout=5000)
        for n in {f['background'] for fs in data.values() for f in fs}:
            pg.evaluate("async ([n,url])=>{let im=new Image();im.src=url;await im.decode();window['bg'+n]=im}",[n,'data:image/png;base64,'+base64.b64encode(plate(n).read_bytes()).decode()])
        count=0
        for k,fs in list(data.items()):
            if select and k not in select:
                if k in old_data:data[k]=old_data[k]
                else:data.pop(k)
                continue
            for i,f in enumerate(fs):
                fp=boards/('s%s_st%s_%02d.png'%(*k.split('.'),i+1))
                encoded,trace=pg.evaluate('f=>window.place(f)',f)
                fp.write_bytes(base64.b64decode(encoded))
                f['image']=rel(fp)
                f['anchors']=trace
                count+=1
                if count%36==0:print(count,flush=True)
        b.close()
        save(work/'frames.json',data)
        print('rendered',count,flush=True)
if __name__=='__main__':render(sys.argv[1:])
