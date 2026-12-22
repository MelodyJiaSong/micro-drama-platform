#include <stdint.h>
#include <string.h>
__declspec(dllexport) int unpack(uint32_t *dst, uint32_t *src, int n){
  int i=0;
  while(i<n){
      uint32_t cmd=src[i++];int a=cmd>>16,ct=cmd&65535;
      if(ct>n-i || a+ct>64000 || !ct)return -1;
      memcpy(dst+a,src+i,(size_t)ct*4);i+=ct;
  }
  return i;
}
__declspec(dllexport) void rgb(unsigned char *out,unsigned char *bgr,int n){
  for(int i=0;i<n;i++) {*(out++)=bgr[2];*(out++)=bgr[1];*(out++)=bgr[0];bgr+=4;}
}
