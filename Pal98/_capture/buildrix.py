from make_codec import *
import shutil
sdl=Path("lib/SDL2-2.32.10")
shutil.copy2(sdl/'lib/x64/SDL2.dll','SDL2.dll')
Path('opl').mkdir(exist_ok=True)
args='cl /nologo /MP6 /O2 /EHsc /MD /utf-8 /DSDL_MAIN_HANDLED /D_CRT_SECURE_NO_WARNINGS /Ilib/SDL2-2.32.10/include /Isdlpal /Isdlpal/win32 /Isdlpal/sdl_compat /Foopl\\ rixout.cpp sdlpal/adplug/nuked_opl.c '+ ' '.join(str(p)for p in Path('sdlpal/adplug').glob('*.cpp'))+' /link /OUT:rixout.exe lib/SDL2-2.32.10/lib/x64/SDL2.lib'
compile(args)
