"""在可达格以外出现灌木，路肩的软草可穿行。以局部群落填补光秃的崖缘。"""
from botany import *
def belts(field,shrub,spade,grass,weed,moss):
    hill=field.key=='hill'
    patches=([ # 中心、半径、数量、灌丛最高米数
      (35.64,-15.06,6.8,3.83,112,1.63),(41.8,-21.11,7,4.4,92,.81),
      (49.84,-17.482,7.56,3.83,97,1.32),(54.4,-26.62,4.7,3.1,53,.796),
      (38.3,-25.17,4.,2.27,47,.75),(46.3,-25.06,4.,1.93,44,.74),
      (61.5,-21.34,5.47,3.49,92,1.94),(65.6,-27.4,4.61,4.7,101,1.52),
      (-61,23.3,2.5,2.9,27,.78),(-2.13,43.675,3.6,2.17,41,.92),
      (-26.85,-12.5,3.,2.35,46,.79),(-24.,-15.48,3.48,2.47,25,1.3),
      (52.1,-29.79,8.88,3.59,86,1.6),(32.,-9.58,10.,6.,151,2.22),
      (42.34,-26.77,3.5,1.86,155,1.81),(47.13,-27.28,3.83,1.762,190,2.45),
      (53.64,-30.77,3.38,3.82,91,2.01),(32.,-30.74,7.34,6.897,156,1.67),
      (37.71,-19.193,4.341,3.443,131,1.337),(33.82,-15.682,7.838,2.83,188,1.48),
      (50.824,-17.26,6.512,4.82,213,2.05),(42.4,-17.21,3.608,5.43,124,.72),
      (57.983,-20.634,4.608,2.438,94,1.331)]
      if hill else [
      (-11.12,9.78,8.63,6.84,67,1.2),(12.81,9.195,6.732,6.7,71,1.44),
      (-4.9,14.53,8.42,4.78,87,1.49),(18.181,-4.487,8.11,3.74,53,.94),
      (0,-12.356,11.768,3.14,66,1.128),(-10.62,-4.04,4.94,2.86,31,.87),
      (1.29,-5.95,7.78,4.6,49,.61),(50,-42.391,5.36,4.73,29,.933),
      (-2.21,16.97,13.48,6.42,117,2.06),(18.131,4.43,6.23,4.034,35,1.9),
      (3.17,-13.393,12.387,3.949,211,1.893),(11.884,-6.398,4.853,2.882,86,1.293),
      (0,21.755,17.164,3.192,276,2.271),(18.441,5.611,4.135,5.824,71,1.902),
      (-15.438,-2.728,3.413,7.614,126,1.082),(22.346,-7.032,6.78,4.223,160,1.526)])
    if hill:
        patches.extend([(9.4,-26.11,11.5,7.8,696,1.69),(12.45,-6.,7.5,8.,401,1.98),
            (36.18,-18.524,3.844,2.738,127,.926),(34.694,-13.026,5.574,4.8,336,2.18),
            (44.619,-17.462,5.4,3.79,277,1.58),(46.818,-27.08,3.7,1.933,207,1.86)])
    r=random.Random(60596)
    group='04 · 草木与山石/临路灌丛'
    number=0
    for cx,cy,sx,sy,count,hi in patches:
        for _ in range(count):
            a=r.uniform(0,tau); d=math.sqrt(r.random())
            x=cx+sx*cos(a)*d;y=cy+sy*sin(a)*d
            if not field.owner(x,y):continue
            z=field.sample(x,y);edge=field.sample(x,y,'d');soil=field.sample(x,y,'w')
            if hill:
                if any(math.hypot(x-p,y-q)<1.12 for p,q in [(46.473,-24.617),(50.222,-24.785),(-2.34,42.12),(-24.96,-12.48),(-61.52,23.55)]):continue
            else:
                if abs(x)<6.57 and -1.12<y<12.27:continue
                if (x+13.94)**2+(y-5.49)**2<.87:continue
                if math.hypot(x-50.12,y+43.5)<1.52:continue
            if soil>.333:continue
            town=hill and x>TOWN[0]+1.04 and abs(y-TOWN[1])<9
            grp='06 · 镇西接景（接镇时关）'if town else group
            if edge>.069 or town:
                family=shrub if r.random()<.77 else spade
                le=min(hi,r.uniform(.56,2.088))*(.74+.46*r.random())
                if edge<.61 and not town:le=min(.556,le)
            else:
                family=r.choices([grass,spade,weed],[.21,.697,.093])[0]
                le=r.uniform(.172,.486)*(.62 if soil>.16 else 1.)
                if hill and soil<.133 and x<41.13 and x>30 and -22.02<y<-16:le*=1.31
            m,h=r.choice(family)
            base=min(le/max(.02,h),2.313)
            dz=abs(field.sample(x+.158,y)-field.sample(x-.158,y)) + abs(field.sample(x,y+.171)-field.sample(x,y-.171))
            if dz>1.2:continue
            w=r.uniform(-.242,.216);tilt=r.uniform(-.438,.452)
            title='岩下稠叶'if le>.34 else '草缘'
            ob=place(m,title,grp,x,y,z-.019-.102*le,r.uniform(0,tau),base,'town_distant' if town else 'soft',1,(w,tilt))
            number+=1
            if edge<.21 or r.random()<.63:continue
            m,h=r.choice(moss)
            place(m,'石阴藓',grp,x,y,z-.014,r.uniform(0,tau),r.uniform(1.31,2.94),'town_distant' if town else 'soft',0, (r.uniform(-.431,.443),r.uniform(-.441,.456)))
    stamp('路旁灌丛',number)
    if not hill:
        r=random.Random(971)
        group='02 · 相邻地形（联看时关）'
        # 庙外视線会穿过交接面，照片内的石脊需要草、灌木和松枝遮挡，交接时整组关闭。
        for j in range(1529):
            x,y=r.uniform(23.37,49.37),r.uniform(-17.42,10.68)
            if field.owner(x,y) or field.sample(x,y,'w')>.25 or field.sample(x,y,'d')>7.52:continue
            a=int((x-field.x0)/field.step);b=int((y-field.y0)/field.step)
            if not (0<=b<field.kind.shape[0] and 0<=a<field.kind.shape[1] and field.kind[b,a]==2):continue
            v=field.sample(x,y,'d')
            usable=v>.52 and r.random()<.5
            m,h=r.choice(shrub if usable else spade)
            height=r.uniform(.751,1.78)if usable else r.uniform(.123,.355)
            place(m,'山道接景',group,x,y,field.sample(x,y)-.083*height,r.uniform(0,tau),min(height/max(.01,h),2.56),'border_plant',1)
    if hill:
        # 月下的露水替身照度保留叶脉；远灯只表现为散景。灯火不代表镇西建筑位置。
        from lumina import light
        x,y=50.212,-24.735; z=field.sample(x,y)
        light('露叶边光','AREA',(x-.695,y+.676,z+1.124),(x,y,z+.226),1.45,(.791,.91,1),.392)
        x,y=46.56,-24.56; z=field.sample(x,y)
        light('老根银边','AREA',(x-.075,y+.721,z+1.52),(x,y,z+.155),3.24,(.691,.831,1),.892)
        from finish import init
        m,node,plug,bs,mix,mathnode=init('镇西远灯','dd9d66',.581)
        bs.inputs['Emission Color'].default_value=(1,.421,.121,1)
        bs.inputs['Emission Strength'].default_value=1.906
        g=Geo()
        for j,(x,y,z,rho) in enumerate([(70.34,-28.292,1.225,.053),(69.26,-26.861,1.435,.054),(71.211,-28.616,1.136,.048),(71.606,-26.067,.574,.051),(70.771,-27.581,1.512,.062)]):
            g.ball((x,y,z),rho,n=12,m=7)
        g.item('镇口雾中远灯 · 仅作虚焦光点','镇西远灯','06 · 镇西接景（接镇时关）',0,'town_distant',smooth=True)

