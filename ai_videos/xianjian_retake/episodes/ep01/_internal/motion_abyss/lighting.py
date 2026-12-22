from pathlib import Path
p=Path(__file__).parent/'play.py'
s=p.read_text('utf8').replace('void main(){\n vec3 ray=', '''float strata(vec3 q){
 float p=sin(q.x+.32*cos(q.z))*cos(q.y+sin(q.z*.7));
 return .51*p+.25*sin(2.2*q.x+q.y*.82+q.z*2.)+.15*cos(q.y*3.24+3.84*q.z+p)+.09*sin(6.07*q.x+8.8*q.z);
}
void main(){
 vec3 ray=''')
s=s.replace(' vec3 diffuse=albedo*',''' float rock=(1.-smoothstep(.454,.60,cd.x))*smoothstep(1.68,4.6,d);
 float large=strata(wp*vec3(.31,.37,.456));
 float grain=strata(wp*vec3(1.4,1.1,4.5)+vec3(large));
 float daylight=.76+.24*sin(wp.x*.119+wp.z*.08+wp.y*.053+.46*large);
 albedo*=1.+rock*(.157*large+.082*grain);
 vec3 diffuse=albedo*''').replace('env*facet*(1.-dusk*.13)+vec3(1.0,.939,.832)*k*(.16+sh*.64)','env*facet*(.93-dusk*.14)+vec3(1.0,.919,.763)*k*(.08+sh*.79)*daylight')
s=s.replace('diffuse+=albedo*rim*.28','diffuse+=albedo*rim*.22').replace('float deep=(1.-smoothstep(-37.,-4.,wp.z))*.89;', '''float wisps=strata(wp*vec3(.073,.099,.17)+vec3(.11*tm,0.,0.));
 float deep=(1.-smoothstep(-34.,3.,wp.z+wisps*6.5))*.89;
 haze=clamp(haze*(.91+.13*wisps)+.15*smoothstep(3.,30.,d)*(1.-smoothstep(3.,13.,wp.z+wisps*7.5)),0.,1.);
 cloud=mix(cloud,vec3(.91,.862,.746),.26*(1.-dusk)*daylight);
 diffuse*=mix(1.,.84+.21*daylight,rock);
 ''').replace('c+=.046*glow','c+=.025*glow').replace('.948*exp','.59*exp').replace('vec3(.732)','vec3(.792)')
s=s.replace('def render(idx):\n idx=int(idx);row=cam[idx];t=idx/24','''def render(idx,delta=0):
 idx=int(idx);row=cam[idx];t=(idx+delta)/24
 poses=tr[idx]
 if delta and 0<idx<len(tr)-1:
  j=idx+1 if delta>0 else idx-1
  u=abs(delta)
  row=row*(1-u)+cam[j]*u
  diff=tr[j]-poses
  valid=(np.abs(diff[:,:,3]).max(axis=1)<3.) & (np.any(tr[j],axis=(1,2))) & np.any(poses,axis=(1,2))
  poses=poses+u*diff*valid[:,None,None]
''').replace('mats.write(tr[idx]','mats.write(poses').replace('   im=render(idx)','   im=np.mean([render(idx,d) for d in [-1/6,0,1/6]],axis=0,dtype=np.float32).round().astype(np.uint8)')
p.write_text(s,'utf-8')

