from cut import *
B=W.with_name('eval297b')
B.mkdir(exist_ok=True)
for name in ['start.py','preview.py','check.py','finish.py','verify_edit.py','player.py','cut.py']:
    code=(W/name).read_text(encoding='utf8').replace('eval297_r1','eval297_r2').replace('eval297-r1','eval297-r2').replace('_internal/eval297/player','_internal/eval297b/player').replace('accept297/output.md','accept297b/output.md')
    if name=='preview.py':
        code=code.replace("sha(source)==sha(fixture)","sha(source)==sha(W.with_name('eval297')/'preview.json')")
    if name=='cut.py':
        code=code.replace("                action=op['operation']", """                if k=='V01' and op['operation'] in ('line','polygon'):
                    continue
                action=op['operation']""")
        code=code.replace("                    f=kw['font']", """                    if k=='V01' and s in ['石器','肋骨']:
                        import math
                        x0,y0,point=(183,863,(387,869)) if s=='石器' else (825,996,(693,999))
                        origin=(x0+97 if s=='石器' else x0-13,y0+30)
                        angle=math.atan2(point[1]-origin[1],point[0]-origin[0])
                        tip=[point]+[(point[0]-19*math.cos(angle+a),point[1]-19*math.sin(angle+a)) for a in [-.53,.53]]
                        box=(x0-15,y0-6,x0+99,y0+59)
                        for fn,pts,props in [('line',[origin,point],dict(fill='#10272B',width=11)),('line',[origin,point],dict(fill='#F6B85C',width=6)),('polygon',tip,dict(fill='#F6B85C',outline='#10272B',width=2)),('rounded_rectangle',box,dict(fill='#10272B',radius=11))]:
                            getattr(pen,fn)(pts,**props)
                            layers.append(dict(operation=fn,points=pts,style=props))
                        args[0]=[x0,y0]
                    f=kw['font']""")
        code=code.replace('            if not output.exists():',"""            if k!='V01' and not output.exists():
                previous=W.with_name('eval297')/output.name
                assert sha(previous)==read(previous.parent/'inputs.json')[str(previous.relative_to(R))]
                shutil.copyfile(previous,output)
            if not output.exists():""")
    (B/name).write_text(code,encoding='utf8')

