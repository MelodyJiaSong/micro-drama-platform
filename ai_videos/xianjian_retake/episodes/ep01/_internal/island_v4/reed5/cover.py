def hollow():
 rng=random.Random(949)
 # Two usable trunks, and a band of tall ferns behind their roots.
 for j,(x,y,r)in enumerate([(-2.92,.92,.79),(-2.1,1.65,.763),(-.508,1.29,1.11),(.061,1.395,1.18),(.697,1.49,1.25),(1.281,1.486,1.239),(1.887,1.394,1.14),(2.37,1.294,.995),(3.126,2.391,.86),(3.857,2.086,.804),(4.349,1.85,.716),(3.093,-1.963,.619),(5.43,-1.923,.763),(6.65,1.856,.934),(-2.633,-1.144,.749)]):
  p=xyz(x,y,0)
  # Upright feather fronds. The broken top line keeps eye movements visible.
  for k in range(9):
   tag=f'brake{j}.{k}a';phi=spin(rng.uniform(0,1));side=rz(phi)@X
   rise=r*(.68+.32*rng.random());reach=r*(.29+.318*rng.random())
   u=side*reach+Z*rise
   p0=p+rz(k*2.44)@X*.118
   tuft(tag,wood,p0,u,u.length,r*.134,[(.173,.397,.259),(.218,.487,.324),(.235,.442,.258)][k%3])
   if k%3==0:
    for chain in range(4):
     a=.19+.157*chain
     tip=p0+u*a
     for sign in [-1,1]:tuft(tag+'leaf'+str(chain)+str(sign),wood,tip,side*.83+Z*.916+(rz(phi)@Y)*(sign*1.31),(.35-a*.167)*r,.064*r,(.278,.495,.29))
 for j,(x,y,r)in enumerate([(3.96,2.332,.38),(-1.597,1.19,.338),(2.867,1.082,.28),(-2.961,1.884,.352),(.147,1.262,.219),(3.832,1.047,.247),(6.493,2.055,.413)]):
  ell(land,'scree'+str(j),xyz(x,y,.05),(1.17*r,.791*r,.81*r),(.316,.399,.407),rz(.15*j))

