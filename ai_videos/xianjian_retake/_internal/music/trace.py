import json,os,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[3]
out=root/'.cache/xianjian_music'
out.mkdir(exist_ok=True,parents=True)
src=root/'Pal98/_capture'
os.chdir(src)
rix=Path('sdlpal/adplug/rix.cpp').read_text()
rix=rix.replace('using namespace std;', 'using namespace std;\nint tick=0;').replace('switch(ctrl&0xF0)','if(ctrl>=0x90) printf("%d %d %d %d %d\\n", tick,ctrl>>4,ctrl&15,band_low,rhythm);\n      switch(ctrl&0xF0)')
rix=rix.replace('rix_get_ins(); rix_90_pro','rix_get_ins(); printf("%d 13 %d %d %d\\n",tick,ctrl&15,insbuf[14],insbuf[21]); rix_90_pro')
(out/'trace.cpp').write_text(rix+"""
class Silent:public Copl {public: void init(){} void write(int,int){} void update(short*,int){}};
int main(int argc,char**argv){
 Silent op; CProvider_Filesystem pro; CrixPlayer player(&op);
 if(!player.load("../mus.mkf",pro))return 4;
 player.rewind(atoi(argv[1]));
 while(player.update() && tick<20000)tick++;
 printf("%d 0 0 0 0\\n",tick);return tick>=20000;
}
""")
vc=r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
(out/'trace.cmd').write_text('@echo off\ncall "'+vc+'" > nul\n'+r'cl /nologo /O2 /EHsc /MD /utf-8 /DSDL_MAIN_HANDLED /D_CRT_SECURE_NO_WARNINGS /Ilib/SDL2-2.32.10/include /Isdlpal /Isdlpal/adplug /Isdlpal/win32 /Isdlpal/sdl_compat /Fo'+str(out/'trace.obj')+' '+str(out/'trace.cpp')+' opl/player.obj opl/binfile.obj opl/binio.obj opl/fprovide.obj /link /OUT:'+str(out/'trace.exe')+' lib/SDL2-2.32.10/lib/x64/SDL2.lib\n')
subprocess.run(['cmd.exe','/d','/c',str(out/'trace.cmd')],check=True)
os.environ['PATH']=str(src)+';'+os.environ['PATH']
for t in json.load(open(root/'ai_videos/xianjian_retake/_internal/music/catalog.json',encoding='utf8'))['tracks']:
 k=t['id']
 msg=subprocess.check_output([str(out/'trace.exe'),str(k)])
 target=here/'performance'/f'{k:03}.txt'
 if target.exists():
  if target.read_bytes().splitlines()!=msg.splitlines():
   raise ValueError(f'Playback events changed for {k}')
 else:
  target.parent.mkdir(exist_ok=True)
  target.write_bytes(msg)
 print(k,len(msg.splitlines()))
