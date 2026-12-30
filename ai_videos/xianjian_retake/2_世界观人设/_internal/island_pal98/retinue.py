"""遇袭的静态位置单列并默认隐藏。脚底、坐骨、墙柱和部件间隙由实际重开网格复验。"""
from niche import *
from supports import cast_visible
from collections import Counter

def actual(objects):
    dg=bpy.context.evaluated_depsgraph_get();v=[];f=[];owners=[]
    for o in objects:
        if o.type!='MESH':continue
        ob=o.evaluated_get(dg);g=ob.to_mesh();g.calc_loop_triangles()
        start=len(v);v.extend(ob.matrix_world@x.co for x in g.vertices)
        f.extend(tuple(start+i for i in tri.vertices)for tri in g.loop_triangles)
        owners.extend([o.name]*len(g.loop_triangles));ob.to_mesh_clear()
    if not f:raise ValueError('空碰撞集')
    return v,BVHTree.FromPolygons(v,f,all_triangles=True),owners
def contact(verts,surf):
    samples=[];miss=0
    for p in verts:
        if p.z>.38:continue
        a=surf.ray_cast((p.x,p.y,.55),(0,0,-1),.69)[0]
        if a is None:miss+=1;continue
        samples.append((p.z-a.z,list(p),list(a)))
    if not samples:raise ValueError(('无地面承托',list(verts[0])))
    delta,pos,base=min(samples)
    return dict(z=delta,point=pos,floor=base,samples=len(samples),shadow=miss)
def seats(s,m):
    old=objects(s,'aftermath.wounded')
    W=Work(old[0].users_collection[0],'aftermath.wounded')
    skin=s.objects['北侧头部'].material_slots[0].material
    robe=s.objects['膝下'].material_slots[0].material
    remove=[o for o in old if not o.name.startswith('杖断段')]
    bpy.data.batch_remove(ids=remove)
    data=[]
    for j,(x,y)in enumerate([(-.112,20.919),(.638,20.879)]):
        shift=-1 if j==0 else 1
        name='北侧坐姿 '+str(j+1)
        def at(dx,dy,z):return (x+dx,y+dy,z)
        def ball(label,pt,r,mat=robe,rot=(0,0,0)):
            o=W.ell(name+' · '+label,pt,r,mat,rot,n=24,l=14);o['人位']=j+1;return o
        def limb(label,pts,r,mat=robe):
            o=W.tube(name+' · '+label,pts,r,mat,n=14);o['人位']=j+1;return o
        # 两位重心落在骨盆与双脚围成的支承区内，轻微向中间倾身。
        hip=at(0,0,.116)
        ball('骨盆',hip,(.177,.14,.116))
        waist=at(-shift*.018,.014,.287);shoulder=at(-shift*.046,.047,.553)
        ball('腰',waist,(.139,.11,.177),robe,(-.081,-shift*.045,0))
        ball('上身',at(-shift*.032,.023,.442),(.174,.119,.231),robe,(-.08,-shift*.062,0))
        ball('双肩',shoulder,(.214,.102,.09),robe,(0,-shift*.081,0))
        limb('颈',[shoulder,at(-shift*.073,-.006,.708)],[.079,.071],skin)
        ball('头部',at(-shift*.077,-.039,.767),(.099,.103,.132),skin,(.207,-shift*.163,0))
        ball('眉心',at(-shift*.08,-.139,.772),(.033,.016,.019),robe)
        for d in (-1,1):
            label='左'if d==1 else '右'
            knee=at(d*.137,-.378,.303 if d*shift<0 else .229)
            ankle=at(d*.179,-.721,.084)
            limb(label+'大腿',[at(d*.086,-.017,.122),knee],[.094,.08])
            ball(label+'膝',knee,(.085,.083,.086))
            limb(label+'小腿',[knee,at(d*.16,-.498,.17),ankle],[.076,.074,.046])
            ball(label+'足',at(d*.177,-.78,.059),(.067,.132,.059),robe)
            arm=at(d*.197-shift*.045,.032,.559)
            if d==shift:
                elbow=at(d*.252,-.079,.343);hand=at(d*.263,-.192,.097)
                ball(label+'掌',at(d*.264,-.229,.048),(.046,.091,.048),skin)
            else:
                elbow=at(d*.221,-.201,.397);hand=at(d*.114,-.394,.403)
                ball(label+'掌',at(d*.102,-.419,.392),(.048,.08,.037),skin)
            limb(label+'上臂',[arm,elbow],[.067,.059]);ball(label+'肘',elbow,(.062,.062,.061))
            limb(label+'前臂',[elbow,hand],[.058,.041])
        data.append(dict(actor=j+1,pelvis=hip,shoulder=shoulder,anchor=[x,y],pose='靠坐，外掌、坐骨与双足承重'))
    m['北墙坐姿']=data
    bpy.context.view_layer.update()
def resting(s,m,adjust=True):
    result={}
    with cast_visible(s):
        if adjust:
            seats(s,m)
            for o in objects(s,'aftermath.rest'):
                if o.name.split('.')[0]=='松青替身 1':o.location.y-=.422
            m['extras'][0][3]=round(m['extras'][0][3]-.422,5)
            m['倒地校正']='仅一号替身向南移 0.422 米，保留间隔朝向和对应事件号 103,53，脚边避开铜炉。'
            bpy.context.view_layer.update()
        groups=grouped(s)
        actors={str(j):[o for o in groups['aftermath.rest']if o.name.split('.')[0]=='松青替身 '+str(j)]for j in range(1,7)}
        actors.update({'坐'+str(j):[o for o in groups['aftermath.wounded']if o.get('人位')==j]for j in (1,2)})
        actors['断杖']=[o for o in groups['aftermath.wounded']if o.name.startswith('杖断段')]
        assert all(len(actors[str(j)])==12 for j in range(1,7))
        ground=surface([o for tag in ('palace.floor','palace.rug')for o in groups[tag]if o.type=='MESH'])
        obstacles={key:actual(groups['palace.'+key])for key in ('pot','kneel','walls','doors','relic','table')}
        for key,objs in actors.items():
            assert objs,key
            if adjust:
                for selection in ([[o]for o in objs]if key=='断杖'else[objs]):
                    v=actual(selection)[0]
                    old=contact(v,ground)
                    assert abs(old['z'])<.058,(key,old)
                    for o in selection:o.location.z+=.00019-old['z']
                bpy.context.view_layer.update()
            points,tree,index=actual(objs)
            info=result[key]=dict(count=len(objs),envelope=bounds(objs),base=contact(points,ground),meshContacts={},collisions={},clearance={})
            assert abs(info['base']['z'])<.00084,(key,info['base'])
            if key.startswith('坐'):
                for ob in objs:
                    if ob.name.endswith(('足','骨盆'))or '掌'in ob.name and ob.location.z<.12:
                        c=contact(actual([ob])[0],ground)
                        info['meshContacts'][ob.name]=c
                        assert abs(c['z'])<.0015,(ob.name,c)
            for name,(vv,tr,ids)in obstacles.items():
                overlap=tree.overlap(tr)
                if overlap:
                    info['collisions'][name]=dict(count=len(overlap),parts=Counter(index[i]+' / '+ids[k]for i,k in overlap))
                info['clearance'][name]=round(min(tr.find_nearest(p)[-1]for p in points),6)
            obstacles[key]=(points,tree,index)
            print('坐卧',key,'承重',round(info['base']['z'],5),'最近障碍',min(info['clearance'].items(),key=lambda t:t[1]),'交叠',str(info['collisions'])[:185],flush=True)
        assert all(not a['collisions']for a in result.values())
    return result
