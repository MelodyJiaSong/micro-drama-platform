typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
#define API __declspec(dllexport)
static inline unsigned rd(const u8* p){return p[0]+256u*p[1];}
API int bitmap(const u8 *d, int n, u8 *output,u8 *alpha, int dw, int dh,int dx,int dy) {
    if(n>=8 && rd(d)==2 && rd(d+2)==0){d+=4;n-=4;}
    if(n<4)return -4;
    int w=rd(d), h=rd(d+2), a=4,i=0;
    if (w>4096 || h>4096 || w==0 || h==0)return -5;
    while (i<w*h && a<n) {
        int k=d[a++];
        if ((k&128) && k<=128+w) {i+=k-128;continue;}
        if(a+k>n || i+k>w*h)return -2;
        while(k){
            int x=i%w,y=i/w+dy;
            int t=w-x;if(t>k)t=k;
            int l=x+dx, r=l+t, skip=0;
            if(l<0){skip=-l;l=0;}if(r>dw)r=dw;
            if(l<r && y>=0 && y<dh) {
                memcpy(output+dw*y+l,d+a+skip,r-l);
                if(alpha)memset(alpha+dw*y+l,255,r-l);
            }
            i+=t;a+=t;k-=t;
        }
    }
    return i==w*h?a:-3;
}
API int drawmap(const u32 *m,const u8 *d,int n,u8 *output,u8 *alpha,int dw,int dh,int dx,int dy,int layer){
    int fail=0;
    for (int y=-1;y<130;y++) for(int h=0;h<2;h++) for(int x=-1;x<66;x++){
        int p=(y*64+x)*2+h;
        int bad=(x<0 || x>=64 || y<0 || y>=128);
        if(bad && layer) continue;
        u32 v=m[bad?0:p]>>(16*layer);
        int id=(int)((v&255)|((v>>4)&256))-layer;
        if(id<0)continue;
        if(id>=rd(d)) {if(layer)continue;id=(int)((m[0]&255)|((m[0]>>4)&256));}
        int pos=rd(d+2*id)*2;
        if(pos==0x18444)pos&=65535;
        if(pos>=n || bitmap(d+pos,n-pos,output,alpha,dw,dh,32*x+16*h-16+dx,y*16+8*h-8+dy)<0)fail++;
    }
    return fail;
}
