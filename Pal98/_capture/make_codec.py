# Compile the PAL98 file format routines against SDLPal's GPLv3 YJ2 decoder.
from pathlib import Path
import subprocess,os
cd=Path(__file__).resolve().parent
os.chdir(cd)
vc=r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat'
def compile(cmd):
    (cd/'compile.cmd').write_text('@echo off\ncall "'+vc+'" > nul\n'+cmd+'\n',encoding='ascii')
    subprocess.run(['cmd.exe','/d','/c','compile.cmd'],check=True)
if __name__=='__main__':
    s=(cd/'sdlpal/yj1.c').read_text('utf8')
    yj=s[s.index('typedef struct _YJ2_TreeNode'):s.index('INT (*Decompress)')]
    yj=yj.replace('YJ2_Decompress(', 'YJ2_Decompress(').replace('INT\n\tYJ2_Decompress','__declspec(dllexport) INT\n\tYJ2_Decompress')
    yj=yj.replace('pre = dest - pos - 1;', 'if (len<=pos || len+val-0xfd>Length) {free(tree.list);free(tree.node);return -2;} pre = dest - pos - 1;').replace('*dest++ = (unsigned char)val;', 'if (len>=Length) {free(tree.list);free(tree.node);return -3;} *dest++ = (unsigned char)val;').replace('return Length;','return len;')
    Path('decode.c').write_text(s[:s.index('#include')]+'''
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define SDL_SwapLE32(x) (x)
typedef int INT;
typedef void *LPVOID;
typedef const void *LPCVOID;
'''+yj+Path('tiles.c').read_text(),encoding='utf8')
    compile('cl /nologo /utf-8 /O2 /LD decode.c /link /OUT:codec.dll')
