"""Inspect the assembled set in the re-opened blend. All measurements are of static scenery."""
from math import ceil,cos,pi,sin
from mathutils import Vector


def distance(p,paths):
    best=float('inf')
    p=Vector(p)
    for path in paths:
        for a,b in zip(path,path[1:]):
            a,b=Vector(a),Vector(b)
            v=b-a
            k=(p-a).dot(v)/max(.0001,v.length_squared)
            best=min(best,(p-(a+v*max(0,min(1,k)))).length)
    return best


def contains(bounds,p,eps=.12):
    return all(bounds[k]-eps<=p[k]<=bounds[k+3]+eps for k in range(3))


def in_room(room,p):
    """A bounding box may cover more than one storey, or a veranda outside a diagonal wall."""
    if not contains(room['bounds'],p):
        return False
    polygons=room.get('outlines')
    if not polygons:
        return True
    x,y=p[:2]
    for shape in polygons:
        if len(shape)<3:
            raise ValueError('Empty indoor outline')
        inside=False
        for start,end in zip(shape,shape[1:]+shape[:1]):
            a,b=start[:2]
            c,d=end[:2]
            if (b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b):
                inside=not inside
        if inside:
            return True
    return False


def validate(layout,report,scene,cast,walk):
    spec=layout['structure']
    errors=report['errors']
    rooms={r['key']:r for r in spec['rooms']}
    if len(rooms)!=len(spec['rooms']) or not spec['building'] or spec['instance']!=scene.get('实例'):
        errors.append('Invalid room or building ID')
    if not spec['cutaway'] or not set(spec['cutaway'])<set(report['collections']):
        errors.append('Missing roof layer')
    adjacency={k:set() for k in rooms}
    camera_ids={c['id'] for c in layout['cameras']}
    covered=[k for r in rooms.values() for k in r['views']]
    if set(covered)!=camera_ids or len(covered)!=len(set(covered)):
        errors.append('Every angle must be assigned to one space')
    for kind in ['indoor','outdoor']:
        if sum(len(r['views']) for r in rooms.values() if r['kind']==kind)<2:
            errors.append('Insufficient camera coverage '+kind)
    if report['materials']<8 or not any(r['visible'] for r in report['visibility']) or not any(
            not r['visible'] for r in report['visibility']):
        errors.append('Missing material variation or occlusion checks')
    paths=[layout['path']]+[r['path'] for r in spec['branches']]
    branches=[]
    for row in spec['branches']:
        if distance(row['path'][0],[layout['path']])>.155:
            errors.append('Disconnected route: '+row['name'])
        branches.append(dict(name=row['name'],**walk(cast,row['path'],errors)))
    # Sample the door volume, not just its centre line. Probe all the way through jamb thickness.
    gates=[]
    for t in spec['links']:
        label=t['name']
        a,b=t['fromRoom'],t['toRoom']
        p=Vector(t['xyz'])
        h,w,d=t['height'],t['width'],t['depth']
        if t['axis'] not in {'X','Y'} or w<.66 or h<1.91 or d<.15:
            errors.append('Invalid opening dimensions '+label)
        if distance(p,paths)>.225:
            errors.append('Route misses '+label)
        if not all(contains(rooms[r]['bounds'],p,.28) for r in (a,b)):
            errors.append('Opening is not on shared boundary '+label)
        adjacency[a].add(b)
        adjacency[b].add(a)
        # Archways on concentric walls are aligned to their radial approach.
        yaw=t.get('yaw_rad',0.)
        along=Vector((-sin(yaw),cos(yaw),0)) if t['axis']=='Y' else Vector((cos(yaw),sin(yaw),0))
        across=Vector((along.y,-along.x,0))
        rays=0
        obstacles=set()
        n=ceil((w-.04)/.085)
        for i in range(n+1):
            c=p+across*((w-.04)*(i/n-.5))
            for k in range(17):
                eye=c+Vector((0,0,.06+(h-.08)*k/16))
                r=cast(eye-along*d*.5,eye+along*d*.5)
                if r:obstacles.add(r[0])
                rays+=1
        if obstacles:
            errors.append(f'Opening {label} intersects {sorted(obstacles)[:4]}')
        gates.append(dict(name=label,rays=rays,width_m=w,height_m=h,depth_m=d))
    reached={next(iter(rooms))}
    while True:
        merged=reached.union(*(adjacency[p] for p in reached))
        if reached==merged:break
        reached=merged
    if reached!=set(rooms):
        errors.append('Unconnected area: '+str(set(rooms)-reached))
    places=[]
    for t in spec['stations']:
        pos,r=Vector(t['xyz']),t['radius']
        if distance(pos,paths)>.36 or r<.35:
            errors.append('Not on a tested walking route: '+t['name'])
        obstacles=set()
        for i in range(24):
            rad=2*pi*i/24
            u=Vector((r*cos(rad),r*sin(rad),0))
            base=cast(pos+u+Vector((0,0,.19)),pos+u-Vector((0,0,.195)))
            if not base or base[3] in {'water','foam','shallows'}:
                errors.append('No firm base: '+t['name'])
                break
            foot=base[1]
            r0=cast(foot+Vector((0,0,.015)),foot+Vector((0,0,1.9)))
            if r0:obstacles.add(r0[0])
            for h in [.20,.65,1.2,1.84]:
                a=pos+Vector((0,0,h))
                hit=cast(a,a+u)
                if hit:obstacles.add(hit[0])
        if obstacles:
            errors.append(f"{t['name']} cannot turn {sorted(obstacles)[:4]}")
        places.append(dict(name=t['name'],diameter_m=round(2*r,2),headroom_m=1.9,radial_samples=24))
    volumes=[]
    for r in rooms.values():
        box=r['bounds']
        if len(box)!=6 or any(box[i]>=box[i+3] for i in range(3)) or not r['features']:
            errors.append('Incorrect bounds: '+r['key'])
        spots=[p for p in spec['stations'] if in_room(r,p['xyz'])]
        if not spots:
            errors.append('No tested position in '+r['name'])
        check=dict(key=r['key'],stands=len(spots))
        if r['kind']=='indoor' and spots:
            # Check solid scenery above and around each interior position. Openings remain visible.
            cover=[]
            for p in spots:
                pt=Vector(p['xyz'])+Vector((0,0,1.48))
                up=cast(pt,pt+Vector((0,0,max(6,box[5]-box[2]+2))))
                hits=sum(cast(pt,pt+Vector((cos(pi*k/24),sin(pi*k/24),0))*max(
                    box[3]-box[0],box[4]-box[1])*1.55) is not None for k in range(48))
                if not up or hits<29:
                    errors.append(f"Incomplete enclosure {p['name']} overhead={up} wall={hits}/48")
                cover.append(dict(station=p['name'],ceiling=up[0] if up else None,
                    height_m=round(up[2]+1.48,3) if up else None,radial_hits=hits,rays=48))
            check['enclosure']=cover
            # An interior view should actually be shot in that volume.
            for c in layout['cameras']:
                if c['id'] in r['views'] and not in_room(r,c['eye']):
                    errors.append(f"Camera outside {r['key']} {c['id']}")
        volumes.append(check)
    return dict(rooms=volumes,openings=gates,turns=places,branches=branches,
                connected=len(reached),main_length_m=report['path']['length_m'])
