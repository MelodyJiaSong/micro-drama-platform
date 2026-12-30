from pathlib import Path
u=Path(__file__).resolve().parent
exec((u/'复算左膝与左臂.py').read_text('utf8').split('rows=[];h=[];drift=[];clamps=[];zmax=0')[0])
rows=[]
for i,(l,m) in enumerate(zip(limbs,motion)):
    v={name:curve(i/50,knots) for name,knots in fields.items()}
    turn=v['turn'];stretch=v['send'];bow=v['bow']
    low=gate(31,45,51,66,i);retreat=gate(30,41,54,65,i)
    root=vec(m,'root')
    lean_y=-7-2*turn+9*stretch-6*low
    lean=face@rot(6+13*bow+67*low,lean_y,-5*low)
    shoulder=root+np.array([0,.086,0])+lean@np.array([.18,.305*1.163,0])
    head=root+np.array([0,.086,0])+lean@np.array([0,.515*1.163,.014])
    arm=np.array([.254,.219+.063*stretch,.23+.144*stretch])*(1-low)+np.array([.27,.102,-.117])*low+np.array([.028,-.011,0])*math.sin(math.pi*low)
    widen=gate(34,46,54,67,i)
    arm=arm+widen*np.array([0.,.075,.128])
    wrist=root+face@arm
    g=gate(26,34,61,70,i)
    bias=face@rot(y=lean_y)@(np.array([.75,-.69,-.51])*(1-g)+np.array([1.115,-.45,.112])*g)
    direction=unit(wrist-shoulder)
    desired=face@np.array([.46,1.,-.6])
    def radial(x):return unit(x-(x@direction)*direction)
    bias=(1-widen)*radial(bias)+widen*radial(desired)
    el=joint(shoulder,wrist,bias,.318,.283)
    err=max(np.linalg.norm(xyz(k)-pos) for k,pos in [('RS',shoulder),('RE',el),('RW',wrist)])
    links={'ra':[('RS','RE'),('RE','RW')],'ll':[('LH','LK'),('LK','LA')],'rl':[('RH','RK'),('RK','RA')],'la':[('LS','LE'),('LE','LW')]}
    def nearest(a,b):return min(segseg(xyz(k1),xyz(k2),xyz(k3),xyz(k4))[0] for k1,k2 in links[a] for k3,k4 in links[b])
    vals=[err,nearest('ra','rl'),nearest('ra','ll'),nearest('ra','la'),nearest('ll','rl'),np.linalg.norm(head-xyz('RK')),np.linalg.norm(head-xyz('LK'))]
    rows.append([i,*[round(1000*val,5) for val in vals]])
cols='U rightArmRebuildError_mm RA_RL_mm RA_LL_mm RA_LA_mm LL_RL_mm head_RK_mm head_LK_mm'.split()
with (u/'右臂复算.tsv').open('x',encoding='utf8',newline='') as f:
    wr=csv.writer(f,delimiter='\t',lineterminator='\n');wr.writerow(cols);wr.writerows(rows)
for j,col in enumerate(cols[1:],1):
    print(col,'min',min((r[j],r[0]) for r in rows),'max',max((r[j],r[0]) for r in rows))
