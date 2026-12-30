from pathlib import Path
p=Path(__file__).parent
def change(src,dst,changes):
 s=(p/src).read_text('utf-8-sig')
 for a,b in changes:s=s.replace(a,b)
 (p/dst).write_text(s,'utf8')
change('depth.py','depth2.py',[('surface.bin','mesh.f32'),('364,644','420,742'),('lo,hi=np.percentile(f,[2,99])','f=cv2.GaussianBlur(f,(0,0),1.55);lo,hi=np.percentile(f,[1,99])'),('.064+.191*f','.075+.136*f')])
change('surfaces.py','surfaces2.py',[('surface.bin','mesh.f32'),('(.39,.65,.07)','(.18,.20,.025)'),('.67*16/9','.75*16/9'),('default_value=.65','default_value=.79'),('sun.energy=1.12','sun.energy=.62'),('ob.data.materials.append(mat)','ob.data.materials.append(mat);mesh.polygons.foreach_set("use_smooth",np.ones(len(tri),dtype=bool))'),("if not (d/'mesh.f32').is_file():return","for _ in range(360):\n  if (d/'mesh.f32').is_file():break\n  time.sleep(.5)\n else:return"),('sc.cycles.samples=2','sc.cycles.samples=1')])
change('Lab.cs','Lab2.cs',[('surface.bin','mesh.f32'),('unity.png','unity2.png'),('Assets/Environments/','Assets/Matched/'),('(.39f,.07f,.65f)','(.18f,.025f,.20f)'),('Atan(.335f)','Atan(.375f)'),('light.intensity=.85f','light.intensity=.34f'),('.57f,.57f,.57f','.72f,.72f,.72f'),('if(!File.Exists(r.@out+"/mesh.f32"))return;', 'for(int n=0;n<240&&!File.Exists(r.@out+"/mesh.f32");n++)System.Threading.Thread.Sleep(500);')])

