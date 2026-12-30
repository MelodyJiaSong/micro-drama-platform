"""长桥及门前共景。保留旧有落地位置、树顶分叉数与枝条端点；几何细节依照外景定装推断。"""
import sys,os,random,math,json,hashlib
from math import cos,sin,pi,exp
sys.path.insert(0,os.path.dirname(__file__))
import bpy
from mathutils import Vector as V,Matrix
from crown_census import Z,X,groups,branch,pt
from levels import load,persist,D
from collections import Counter
Y=V((0,1,0))
def basis(axis):
    x=axis.cross(Z if abs(axis.z)<.91 else X).normalized()
    return x,axis.cross(x).normalized()

def radial(a):
    return V((cos(a),sin(a),0))

class Arbor:
    def __init__(self,wood,foliage=None):
        self.verts=[];self.faces=[];self.mat=[];self.mats=[wood] + ([foliage]if foliage else [])
        self.leaf_count=0
    def replace(self,o,kind):
        assert self.verts and self.faces and len(self.mat)==len(self.faces)
        assert not o.modifiers and not o.constraints
        old=o.data
        inv=o.matrix_world.inverted()
        me=bpy.data.meshes.new(kind+' · '+o.name)
        me.from_pydata([inv@p for p in self.verts],[],self.faces)
        for mat in self.mats:me.materials.append(mat)
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        me.polygons.foreach_set('material_index',self.mat)
        me.update()
        o.data=me
        for j,m in enumerate(self.mats):
            o.material_slots[j].link='DATA';o.material_slots[j].material=m
        if old.users==0:bpy.data.meshes.remove(old)
    def tube(self,centres,radii,n=5,rough=0,phase=0):
        L=len(centres)
        start=len(self.verts)
        for i,(c,r)in enumerate(zip(centres,radii)):
            d=(centres[min(i+1,L-1)]-centres[max(i-1,0)]).normalized()
            if not i:x,y=basis(d)
            else:x=(x-d*d.dot(x)).normalized();y=d.cross(x)
            for q in range(n):
                phi=q*2*pi/n
                flutes=(.74*sin(4*phi+phase+i*.053)+.53*cos(7*phi-phase+i*.067)+.32*sin(11*phi+i*.39-phase))
                rad=r*(1+rough*flutes) if rough else r
                self.verts.append(c+(x*cos(phi)+y*sin(phi))*rad)
            if i:
                f=start+i*n
                for q in range(n):
                    j=f+q;h=f+(q+1)%n
                    self.faces.append((j-n,h-n,h,j))
        self.faces.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(f,f+n))])
        self.mat.extend([0]*((L-1)*n+2))
    def leaf(self,p,d,side,L,width,fold):
        # 叶柄根点直接取自小枝中心线。叶面沿中脉的两对脉位形成扭面，叶尖下垂。
        a=len(self.verts);axis=d.normalized()
        h=(side-axis*axis.dot(side)).normalized();v=axis.cross(h).normalized()
        if v.z<0:h=-h;v=-v
        self.verts.extend((p,p+axis*(L*.28)-h*(width*.76)-v*(fold*.37),
                       p+axis*(L*.37)+v*(fold*.83),p+axis*(L*.28)+h*(width*.96)-v*(fold*.45),
                       p+axis*(L*.70)-h*(width*.93)-v*(fold*.57),
                       p+axis*(L*.69)+v*(fold*.46),p+axis*(L*.72)+h*(width*.79)-v*(fold*.36),
                       p+axis*L-v*(fold*1.6)))
        self.faces.extend([(a,a+1,a+2),(a,a+2,a+3),(a+1,a+4,a+5,a+2),(a+2,a+5,a+6,a+3),(a+4,a+7,a+5),(a+5,a+7,a+6)])
        self.leaf_count+=1;self.mat.extend([1]*6)
    def stem(self,a,b,r,rr,jitter,n,rng):
        delta=b-a;d=delta.normalized();x,y=basis(d)
        f=rng.uniform(-pi,pi);j=(x*cos(f)+y*sin(f))*jitter*delta.length
        guide=[a,a.lerp(b,.47)+j,b]
        self.tube(guide,[r,.56*(r+rr),rr],n)
        return guide

def line(G,t):
    if t<.5:return G[0].lerp(G[1],2*t)
    return G[1].lerp(G[2],2*t-1)
def high_branch(o,a,b,r0,r1,order,rng,mt):
    # 保留与主干连接的中心点和有效直径，侧枝用同一条缓弧上的小曲率差分打散等距感。
    v=b-a;d=v.normalized();x,y=basis(d);f=rng.uniform(-pi,pi)
    major=order==0;parent=order in (1,4,7)
    major_amp=(.039 if major else .085 if parent else .115)
    amp=major_amp*rng.uniform(.4,1.28)*v.length
    sway=(x*cos(f)+y*sin(f))*amp;swirl=d.cross(sway)*rng.uniform(.11,.5)
    curve=[];rad=[]
    n=36 if major else 23 if parent else 15
    for z in range(n+1):
        t=z/n
        center=a.lerp(b,t)+sway*(sin(pi*t)*(.77+.22*cos(1.6*pi*t+f)))+swirl*sin(3*pi*t)
        w=r0*(1-t)+r1*t
        collar=(.46 if major else .164)*exp(-11*t)+(.146 if parent or major else .023)*exp(-(1-t)*16)
        w*=1+collar+.034*sin(pi*4*t+f)+.029*cos(6*pi*t+f)
        curve.append(center);rad.append(w)
    c=Arbor(mt);c.tube(curve,rad,36 if major else 21 if parent else 15,.092 if major else .066,f)
    c.replace(o,'枝领与纵棱');return curve
def graft(c,seed,guide,rng,scale,bearing,flank,lower=False):
    # 每一串伸长枝带有侧生叶芽。小枝与母枝共用实际出芽点。
    u=rng.uniform
    def safe(p):
        p.z=max(p.z,2.525)
        p.y=min(p.y,7.472)
        if flank==0:
            p.y=min(p.y,-1.309)
        elif flank*p.x<7.617:
            p.x=flank*(7.617+.269*abs(7.617-flank*p.x))
        return p
    arm=(guide[-1]-guide[0]).normalized()
    angle=bearing+rng.uniform(-.16,.16)
    swing=radial(angle)
    a=guide[seed]
    vec=(swing*u(.4,1.2)+arm*u(.12,.49)+Z*u(-.56,.43)).normalized()
    b=safe(a+vec*u(.595,1.55)*scale)
    if (b-a).length<.14:b=safe(a+Z*.313)
    G=c.stem(a,b,.0257*scale,.0079*scale,.106,7,rng)
    for i in range(rng.choice([6,7,8])):
        phi=angle+i*2.399963+u(-.21,.21)
        n=radial(phi)
        start=line(G,u(.127,.206)+.104*i)
        d=(n+Z*u(-.73,.98)+vec*.648).normalized()
        end=safe(start+d*u(.243,.674)*scale)
        if (end-start).length<.07:end=safe(start+Z*.199)
        H=c.stem(start,end,.0081*scale,.0029*scale,.074,5,rng)
        for r in range(3):
            phi+=2.284+u(-.31,.31)
            q=line(H,u(.23,.37)+.308*r)
            out=(d*.627+radial(phi)+Z*u(-.74,.36)).normalized()
            w=safe(q+out*u(.16,.324)*scale)
            if (w-q).length<.051:w=safe(q+Z*.176)
            I=c.stem(q,w,.00335*scale,.00163*scale,.039,4,rng)
            N=rng.randrange(6,11)
            tone=u(.85,1.22)
            for j in range(N):
                th=(j+1)/(N+.28)
                base=line(I,th)
                phi2=phi+2.4*j+u(-.36,.36)
                d2=(out*.59+radial(phi2)+Z*u(-.54,.53)).normalized()
                side=V((-sin(phi2),cos(phi2),u(-.364,.364))).normalized()
                L=u(.118,.204)*tone*(1-.206*th)
                c.leaf(base,d2,side,L,L*u(.159,.293),L*u(.056,.132))

def edge(s):
    result=Counter();finger=hashlib.sha256()
    for tree,T,F in groups(s):
        rng=random.Random(131627+tree*47581)
        nodes=[branch(o)for o in T]
        leads=[];mid=[]
        for i,(a,b,r0,r1)in enumerate(nodes):
            parents=[((a-u[1]).length,j)for j,u in enumerate(nodes)if i!=j]
            if i:
                d,j=min(parents)
                assert d<.018,(i,d,j)
                mid.append(j)
            if not any((b-w[0]).length<.035 for j,w in enumerate(nodes)if i!=j):
                leads.append(i)
        assert len(leads)==6 and len(set(mid))==4,(tree,leads,mid)
        wood=T[0].material_slots[0].material
        arcs=[]
        for i,o in enumerate(T):
            arc=high_branch(o,*nodes[i],i,rng,wood)
            arcs.append(arc);result['梢干']+=1
            finger.update(json.dumps([pt(v)for v in arc],separators=(',',':')).encode())
        for j,tip in enumerate(leads):
            phase=rng.uniform(-pi,pi)
            # 将原树梢上分布的七簇叶片变成真实连接的伸长枝，保留各簇不同的叶色。
            crown=rng.uniform(.846,1.289)
            for m,o in enumerate(F[j*7:j*7+7]):
                leaf=o.material_slots[0].material
                cell=Arbor(wood,leaf)
                line0=arcs[tip]
                r=1 if m==6 else rng.uniform(.202,.461)+.105*m
                seed=round((len(line0)-1)*r)
                a=line0[seed]
                flank=0 if a.y<-1.335 and abs(a.x)<8.2 else (1 if a.x>0 else -1)
                graft(cell,seed,line0,rng,crown,phase+2.399963*m,flank)
                result['新梢']+=1;result['叶片']+=cell.leaf_count
                finger.update(json.dumps([pt(cell.verts[n]) for n in (0,len(cell.verts)//2,-1)],separators=(',',':')).encode())
                cell.replace(o,'水月树冠')
        result['树根']+=1
        if tree%6==5:print('树根',tree+1,'叶片',result['叶片'],flush=True)
    assert result['梢干']==240 and result['新梢']==1008
    bpy.context.view_layer.update()
    return dict(**result,抽样定位=finger.hexdigest())
def south(s,m,k,leafsource):
    # 岸树接缝与木干修整的前143个落点一致。每簇连接到桃木轴心，叶片最低点在测量净高外。
    same=m.get('岸树接缝',m.get('木干修整',[]))
    if not same:return dict(说明='门内实例仅精修北岸实景，桥南为远景。')
    measured=json.loads((D/'basin09/lotus_scout.json').read_bytes())['岸树接缝']
    woods={o.name:o for o in s.objects if o.type=='MESH' and o.get('part')=='forest.garden'and o.name.partition('.')[0]=='山桃'}
    assert woods
    bark=next(iter(woods.values())).material_slots[0].material
    audit=[];digest=hashlib.sha256()
    for i,b in enumerate(same[:143]):
        if not b['name'].startswith('山桃'):continue
        assert b['root']==measured[i]['root']and b['tip']==measured[i]['tip']
        base=V(b['root']);tip=V(b['tip'])
        if not (-17<base.x<23 and -65<base.y<-31):continue
        if abs(base.x-3.57)<2.5 and base.y>-48:continue
        parent=woods[b['name']]
        rng=random.Random(1139917+337*i)
        u=rng.uniform;angle=u(-pi,pi)
        skin=leafsource[(treehash(i))%len(leafsource)]
        body=Arbor(bark,skin)
        scale=u(.88,1.33);lean=radial(u(-pi,pi))*u(.163,.532)
        shoot=tip+Z*u(.441,1.352)+lean
        main=body.stem(tip,shoot,.063,.034,.068,9,rng)
        n=rng.randrange(4,9)
        for j in range(n):
            bearing=angle+2.399963*j
            slot=main[2] if j==n-1 else line(main,u(.17,.92))
            vec=radial(bearing)*u(.543,1.641)+Z*u(-.25,1.24)
            end=slot+vec*scale
            G=body.stem(slot,end,.0366,.015,.115,7,rng)
            graft(body,2,G,rng,scale,bearing+u(-.82,.82),0,True)
        assert min(p.z for p in body.verts)>2.14
        # 独立件，保持当前原木与通行碰撞面原样。
        me=bpy.data.meshes.new('桃林新梢')
        obj=bpy.data.objects.new('枝桠 · 长桥桃林 %03d'%i,me)
        parent.users_collection[0].objects.link(obj)
        obj['part']='forest.garden';obj['木干']=parent.name
        obj['支点米']=pt(tip)
        obj.matrix_world=Matrix.Translation(tip)
        body.replace(obj,'春梢')
        audit.append((i,pt(tip),body.leaf_count,pt(shoot)))
        digest.update(json.dumps(audit[-1],separators=(',',':')).encode())
    assert len(audit)>=39,len(audit)
    bpy.context.view_layer.update()
    return dict(桃树=len(audit),叶片=sum(a[2]for a in audit),抽样定位=digest.hexdigest(),支点与枝梢=audit)

def treehash(i):
    return (i*2246822519+16777619)%2147483647

def stone(s,bridge=True):
    # 桥面在倒看桃林方向的反射应有宽窄变化和明显湿边。旧纹理、分块与水面位置原样。
    touched=set()
    if not bridge:return 0
    for o in s.objects:
        if o.type!='MESH' or o.get('part','') not in ('lotus.span','lotus.landing','stonegate.bridge'):continue
        for slot in o.material_slots:
            mt=slot.material
            if not mt or mt in touched or '湿板' not in mt.name:continue
            bs=next((n for n in mt.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if bs is None:continue
            nodes=mt.node_tree.nodes;l=mt.node_tree.links
            r=bs.inputs['Coat Weight'];c=bs.inputs['Coat Roughness']
            if r.is_linked:
                v=nodes.new('ShaderNodeMath');v.operation='MULTIPLY';v.location=(bs.location.x-258,bs.location.y-993)
                l.new(r.links[0].from_socket,v.inputs[0]);v.inputs[1].default_value=.54
                l.new(v.outputs[0],r)
            else:r.default_value*=.54
            if not c.is_linked:c.default_value=.162
            if not bs.inputs['Specular IOR Level'].is_linked:bs.inputs['Specular IOR Level'].default_value=.287
            touched.add(mt)
    return len(touched)

def output(source,ver,key):
    _,m,s=load(source,key)
    census_file=D/'reconciliation'/(source+'_'+key+'_crown.json')
    if census_file.is_file():
        assert json.loads(census_file.read_bytes())['engine']==m['project']
    leaves=[o.material_slots[0].material for _,t,f in groups(s)for o in f]
    colors=list(dict.fromkeys(leaves))
    print('整理宫前枝领与新梢',key,source,'树叶材质',len(colors),flush=True)
    record=edge(s)
    row=south(s,m,key,colors);print('南林',row.get('桃树',0),row.get('叶片',0),flush=True)
    assert row.get('桃树') or key.startswith('shuiyue')
    ct=stone(s,key=='lotus')
    print(key,record,'桥面',ct,flush=True)
    m['长桥南北林冠']=dict(门前=record,桥南=row,石桥湿面=ct,范围='门前树根与原梢端位置不变。补枝领、新梢与叶片。母枝弧度和疏密为摄影推断。')
    from survey_mesh import arbor
    test=arbor(s)
    print('树干穿墙检测',test['candidates'],len(test['hits']),test['hits'][:10],flush=True)
    if test['hits']:raise ValueError('树干或新梢进入建筑')
    dest=D/ver;dest.mkdir(exist_ok=True)
    persist(dest,key,s,m)

if __name__=='__main__':
    src,dst,*instances=sys.argv[sys.argv.index('--')+1:]
    for name in instances:output(src,dst,name)
