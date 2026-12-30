from pathlib import Path
exec(compile(Path(__file__).with_name("detail.py").read_text("utf-8-sig"),'detail.py','exec'))
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
args=sys.argv[sys.argv.index('--')+1:]
for tag in args or reg['buildings']:
 b=reg['buildings'][tag];base=b['site'];folder=P/tag
 bpy.ops.wm.open_mainfile(filepath=str(folder/(tag+'.blend')))
 s=bpy.context.scene;s.cycles.device='GPU';s.cycles.samples=8;s.cycles.max_bounces=3;s.cycles.denoiser='OPTIX'
 s.render.resolution_x=960;s.render.resolution_y=540;s.render.image_settings.file_format='PNG'
 sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_object_outline=False
 s.display.render_aa='FXAA'
 report=json.loads((folder/'map.json').read_bytes())
 obs=[o for o in s.objects if o.type=='MESH']
 hidden=set(o for o in obs if o.hide_render)
 for name in b['cameras']:
  for role,data in report[name]['views'].items():
   if role!='wide' and base in ('yuhang','shuiyue','general','lin'):continue
   dest=folder/(name+'_'+role+'.png')
   if dest.exists() and dest.stat().st_mtime>(folder/(tag+".blend")).stat().st_mtime:continue
   cam=s.objects[data['camera']];s.camera=cam
   center=Vector(data['target']);v=cam.location-center;v.z=0;v.normalize()
   r=report[name]['views']['plan']['span']/3.83;z=center.z-min(2.1,r*.22)
   cut=base in ['shuiyue','yuhang','pharmacy','rice_store','salt','lin','suinn','smith','temple','altar'] and name not in ['inn','stonegate','morning','env-7f754d4f113e'] or name in ['map173','rice','shrine']
   for o in obs:
    p=o.location-center;n=o.name
    hide=o in hidden
    if '·' not in n:
     if role=='plan' or cut:
      if n.startswith(('瓦垄','椽木','横梁','坡瓦','脊瓦','屋顶','筒瓦','檐口','瓦当','脊.','树冠','布篷')):hide=True
     if cut:
      if o.location.z>z+3.34 or z>2 and o.location.z<z-.25:hide=True
      if v.dot(p)>r*.52 and o.location.z>z+.63:hide=True
      if abs(p.x)>r*1.58 or abs(p.y)>r*1.7:hide=True
      if name in ('annex','bed','sickbed','lower') and o.location.x>8.85 and role=='side' and o.location.z>z+.83:hide=True
     if role!='plan' and v.dot(p)>r*.86 and o.location.z>z+.66 and base!='tower':hide=True
     if base in ('port','sustreet','canal','shore') and r<=6.2 and n.startswith(('布篷','篷柱')):hide=True
     if base in ('cavern','general','dream','altar') and n.startswith(('岩柱','拱肩','拱顶','钟乳石')) and (role=='plan' or v.dot(p)>-.1):hide=True
    if n.startswith('构件与植被') and (role=='plan' or cut and ('墨瓦' in n or '栗木' in n)):hide=True
    if cut and base=='yuhang':
     if z<2 and n.startswith('二层细作'):hide=True
     if z>2 and n.startswith(('一层细作','大堂 ·')):hide=True
    if name=='loft' and role=='wide' and o.location.z>3.68 and o.location.x<2.96 and '·' not in n:hide=True
    if name in ('hallway','stonegate','morning','palace','palacereverse') and role=='wide' and n.startswith(('柱','门柱','门楣','横梁','框','门匾')) and v.dot(p)>r*.65:hide=True
    if base in ('garden','tomb','cemetery','wildinn','hill') and role!='plan' and n.startswith(('乡野 ·','竹林')):hide=True
    if name in ('annex','middle') and role=='wide' and n.startswith(('格扇','棂','框','栏','门','腰','板墙','柱')) and v.dot(p)>.91:hide=True
    if base in ('mount','jade') and n.startswith(('椽木','横梁')):hide=True
    if name in ('map184','map176','env-505f776ee6df') and n.startswith('红漆'):hide=True
    o.hide_render=hide
   s.render.engine='CYCLES' if role=='wide' else 'BLENDER_WORKBENCH'
   s.view_settings.view_transform='AgX' if role=='wide' else 'Standard'
   s.view_settings.look='AgX - Medium High Contrast' if role=='wide' else 'None'
   s.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
   print('VIEW',tag,name,role,flush=True)

