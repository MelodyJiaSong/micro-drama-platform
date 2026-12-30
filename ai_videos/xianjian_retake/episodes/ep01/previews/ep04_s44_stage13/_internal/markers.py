 # small registration marks on the visible set pieces, behind the performers
 pillars=[[(67,119),(342,119)],[(78,125),(129,119)],[(226,90)],[(92,110)],[(95,122),(313,96)],[(166,113),(379,117)],[(73,122),(320,122)],[(48,106),(96,41),(336,41),(393,107)]]
 tables=[(153,97),(21,127),(345,112),(15,119),(355,85),(67,100),None,(222,33)]
 burners=[None,None,(388,164),None,None,(15,172),None,(221,73)]
 def mark(p,count,r,c,dist,angle=0):
  if not p:return
  verts=[local((p[0]+r*math.cos(angle+i*math.tau/count))*1672/407,(p[1]+r*math.sin(angle+i*math.tau/count))*941/229,dist) for i in range(count)]
  objects.append(mesh(verts,[tuple(range(count))],material(c)))
 for p in pillars[n-1]:
  for i,(r,c) in enumerate([(8,(1,.88,.64)),(6.8,(.24,.072,.019)),(4.6,(1,.88,.64)),(3,(.24,.072,.019))]):mark(p,36,r,c,37-i)
 for p,count,c,angle in [(tables[n-1],4,(.63,.067,.033),math.pi/4),(burners[n-1],6,(1,.52,.028),0)]:
  mark(p,count,10,(1,.93,.71),37,angle);mark(p,count,7.7,c,36,angle)

