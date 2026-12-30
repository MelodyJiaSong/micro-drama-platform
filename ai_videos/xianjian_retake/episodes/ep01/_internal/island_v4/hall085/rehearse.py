"""EP01 S2: rehearse the complete exchange and return to the second room in East.077."""
from pathlib import Path
import bpy, sys, math, json, hashlib
from mathutils import Vector as V, Quaternion
from math import sin, cos, pi, radians, sqrt

here = Path(__file__).resolve().parent
source = here.parent / 'hall077/blocking.blend'
bpy.ops.wm.open_mainfile(filepath=str(source))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.timeline_markers.clear()
for o in list(scene.objects):
    if o.name.startswith(('C1 ', 'C2 ', 'C3 ', 'C4 ', 'C5 ', 'Move')):
        bpy.data.objects.remove(o, do_unlink=True)
east = scene.objects['East.077']
scene.camera = east
scene.frame_start, scene.frame_end, scene.render.fps = 1, 432, 24
scene.render.resolution_x, scene.render.resolution_y = 1280,720
scene.render.resolution_percentage = 100
scene.render.use_overwrite = True
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.compression = 6
scene.display.render_aa = '8'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
sh = scene.display.shading
sh.show_shadows, sh.show_specular_highlight, sh.show_cavity = False, False, False
plates = [scene.objects[n] for n in ('Locked backdrop','Front jamb mask','Room shadow')]
leaves = [scene.objects[n] for n in ('Hinged leaf','Hinged leaf.001')]
for leaf in leaves:
    leaf.animation_data_clear()
# The visible sill in East.077 is .269 m above the gallery floor.
scene.objects['RoomFloor'].location.z = .269 - .04
architecture = [o for o in scene.objects if o.type=='MESH' and o not in leaves+plates]
for o in architecture:
    gray = sum(o.color[:3])/3
    o.color = (gray,gray,gray,1)
for o in leaves:
    o.color=(.31,.31,.31,1)
Z = V((0,0,1))
X = V((1,0,0))
Y = V((0,1,0))
identity=Quaternion((1,0,0,0))
def rgb(hexcode):
    return tuple(((int(hexcode[i:i+2],16)/255+.055)/1.055)**2.4 for i in range(0,6,2))+(1,)
def ease(t):
    t=min(1,max(t,0))
    return t*t*(3-2*t)
def fade(t,a,b):
    return ease((t-a)/(b-a))
def pulse(t,a,b,c,d):
    return fade(t,a,b)*(1-fade(t,c,d))
def path(t,points):
    for (a,x),(b,y) in zip(points,points[1:]):
        if t <= b:
            return x+(y-x)*fade(t,a,b)
    return points[-1][1]
def points(seq):
    return [(n,V(q)) for n,q in seq]
def mesh(name,levels,segments=20):
    geo=bpy.data.meshes.new(name)
    vertices=[(r*cos(2*pi*i/segments),r*sin(2*pi*i/segments),z) for z,r in levels for i in range(segments)]
    quads=[]
    for j in range(len(levels)-1):
        for i in range(segments):
            h=j*segments+i
            k=j*segments+(i+1)%segments
            quads.append((h,k,k+segments,h+segments))
    quads.extend([tuple(reversed(range(segments))),tuple(range(len(vertices)-segments,len(vertices)))])
    geo.from_pydata(vertices,[],quads)
    geo.update()
    for p in geo.polygons:
        p.use_smooth=True
    return geo
sphere=mesh('Ellipsoid',[(sin(pi*i/14),max(.004,cos(pi*i/14))) for i in range(-7,8)])
material={}
taper=mesh('Cuff',[(-1,.91),(-.95,1),(.95,.94),(1,.87)])
coat=mesh('Silk',[(-1,.98),(-.93,1),(-.22,.77),(.14,.87),(.60,1),(.84,.97),(1,.52)])
skirt=mesh('Hem',[(-1,.96),(-.96,1),(.05,.82),(.94,.74),(1,.68)])
leather=mesh('Drawstring pouch',[(-1,.36),(-.95,.74),(-.76,.94),(-.54,1),(-.2,.96),(.28,.74),(.55,.4),(.72,.46),(.88,.61),(1,.59)],32)
objects={}
groups={key:bpy.data.collections.new(key) for key in ('Porter','Guest','Purse','Position')}
for group in groups.values():scene.collection.children.link(group)
def piece(key,p,scale,tone,rot=identity,geo=sphere):
    if key not in objects:
        if tone not in material:
            ma=bpy.data.materials.new(tone)
            ma.diffuse_color=rgb(tone)
            material[tone]=ma
        obj=bpy.data.objects.new(key,geo.copy())
        obj.data.materials.append(material[tone])
        obj.color=rgb(tone)
        obj.rotation_mode='QUATERNION'
        groups[key.split('.')[0]].objects.link(obj)
        objects[key]=obj
    obj=objects[key]
    if obj.rotation_quaternion.dot(rot)<0:rot=-rot
    obj.location=p
    obj.scale=scale
    obj.rotation_quaternion=rot
    for attr in ('location','scale','rotation_quaternion'):
        obj.keyframe_insert(data_path=attr,frame=f+1)
    return obj
def tube(key,a,b,width,col,surface=taper):
    piece(key,(a+b)*.5,(width,width,(a-b).length*.533),col,(b-a).to_track_quat('Z','Y'),surface)
def joint(a,b,direction,length):
    delta=b-a
    axis=delta.normalized()
    pole=(direction-axis*axis.dot(direction)).normalized()
    return (a+b)*.5+pole*sqrt(max(.0001,length**2-delta.length_squared*.25))
def heading(angle):
    return Quaternion(Z,radians(angle))
supply=points([(0,(.506,2.47,1.22)),(138,(.506,2.47,1.22)),(149,(.38,2.44,1.25)),(167,(.29,2.44,1.19)),(218,(.24,2.44,1.175)),(236,(.058,2.44,1.20)),(251,(.018,2.44,1.18)),(265,(.018,2.44,1.18)),(280,(-.213,2.44,1.135)),(298,(-.25,2.44,1.126)),(315,(-.234,2.44,1.215)),(333,(-.183,2.44,1.24)),(349,(.032,2.44,1.158)),(372,(.024,2.44,1.149)),(394,(-.12,2.44,1.15)),(412,(-.194,2.44,1.16)),(425,(-.23,2.44,1.26)),(431,(-.232,2.44,1.264))])
# Plant each support foot while the other boot travels to the next footprint.
feet={
 -1:points([(0,(.665,2.327,0)),(310,(.665,2.327,0)),(323,(.68,2.79,0)),(335,(.68,2.79,0)),(347,(.68,3.85,0)),(359,(.68,3.85,0)),(371,(.74,4.63,0)),(381,(.74,4.63,0)),(392,(1.49,4.74,.269)),(401,(1.49,4.74,.269)),(410,(2.20,4.78,.269)),(431,(2.20,4.78,.269))]),
  1:points([(0,(.575,2.553,0)),(323,(.575,2.553,0)),(335,(.434,3.30,0)),(347,(.434,3.30,0)),(359,(.44,4.20,0)),(371,(.44,4.20,0)),(381,(.94,4.956,0)),(392,(.94,4.956,0)),(401,(1.85,4.984,.269)),(410,(1.85,4.984,.269)),(419,(2.28,5.01,.269)),(431,(2.28,5.01,.269))])
}
def gait(t,side):
    route=feet[side]
    loc=path(t,route)
    arc=0
    for (a,start),(b,end) in zip(route,route[1:]):
        if a<t<b and (end-start).length>.02:
            h=(t-a)/(b-a)
            arc=sin(h*pi)
            loc.z=max(loc.z,start.z+(end.z-start.z)*min(1,h*2.6))+arc*.088
    return loc,arc
def skin(t,guest,bag):
    label='Guest' if guest else 'Porter'
    def s(k,*args):return piece(label+'.'+k,*args)
    def l(k,*args):return tube(label+'.'+k,*args)
    if guest:
        base=(path(t,feet[-1])+path(t,feet[1]))*.5
        angle=path(t,[(0,267),(307,267),(321,226),(331,180),(345,180),(357,161),(372,124),(383,91),(400,90),(419,156),(431,156)])
        look=path(t,[(0,269),(74,265),(120,265),(154,259),(187,267),(259,268),(304,269),(319,197),(339,170),(356,132),(371,94),(393,94),(409,156),(431,172)])
        bend=3*pulse(t,47,72,85,100)+7*pulse(t,214,242,265,285)+5*pulse(t,310,327,390,414)
        tilt=5*pulse(t,17,62,82,100)+19*pulse(t,115,140,155,185)+12*pulse(t,214,239,248,271)+8*pulse(t,324,350,395,412)
        size=1.034
        col,belt,trim='202634','101722','7A3038'
        locs=[gait(t,j) for j in (-1,1)]
    else:
        base=V((-.542,2.44,0))
        angle=path(t,[(0,80),(105,85),(220,92),(320,92),(364,104),(392,109),(417,95),(431,80)])
        look=path(t,[(0,86),(105,86),(162,90),(267,85),(320,92),(365,117),(393,132),(408,126),(414,127),(426,88),(431,86)])
        bend=9*pulse(t,94,105,107,123)+6*pulse(t,208,245,255,277)+32*pulse(t,332,352,365,398)
        tilt=5*pulse(t,92,103,109,125)+17*pulse(t,136,162,268,290)+21*pulse(t,332,350,369,393)+27*fade(t,410,426)
        size=1.003
        col,belt,trim='BAA086','3C2A26','E9D8BE'
        locs=[(base+V((j*.045,-j*.118,0)),0) for j in (-1,1)]
    rot=heading(angle);right=rot@X;front=rot@(-Y)
    height=.881*size+.0055*sin(t*.113+(1 if guest else 0))-.015*sum(arc for foot,arc in locs)
    hips=base+Z*height
    up=Z*cos(radians(bend))+front*sin(radians(bend))
    body=Z.rotation_difference(up)@rot
    shoulders=hips+up*.515*size
    s('robe',hips-Z*.161,(.23,.16,.29),col,rot,skirt)
    s('jacket',hips+up*.27,(.231,.147,.321),col,body,coat)
    s('sash',hips+up*.10,(.214,.151,.073),belt,body,taper)
    headrot=heading(look)@Quaternion(X,radians(tilt+bend*.72))
    head=shoulders+up*.119+headrot@V((0,-.014,.115))
    l('neck',shoulders,head,.08,'C89774')
    def face(k,xyz,scale,color,model=sphere):
        s(k,head+headrot@V(xyz),scale,color,headrot,model)
    face('face',(0,0,0),(.109,.119,.144),'DBAC89')
    face('hair',(0,.027,.072),(.119,.123,.108),'241E20')
    face('earhair',(0,.075,-.01),(.107,.076,.126),'272024')
    face('nose',(0,-.111,-.016),(.018,.031,.025),'D69A76')
    smile=0 if guest else .012-.008*pulse(t,145,165,273,295)-.008*pulse(t,336,350,404,428)
    for side in (-1,1):
        corner=head+headrot@V((side*.047,-.102,-.059+smile))
        l('expression'+str(side),head+headrot@V((0,-.112,-.059)),corner,.005,'7D4B3A')
    if guest:
        face('hat',(0,.015,.102),(.138,.146,.081),'181E28')
        face('band',(0,0,.063),(.133,.149,.034),'242935',taper)
        face('beard',(0,-.046,-.107),(.073,.061,.066),'302423',skirt)
        face('moustache',(0,-.10,-.062),(.074,.023,.014),'302423')
        l('tail',head+headrot@V((0,.085,0)),shoulders-front*.147-Z*.057,.08,'302423',skirt)
    else:
        face('bun',(0,.07,.143),(.068,.064,.075),'2F2527')
        face('ribbon',(0,.068,.111),(.07,.067,.016),'E9E1CA',taper)
        a=shoulders-right*.154+up*.063
        l('cloth roll',a-front*.14,a+front*.135,.061,'FFFAEA')
        l('cloth front',a+front*.135,a+front*.18-Z*.334,.062,'F7F5E5')
        l('cloth back',a-front*.14,a-front*.192-Z*.258,.052,'EAE4CD')
    for j,(foot,arc) in zip((-1,1),locs):
        k=str(j)
        blink=sum(pulse(t,a,a+2,a+3,a+5) for a in ([40,152,295,349] if guest else [91,150,236,313,396]))
        face('eye'+k,(j*.047,-.107,.004),(.009,.009,.012-.01*blink),'201E20')
        face('eyebrow'+k,(j*.047,-.108,.029),(.029,.009,.005),'352724')
        face('ear'+k,(j*.107,.005,-.015),(.02,.021,.035),'DEAA88')
        l('lapel'+k,shoulders+up*.067+right*j*.086+front*.077,shoulders-up*.102+front*.128,.014,trim)
        ankle=foot+Z*.08
        thigh=hips+right*j*.094
        knee=joint(thigh,ankle,front,.425*size)
        l('thigh'+k,thigh,knee,.103,col,skirt)
        l('shin'+k,knee,ankle,.075,belt)
        s('shoe'+k,ankle+front*.049-Z*.02,(.069,.147,.062),'312C2D',rot)
        shoulder=shoulders+right*j*.182*size
        relaxed=shoulders+right*j*.262+front*(.072+.18*j*sin((t-310)*pi/12)*pulse(t,310,321,353,371))-Z*.582
        palm=relaxed
        if guest and j==-1:
            chest=shoulders+front*.152+right*.052-Z*.112
            palm=relaxed.lerp(chest,fade(t,103,131))
            palm=palm.lerp(bag+Z*.086,fade(t,134,146))
            palm=palm.lerp(relaxed,fade(t,263,282))
            palm=palm.lerp(V((1.171,4.72,1.13)),pulse(t,347,363,365,378))
        if guest and j==1:
            palm=palm.lerp(shoulders+front*.175+right*.111-Z*.166,pulse(t,107,127,146,166))
        if not guest:
            rest=shoulders+front*.218+right*.05*j-Z*.442
            palm=rest.lerp(bag-Z*.065+V((.012*j,-.054*j,0)),fade(t,208,240))
            if j==-1:
                # Take the lip with his right hand. His left stays under the purse.
                grip=V((-.022-.046*fade(t,416,426),-.058,.073))
                palm=palm.lerp(bag+grip,fade(t,402,416))
        wrist=palm-(palm-shoulder).normalized()*.056
        elbow=joint(shoulder,wrist,right*j*.95-front*.61-Z*1.2,.301*size)
        s('shoulder'+k,shoulder,(.10,.109,.103),col)
        l('sleeve'+k,shoulder,elbow,.099,col,skirt)
        l('forearm'+k,elbow,wrist,.078,col)
        l('cuff'+k,wrist,wrist.lerp(elbow,.31),.083,trim if guest else belt)
        s('hand'+k,palm,(.05,.049,.069),'DBA986',(palm-wrist).to_track_quat('Z','Y'))
    tone='222222' if guest else 'E1E1E1'
    piece('Position.'+label+'Lo',base+Z*.466*size,(.167,.165,.465*size),tone,rot,taper)
    piece('Position.'+label+'Top',hips+up*.254*size,(.225,.17,.368*size),tone,body)
    piece('Position.'+label+'Head',head,(.124,.126,.152),tone,headrot)
    return list(base)

def stage(f):
    aperture=pulse(f,362,375,404,413)
    for leaf,direction in zip(leaves,(-1,1)):
        leaf.rotation_euler.z=direction*.492*pi*aperture
        leaf.keyframe_insert(data_path='rotation_euler',frame=f+1)
    bag=path(f,supply)
    amt=.00001+.99999*fade(f,137,145)
    piece('Purse.pouch',bag,V((.092,.081,.099))*amt,'966440',identity,leather)
    loosen=fade(f,416,426)
    piece('Purse.knot',bag+Z*(.057*amt),V((.049+.027*loosen,.045+.018*loosen,.006))*amt,'A7201B',identity,taper)
    piece('Purse.lip',bag+Z*(.083*amt),V((.055+.027*loosen,.049+.019*loosen,.017))*amt,'946039',identity,taper)
    piece('Purse.mouth',bag+Z*(.101*amt),V((.006+.063*loosen,.004+.048*loosen,.003))*amt,'361D14',identity,taper)
    for j in [-1,1]:
        tube('Purse.string'+str(j),bag+Z*(.056*amt)-Y*(.042*amt),bag-Y*(.086*amt)+X*((j*.028+loosen*.094)*amt)-Z*((.022-loosen*.071)*amt),.004*amt,'AC2823')
    piece('Position.Bag',bag,V((.084,.084,.095))*amt,'7C7C7C')
    return dict(frame=f,porter=skin(f,False,bag),guest=skin(f,True,bag),footprints=[list(gait(f,j)[0]) for j in (-1,1)],
                bag=list(bag) if amt>.5 else None,leaf=aperture,opening=loosen)
def visibility(items,visible):
    for obj in items:
        obj.hide_render=not visible
        obj.hide_set(not visible)
def planmode(layout):
    visibility(architecture,layout)
    visibility(plates,not layout)
    for key,g in groups.items():
        visibility(g.objects,layout==(key=='Position'))
    sh.light='FLAT' if layout else 'STUDIO'
    sh.color_type='OBJECT' if layout else 'TEXTURE'
    sh.show_cavity=not layout
    scene.render.image_settings.color_mode='BW' if layout else 'RGB'
    scene.view_settings.exposure=0 if layout else .23
def still(frame,folder,name):
    scene.frame_set(frame+1)
    dest=here/folder/(name+'.png')
    dest.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(dest)
    bpy.ops.render.render(write_still=True)
samples={12:73,13:106,14:169,15:243,16:355,17:388}
story=[0,12,26,46,60,74,89,96,101,106,112,121,127,135,140,143,147,151,158,171,182,200,209,218,224,230,235,240,245,249,255,261,266,271,276,282,289,303,312,317,323,328,332,336,340,344,348,352,356,360,363,366,369,372,375,378,381,384,387,390,393,396,399,402,405,408,411,414,417,420,423,426,429,431]
proof=[]
for f in sorted(set(range(0,432,3))|set(story)|set(samples.values())|set(range(319,431))):
    proof.append(stage(f))
for frame,label in [(0,'st12 Rule'),(96,'st13 Promise'),(143,'st14 Payment'),(235,'st15 Transfer'),(276,'st16 Thanks'),(304,'Thanks begin'),(307,'Guest turns'),(362,'Inner door opens'),(378,'st17 Threshold'),(401,'Both feet inside'),(413,'Door closed'),(426,'Mouth open'),(428,'Cut to original close-up')]:
    scene.timeline_markers.new(label,frame=frame+1)
planmode(False)
scene.frame_set(1)
scene.render.filepath='//story/'
bpy.ops.wm.save_as_mainfile(filepath=str(here/'east.blend'),compress=True)
(here/'rehearsal.json').write_text(json.dumps(dict(source=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),camera=east.name,frames=432,range=[3855,4283],positions=samples,story=story,jambs=[[1.202,4.07],[1.202,5.67]],path=proof),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
planmode(True)
visibility(groups['Position'].objects,False)
scene.camera=scene.objects['Survey']
still(0,'checks','wide')
scene.camera=east
still(0,'checks','east')
visibility(groups['Position'].objects,True)
for shot,f in samples.items():still(f,'layout','st'+str(shot))
planmode(False)
# A cutaway to see both feet beyond the sill. Never a model input.
from mathutils import Vector
cam=bpy.data.objects.new('Sill check',bpy.data.cameras.new('Sill lens'))
scene.collection.objects.link(cam)
cam.location=(.8,4.76,4.2)
cam.rotation_euler=(0,0,0)
cam.data.type='ORTHO'
cam.data.ortho_scale=4.12
scene.camera=cam
visibility(plates,False)
visibility([ob for ob in architecture if ob.name.startswith(('RoomFloor','Plank','Pillar','Red leaf'))],True)
# In this angle leave just the shoes, legs and opening visible.
visibility([o for o in groups['Guest'].objects if not o.name.startswith(('Guest.shoe','Guest.shin'))],False)
for f in (362,375,381,388,392,396,401,405,409,413):
    still(f,'checks',f'door{f}')
scene.camera=east
planmode(False)
for f in ([0,131,169,243,349,363,381,388,401,414,429] if sys.argv[-1]=='test' else story):
    still(f,'story',f'{f:03d}')
