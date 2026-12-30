from pathlib import Path
import shutil
B=Path(__file__).resolve().parent
A=B.parent/'lotus_glow122'
for name in ('main.vert','main.frag','export.py','core.py','checkweb.py','served.py','deliver.py','metadata.py','raster.py','reopen.py','contact.py','linktest.py','check_pair.py','movie.py','bed.json','mix.m4a','bridge-asr.json','mixer.py','voice.py','hear.py'):
 p=A/name
 if p.suffix not in ['.py','.frag']:shutil.copyfile(p,B/name);continue
 s=p.read_text('utf8').replace('ep03_lotus_glow122','ep03_lotus_verify124').replace('双层预演122','双层预演124')
 if name=='raster.py':
  s=s.replace('mid={','mid={').replace("pr['beat'].value=float(max(0,min(1,(f-3255)/17,(3528-f)/5))*(.76+.23*math.cos((f-3308)*.123)))","pr['beat'].value=float(signal[f-1]);pr['ash'].value=float(np.clip((f-3532)/16,0,1))")
  s=s.replace('names,anim=',"signal=read(H/'pulse.json')\nnames,anim=")
 if name=='main.frag':
  s=s.replace('uniform float beat;', 'uniform float beat;uniform float ash;')
  s=s.replace('if(mode==2){frag=vec4(srgb(a.xyz),1);return;}', 'if(mode==2){frag=vec4(srgb(a.w==15.?mix(a.xyz,vec3(.19),ash):a.xyz),1);return;}')
  s=s[:s.index(' if(beat>0.')] + ''' if(k==15)lit=mix(lit,vec3(.29,.31,.31),ash);
 if(beat>0. && mode==0){
   if(k==13||k==14)lit=mix(vec3(.22,.25,.26),vec3(.98,.995,1.)*(.92+tx*.10),beat);
   vec3 focus=vec3(-.7,.7,.04);
   vec3 c=eye+ray*clamp(dot(focus-eye,ray),0.,d)-focus;
   c.z*=1.8;
   lit+=vec3(.77,.89,1.)*beat*(.28*exp(-dot(c,c)*2.2)+.07*exp(-dot(c,c)*.88));
 }
''' +s[s.index(' vec3 outc=srgb'):]
 if name=='export.py':
  s=s.replace(' mats.append([*a,kind', ''' root=o
 while root.parent:root=root.parent
 if root.name in ('渡叶·主控制','换叶站·对岸褐叶','换叶站·来路褐叶'):kind=15
 mats.append([*a,kind''')
 if name=='reopen.py':
  s=s.replace("objs['入口方砖·微光'].scale.x>.95","objs['入口方砖·微光'].scale.x>.95 and len(objs['入口方砖·微光'].children)==6")
 if name=='linktest.py':s=s.replace("[('入口方砖·微光'","[('归岸青叶',3460,(.1,.1,.1)),('入口方砖·微光'")
 if name=='deliver.py':
  s=s.replace("assert '青白' in combined","assert '白光' in combined")
  s=s.replace("id='s37-s37',title='荷叶水阵 · 循光踏阵 · 80 镜'","id='s34-s38-v124',title='荷叶水阵 · 循光踏阵 · 单砖引路 124'").replace('ep03_lotus_guanyin121','ep03_lotus_glow122')
 (B/name).write_text(s,'utf8')
