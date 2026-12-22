#include "main.h"
#include <io.h>
int ctrl_record,ctrl_slot;
unsigned ctrl_ms;
static unsigned steps,guard,bt,act,team,mode,trace;
static int req,role,subj,choicen,buy[512],sell[512],note_count,last_pc,last_id;
static char choices[255];
static FILE *logfptr,*mov;
static int say;
static uint32_t oldfr[64000],packbuf[131000],nframe;
static unsigned lasttime;
#define G gpGlobals
#define R (gpGlobals->g.PlayerRoles)
#define SC (G->g.rgScene[G->wNumScene-1])
#define PX (PAL_X(G->viewport)+PAL_X(G->partyoffset))
#define PY (PAL_Y(G->viewport)+PAL_Y(G->partyoffset))
#define UI (g_Battle.UI)
void ctrl_init(int argc, char**argv) {
   ctrl_slot=argc>1?atoi(argv[1]):0;ctrl_record=argc>2?atoi(argv[2]):0;
   if(ctrl_record) mov=fopen("frames.dat","wb");
   logfptr=fopen("events.tsv","w");
   if(mov)setvbuf(mov,NULL,_IOFBF,1024*1024);
   setvbuf(logfptr,NULL,_IOFBF,65536);
   setvbuf(stdout,NULL,_IOFBF,65536);
   trace=1;
}
void ctrl_wait(unsigned t){
   ctrl_ms+=t;
   if(ctrl_ms-guard>3600000u){fprintf(stderr,"Stopped at wait %u %u %d\n",steps,ctrl_ms,last_pc);exit(76);}
}
void ctrl_finish(void){
   if(logfptr){fclose(logfptr);logfptr=NULL;}
   if(mov){fclose(mov);mov=NULL;}
}
void ctrl_video(SDL_Surface *s) {
   if(!ctrl_record || !mov || !s || !s->pixels) return;
   uint32_t *p=s->pixels;
   int full=(nframe%256==0);
   if(!full && !memcmp(oldfr,p,256000))return;
   int end=0,n=0,k=0;
   if(full){packbuf[n++]=64000;memcpy(packbuf+n,p,256000);n+=64000;}
   else while(k<64000) {
      while(k<64000 && oldfr[k]==p[k])k++;
      if(k==64000)break;
      int a=k;
      for(;;){
         end=k+6;if(end>64000)end=64000;
         k++;while(k<end && oldfr[k]==p[k])k++;
         if(k>=end)break;
      }
      packbuf[n++]=(a<<16)|(k-a);memcpy(packbuf+n,p+a,4*(k-a));n+=k-a;
   }
   uint32_t meta[]={ctrl_ms,steps,G->wNumScene,PX,PY,G->wPartyDirection,G->fInBattle,G->wNumPalette+G->fNightPalette*256,nframe,n};
   fwrite(meta,4,10,mov);fwrite(packbuf,4,n,mov);
   memcpy(oldfr,p,256000);nframe++;lasttime=ctrl_ms;
}
void ctrl_note(const char* e,int a,int b,int c) {
   if(!logfptr)return;
   if(++note_count>1500000){fprintf(stderr,"script loop at %u %d %d\n",steps,last_pc,last_id);exit(45);}
   fprintf(logfptr,"%u\t%u\t%d\t%d\t%d\t%s\t%d\t%d\t%d\t%u\n",ctrl_ms,steps,G->wNumScene,PX,PY,e,a,b,c,nframe);
   if(say && strcmp(e,"sfx")&&strcmp(e,"op")&&strcmp(e,"trigger")&&strcmp(e,"page"))
       printf("!%s %d %d %d\n",e,a,b,c);
}
void ctrl_trigger(int pc,int who) {if(trace)ctrl_note("trigger",pc,who,0);}
void ctrl_opcode(int pc,int who,int op,int v){
   last_pc=pc;last_id=who;
   if(op==65535)ctrl_note("msg",v,pc,who);
   else if(op>=59&&op<=62)ctrl_note("box",op,v,pc);
   else if(trace)ctrl_note("op",pc,op,who);
}
#include "combat.inc"
void ctrl_battle(int id,int boss) {
   guard=ctrl_ms;bt++;team=id;act=0;
   ctrl_note("battle",id,boss,G->wNumBattleField);
   for(int i=0;i<=G->wMaxPartyMemberIndex;i++){
      int r=G->rgParty[i].wPlayerRole;
      ctrl_note("combatant",r,R.rgwHP[r],R.rgwMP[r]);
   }
}
int ctrl_move(void){
   int i=UI.wCurPlayerIndex,r=G->rgParty[i].wPlayerRole;
   if(++act>3000)exit(39);
   if(mode>=3)return tactic(i,r,act<=nplanned?planned[act-1]:0);
   if(mode==1 || (!mode && !g_Battle.fIsBoss && act%3!=1)){
      UI.wActionType=kBattleActionAttack;UI.iSelectedIndex=PAL_PlayerCanAttackAll(r)?-1:PAL_BattleSelectAutoTarget();
      PAL_BattleCommitAction(0);return 1;
   }
   return 0;
}
WORD ctrl_item(int flags){
   int it=req;req=0;
   if(it>0 && it<MAX_OBJECTS && (G->g.rgObject[it].item.wFlags&flags) && PAL_GetItemAmount(it)>0)return it;
   if(it)ctrl_note("missing",it,flags,0);
   return 0;
}
WORD ctrl_subject(void){
   if(subj++)return MENUITEM_VALUE_CANCELLED;
   for(int j=0;j<=G->wMaxPartyMemberIndex;j++)if(G->rgParty[j].wPlayerRole==role)return role;
   return MENUITEM_VALUE_CANCELLED;
}
void ctrl_equip(WORD it){
   int r=ctrl_subject();
   if(r<MAX_PLAYER_ROLES && (G->g.rgObject[it].item.wFlags&(kItemFlagEquipableByPlayerRole_First<<r))){
       G->g.rgObject[it].item.wScriptOnEquip=PAL_RunTriggerScript(G->g.rgObject[it].item.wScriptOnEquip,r);ctrl_note("equip",it,r,0);
   }
}
void ctrl_buy(int store){
   ctrl_note("shop",store,G->dwCash,0);
   for(int j=0;j<MAX_STORE_ITEM;j++){
      WORD it=G->g.lprgStore[store].rgwItems[j];
      if(it>0 && it<512){
         int price=G->g.rgObject[it].item.wPrice;
         while(buy[it]>0 && price<=G->dwCash && PAL_GetItemAmount(it)<99){
            G->dwCash-=price;PAL_AddItemToInventory(it,1);buy[it]--;ctrl_note("bought",it,price,G->dwCash);
         }
      }
   }
   memset(buy,0,sizeof(buy));
}
void ctrl_sell(void){
   ctrl_note("seller",0,G->dwCash,0);
   for(int it=1;it<512;it++){
      if(G->g.rgObject[it].item.wFlags&kItemFlagSellable){
         while(sell[it]>0 && PAL_GetItemAmount(it)>0){
            PAL_AddItemToInventory(it,-1);G->dwCash+=G->g.rgObject[it].item.wPrice/2;sell[it]--;ctrl_note("sold",it,0,G->dwCash);
         }
      }
   }
   memset(sell,0,sizeof(sell));
}
int ctrl_yes(void){
   int y=choices[choicen]?choices[choicen++]=='1':1;
   ctrl_note("choice",last_pc,y,last_id);ctrl_wait(400);return y;
}
static void status(void){
   printf("@%u %d %d %d %d %d %u %d %d %d %d %d %d\n",steps,G->wNumScene,PX,PY,G->wPartyDirection,G->fEnteringScene,ctrl_ms,G->dwCash,SC.wMapNum,G->wNumMusic,G->wNumPalette,G->fNightPalette,bt);
   for(int j=0;j<=G->wMaxPartyMemberIndex;j++){
      int r=G->rgParty[j].wPlayerRole;
      printf("p%d %d %d %d %d %d",r,R.rgwLevel[r],R.rgwHP[r],R.rgwMaxHP[r],R.rgwMP[r],R.rgwMaxMP[r]);
      for(int i=0;i<MAX_PLAYER_EQUIPMENTS;i++)printf(" %d",R.rgwEquipment[i][r]);
      for(int i=0;i<MAX_PLAYER_MAGICS;i++)if(R.rgwMagic[i][r])printf(" %d",R.rgwMagic[i][r]);puts("");
   }
   printf("i");
   for(int i=0;i<MAX_INVENTORY;i++)if(G->rgInventory[i].wItem&&G->rgInventory[i].nAmount)printf(" %d %d",G->rgInventory[i].wItem,G->rgInventory[i].nAmount);
   puts("");
   for(int i=SC.wEventObjectIndex;i<G->g.rgScene[G->wNumScene].wEventObjectIndex;i++){
      LPEVENTOBJECT p=&G->g.lprgEventObject[i];
      printf("e%d %d %d %d %d %d %d %d %d %d\n",i+1,p->x,p->y,p->sState,p->wTriggerMode,p->wSpriteNum,p->wTriggerScript,p->wAutoScript,p->sVanishTime,p->wDirection);
   }
   puts(".");fflush(stdout);fflush(logfptr);
}
void ctrl_step(void){
   static char ln[4096],*ptr="";
   int v,w,d;char cmd;
   g_InputState.dir=kDirUnknown;g_InputState.prevdir=kDirUnknown;
   guard=ctrl_ms;note_count=0;
   while(1){
      if(*ptr){cmd=*ptr++;if(cmd>='0'&&cmd<='3'){g_InputState.dir=(PALDIRECTION)(cmd-'0');break;}
          if(cmd=='x'){g_InputState.dwKeyPress=kKeySearch;break;}
          if(cmd=='.')break;
          continue;
      }
      ptr="";
      if(!fgets(ln,sizeof(ln),stdin)){ctrl_note("stop",G->wNumScene,PX,PY);ctrl_finish();exit(0);}
      cmd=ln[0];v=w=0;
      sscanf(ln+1,"%d %d",&v,&w);
      if(cmd=='?'){status();continue;}
      if(cmd=='G'){ptr=ln+1;continue;}
      if(cmd=='U'||cmd=='E'){req=v;role=w;subj=0;g_InputState.dwKeyPress=cmd=='U'?kKeyUseItem:kKeyThrowItem;ctrl_note(cmd=='U'?"use":"wear",v,w,0);break;}
      if(cmd=='S'){if(v>=1&&v<=5){PAL_SaveGame(v,(WORD)steps);ctrl_note("save",v,0,0);}continue;}
      if(cmd=='M'){mode=v;continue;}
      if(cmd=='A'){
         char*sp=ln+1;nplanned=0;
         while(nplanned<200){char*end;int n=strtol(sp,&end,10);if(end==sp)break;planned[nplanned++]=n;sp=end;}
         continue;
      }
      if(cmd=='H'){int tg=0;sscanf(ln+1,"%d %d %d",&v,&w,&tg);field_cast(v,w,tg);continue;}
      if(cmd=='R' && !mov){mov=fopen("frames.dat","wb");ctrl_record=1;continue;}
      if(cmd=='C'){choicen=0;choices[0]=0;sscanf(ln+1,"%250s",choices);continue;}
      if(cmd=='B'&&v>0&&v<512){buy[v]=w;continue;}
      if(cmd=='L'&&v>0&&v<512){sell[v]=w;continue;}
      if(cmd=='V'){say=v;continue;}
      if(cmd=='T'){trace=v;continue;}
      if(cmd=='K'){ctrl_note("mark",v,w,0);continue;}
      if(cmd=='P'){
         FILE*f=fopen("screen.pal","wb");fwrite(gpScreen->format->palette->colors,4,256,f);fwrite(gpScreen->pixels,1,64000,f);fclose(f);
         continue;
      }
      if(cmd=='Q'){ctrl_note("stop",G->wNumScene,PX,PY);ctrl_finish();exit(0);}
   }
   steps++;ctrl_note("step",g_InputState.dir,g_InputState.dwKeyPress,G->wPartyDirection);
}
int AUDIO_OpenDevice(void){return 0;}
void AUDIO_CloseDevice(void){}
BOOL AUDIO_CD_Available(void){return 0;}
BOOL AUDIO_PlayCDTrack(INT track){return 0;}
void AUDIO_PlayMusic(INT n,BOOL loop,FLOAT fade){ctrl_note("music",n,loop,(int)(fade*1000));}
void AUDIO_PlaySound(INT n){ctrl_note("sfx",n,0,0);}
void AUDIO_EnableSound(BOOL b){}
void AUDIO_EnableMusic(BOOL b){}
BOOL AUDIO_SoundEnabled(void){return 1;}
BOOL AUDIO_MusicEnabled(void){return 1;}
void PAL_AVIInit(void){}
void PAL_AVIShutdown(void){}
BOOL PAL_PlayAVI(const char*path){int n=atoi(path);ctrl_note("avi",n,0,0);return n>=1&&n<=6;}
