#include <windows.h>
__declspec(dllexport) DWORD NvOptimusEnablement=1;
__declspec(dllexport) DWORD AmdPowerXpressRequestHighPerformance=1;
int wmain(int argc,wchar_t **argv) {
    HMODULE dll=LoadLibraryW(argv[1]);
    if(!dll) return 2;
    typedef int (*proc)(int,wchar_t**);
    return ((proc)GetProcAddress(dll,"Py_Main"))(argc-2,argv+2);
}
