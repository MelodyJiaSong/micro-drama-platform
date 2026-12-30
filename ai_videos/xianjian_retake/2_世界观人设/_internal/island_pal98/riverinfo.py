"""全岛及水阵只用由 Blender 重开实测的对象名、位置与集合。"""
from __future__ import annotations

def collection(zone,measurement):
    prefix={'landing':'15 ·','path':'15 ·','forest':'12 ·','willow':'12 ·',
            'mazepost':'13C ·','mazeleaf':'13C ·','mazestart':'13C ·',
            'guardianward':'13 ·','mercy':'13 ·'}[zone]
    values=[name for name in measurement['collections'] if name.startswith(prefix)]
    assert len(values)==1,(zone,values)
    return values[0]

def landmarks(instance,zone,measurement):
    entries=measurement['items']
    out={}
    def point(key,part,stem='',label='',center=False):
        name=next(name for name,r in entries.items() if r['part']==part and name.startswith(stem) and (not label or r['label']==label))
        v=entries[name]
        pos=v['center' if center else 'position']
        out[key]=[name,*[round(x,6)for x in pos]]
    if zone=='mercy':
        point('八角石台','maze.mercy','台心',center=True)
        point('观音莲座','maze.mercy','莲座底')
        point('台侧包边','maze.mercy','八边包石',center=True)
        point('承像莲瓣','maze.mercy','雕 · 仰覆莲瓣' if any(i.startswith('雕 · 仰覆莲瓣')and r['part']=='maze.mercy'for i,r in entries.items())else '仰覆莲瓣',center=True)
        if '莲台题字' in entries:point('题字朝东','maze.mercy','莲台题字',center=True)
    elif zone=='landing':
        point('主龙骨','island.jetty','木桥龙骨',center=True)
        point('端板','island.jetty','登岛原木',center=True)
        point('缆桩','island.jetty','系缆桩',center=True)
        point('渔舟','island.boat','实木舷',center=True)
        point('木桨','island.boat','木桨',center=True)
    elif zone=='path':
        point('山坳路面','island.ravine','坳底',center=True)
        point('山脚花径','island.ravine','花径与落英',center=True)
        point('岩谷','island.ravine','峡谷壁与林木',center=True)
        point('入阵南堤','maze.neck',label='入阵南堤')
    elif zone=='forest':
        point('桃林引桥','forest.approach','引桥',center=True)
        point('桥端望柱','forest.approach','栏望柱',center=True)
        point('果桃','forest.fruits','果桃',center=True)
        point('莲桥接埠','forest.north','接埠衬层',center=True)
        point('临池老桩','forest.stump','不平断面',center=True)
    elif zone=='willow':
        point('大树桩','forest.stump','粗桩苍皮',center=True)
        point('老桩断面','forest.stump','不平断面',center=True)
        point('池岸小桩','forest.stump','搭衣小桩',center=True)
        point('藤根','forest.stump','老根与常春藤',center=True)
        if instance=='island_robe':
            point('月白衣','forest.robe','月白衣',center=True)
            point('靛蓝披帛','forest.robe','靛蓝披帛',center=True)
    elif zone=='mazestart':
        point('南堤','maze.neck',label='入阵南堤')
        point('石梁','maze.neck','桥板下石梁',center=True)
        point('桥缘','maze.neck','桥缘',center=True)
        point('入水承墩','maze.neck','入水承墩',center=True)
    elif zone=='mazeleaf':
        for title,mark in [('登叶','55,12'),('停泊','80,11'),('转向','87,17'),('阵眼南侧','79,26'),('北渡','90,11')]:
            point(title,'maze.ferry',label='浮叶 '+mark)
    elif zone=='guardianward':
        for i in range(1,7):
            if instance=='maze':
                point('守像'+str(i),'maze.guard'+str(i),'守阵像',center=True)
            else:
                pad=(6,7,10,13,14,1)[i-1]
                point('遗台'+str(i),'maze.platforms',label='石台'+str(pad),center=True)
    elif zone=='mazepost':
        for i,ori in enumerate(['西北','西南','东北','东南'],1):
            point(ori+'踏砖','maze.cross','踏砖'+str(i),center=True)
        point('阵眼','maze.platforms',label='石台15',center=True)
        point('北岸接桥台','maze.neck',label='接桥台',center=True)
        point('仙靈洞天刻石','maze.inscription','洞天刻石',center=True)
        point('接桥首柱','maze.pillar','升柱',center=True)
        if instance!='maze_open': point('待升暗桩','maze.low','升柱',center=True)
    else:
        raise KeyError(zone)
    assert len(out)>=3 and len({v[0]for v in out.values()})==len(out)
    return out
