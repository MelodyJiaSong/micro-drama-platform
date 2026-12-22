@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" > nul
cl /nologo /MD /utf-8 /O2 /std:c11 /MP8 /DSDL_MAIN_HANDLED /D_CRT_SECURE_NO_WARNINGS /DPAL_HAS_MP3=0 /DPAL_HAS_OGG=0 /DPAL_HAS_OPUS=0 /DNDEBUG /Ilib/SDL2-2.32.10/include /Imotor /Isdlpal /Isdlpal/sdl_compat /Fomotor\ /c motor\fight.c motor\game.c motor\ctrl.c || exit /b 1
link /nologo /SUBSYSTEM:CONSOLE /OUT:pal_rec.exe motor\*.obj lib/SDL2-2.32.10/lib/x64/SDL2.lib shell32.lib user32.lib advapi32.lib
