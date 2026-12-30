"""Local keyboard adapter for the project's SDLPal recorder. Recompile only in c1's own directory."""
from pathlib import Path
import hashlib, json, shutil, subprocess, os

home=Path(__file__).resolve().parent
repo=next(p for p in home.parents if (p/'Pal98/_capture').is_dir())
src=repo/'Pal98/_capture'
engine=src/'motor'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

keyboard=r"""
static void c1_keyboard(void) {
   char line[128];
   int state=g_Battle.UI.state, m=g_Battle.UI.MenuState, idx=g_Battle.UI.wCurPlayerIndex;
   int role=gpGlobals->rgParty[idx].wPlayerRole, count=0;
   if (state==kBattleUIWait || g_Battle.UI.fAutoAttack || !gpGlobals->g.PlayerRoles.rgwHP[role] || gpGlobals->rgPlayerStatus[role][kStatusSleep] || gpGlobals->rgPlayerStatus[role][kStatusParalyzed] || gpGlobals->rgPlayerStatus[role][kStatusConfused]) return;
   for(int j=0;j<=g_Battle.wMaxEnemyIndex;j++)
      if(g_Battle.rgEnemy[j].wObjectID) count++;
   g_InputState.dir=kDirUnknown;
   g_InputState.dwKeyPress=0;
   if(state==kBattleUISelectTargetPlayerAll || state==kBattleUISelectTargetEnemyAll ||
      (state==kBattleUISelectTargetPlayer && gpGlobals->wMaxPartyMemberIndex==0) ||
      (state==kBattleUISelectTargetEnemy && count==1)) return;
   for(;;){
      printf(">%u %d %d %d %d %d %d %d %d %d %d\n",ctrl_ms,role,state,m,
        g_Battle.UI.wSelectedAction,g_Battle.UI.wObjectID,(short)g_Battle.UI.iSelectedIndex,count,
        gpGlobals->g.PlayerRoles.rgwHP[role],gpGlobals->g.PlayerRoles.rgwMP[role],PAL_GetPlayerCooperativeMagic(role));
      fflush(stdout);
      if(!fgets(line,sizeof(line),stdin)||line[0]=='Q'){ctrl_note("suspend",role,state,m);ctrl_finish();exit(0);}
      if(line[0]=='P'){
         FILE* fp=fopen("screen.pal","wb");fwrite(gpScreen->format->palette->colors,4,256,fp);
         fwrite(gpScreen->pixels,1,64000,fp);fclose(fp);continue;
      }
      if(line[0]!=':'){ctrl_note("key_error",line[0],role,m);ctrl_finish();exit(31);}
      switch(line[1]){
         case 'u':g_InputState.dir=kDirNorth; g_InputState.dwKeyPress=kKeyUp;break;
         case 'd':g_InputState.dir=kDirSouth; g_InputState.dwKeyPress=kKeyDown;break;
         case 'l':g_InputState.dir=kDirWest; g_InputState.dwKeyPress=kKeyLeft;break;
         case 'r':g_InputState.dir=kDirEast; g_InputState.dwKeyPress=kKeyRight;break;
         case 'h':g_InputState.dwKeyPress=kKeyHome;break;
         case 'e':g_InputState.dwKeyPress=kKeyEnd;break;
         case 'x':g_InputState.dwKeyPress=kKeySearch;break;
         case 'c':g_InputState.dwKeyPress=kKeyMenu;break;
         case 'g':g_InputState.dwKeyPress=kKeyDefend;break;
         case 'f':g_InputState.dwKeyPress=kKeyFlee;break;
         case 'w':g_InputState.dwKeyPress=kKeyRepeat;break;
         case 'i':g_InputState.dwKeyPress=kKeyUseItem;break;
         case 't':g_InputState.dwKeyPress=kKeyThrowItem;break;
         case 'a':g_InputState.dwKeyPress=kKeyAuto;break;
         case '.':break;
         default: ctrl_finish();exit(32);
      }
      ctrl_note("key",role,line[1],state*10+m);
      return;
   }
}
"""
def replace(code,a,b):
    if code.count(a)!=1: raise RuntimeError((a,code.count(a)))
    return code.replace(a,b)
def build():
    out=home/'runtime';out.mkdir(exist_ok=True)
    files={n:(engine/(n+'.c')).read_text('utf8') for n in ['uibattle','ctrl','fight','magicmenu','battle']}
    ui=files['uibattle']
    ui=replace(ui,'        if(ctrl_move())goto end;\n        g_InputState.dwKeyPress=kKeyForce;','')
    ui=replace(ui,'   if (g_InputState.dwKeyPress & kKeyAuto)','   if(g_Battle.Phase != kBattlePhasePerformAction) c1_keyboard();\n   if (g_InputState.dwKeyPress & kKeyAuto)')
    files['uibattle']=replace(ui,'#include "main.h"','#include "main.h"\n'+keyboard)
    ctrl=replace(files['ctrl'],'   printf("i");',r'''   printf("z%d %d %d\n",G->Exp.rgPrimaryExp[0].wExp,G->g.rgLevelUpExp[R.rgwLevel[0]],PAL_GetPlayerCooperativeMagic(0));
   printf("i");''')
    ctrl=replace(ctrl,"      if(cmd=='Q')",'''      if(cmd=='!'){ctrl_wait(v);continue;}
      if(cmd=='Q')''')
    files['ctrl']=ctrl
    magic=replace(files['magicmenu'],'   // Create the box.',r'''   if(g_iNumMagic) {
       ctrl_note("cursor",rgMagicItem[g_iCurrentItem].wMagic,rgMagicItem[g_iCurrentItem].wMP,rgMagicItem[g_iCurrentItem].fEnabled);
       if (gpGlobals->fInBattle) printf("=%d %d %d %d\n",g_iCurrentItem,rgMagicItem[g_iCurrentItem].wMagic,rgMagicItem[g_iCurrentItem].wMP,rgMagicItem[g_iCurrentItem].fEnabled);
   }
   // Create the box.''')
    files['magicmenu']=magic
    files['battle']=replace(files['battle'],'if (PAL_AddMagic(w, gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic))\n         {','''if (PAL_AddMagic(w, gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic))
         {
            ctrl_note("learn",w,gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic,gpGlobals->g.PlayerRoles.rgwLevel[w]);''')
    fight=replace(files['fight'],'   SHORT origTarget =','''   ctrl_note("select_target",wPlayerRole,g_Battle.rgPlayer[wPlayerIndex].action.sTarget,g_Battle.rgPlayer[wPlayerIndex].action.wActionID);
   SHORT origTarget =''')
    fight=replace(fight,'   PAL_BattleShowPlayerPreMagicAnim(wPlayerIndex,\\n'.replace('\\n','\n'),'''   ctrl_note("begin_magic",wPlayerRole,wObject,sTarget);
      PAL_BattleShowPlayerPreMagicAnim(wPlayerIndex,
''')
    def add_state(label):
        return f'''for(int n=0;n<=gpGlobals->wMaxPartyMemberIndex;n++) {{
          int r=gpGlobals->rgParty[n].wPlayerRole;ctrl_note("hp_{label}",r,gpGlobals->g.PlayerRoles.rgwHP[r],gpGlobals->g.PlayerRoles.rgwMP[r]);
      }}
      for(int n=0;n<=g_Battle.wMaxEnemyIndex;n++) if(g_Battle.rgEnemy[n].wObjectID)
          ctrl_note("enemy_{label}",n,g_Battle.rgEnemy[n].wObjectID,(short)g_Battle.rgEnemy[n].e.wHealth);
      '''
    for label,a in [('start','ctrl_note("select_target",'),('pre','ctrl_note("begin_magic",'),('post','PAL_BattleDisplayStatChange();\n      PAL_BattleShowPostMagicAnim();\n      PAL_BattleDelay(5, 0, TRUE);'),('threat','ctrl_note("foe",')]:
        fight=fight.replace(a,add_state(label)+a) if label=="post" else replace(fight,a,add_state(label)+a)
    files['fight']=fight
    files['battle']=replace(files['battle'],'         if (gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic == 0 ||','''         if (w==0 && gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic) {
            int candidate=gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic;
            ctrl_note("level_check",candidate,gpGlobals->g.lprgLevelUpMagic[j].m[w].wLevel,gpGlobals->g.PlayerRoles.rgwLevel[w]);
         }
         if (gpGlobals->g.lprgLevelUpMagic[j].m[w].wMagic == 0 ||''')
    files['ctrl']=replace(files['ctrl'],'   printf("i");',r'''   for (int n=0;n<MAX_INVENTORY;n++) {
       int it=G->rgInventory[n].wItem;
       if(it && G->rgInventory[n].nAmount) {
           LPCWSTR s=PAL_GetWord(it); printf("o%d ",it);
           while(s&&*s) printf("%04x",*s++);puts("");
       }
   }
   for(int n=0;n<MAX_PLAYER_EQUIPMENTS;n++) {
       int it=R.rgwEquipment[n][0];
       if(it){LPCWSTR s=PAL_GetWord(it); printf("o%d ",it); while(s&&*s) printf("%04x",*s++);puts("");}
   }
   printf("i");''')
    files['ctrl']=replace(files['ctrl'],'   if(say && strcmp(e,"sfx")',r'''   if(!strcmp(e,"level_check") || (!strcmp(e,"player") && (b==3 || b==4))) {
       int it=!strcmp(e,"level_check")?a:c;
       if(it>0){LPCWSTR s=PAL_GetWord(it);printf("o%d ",it);while(s&&*s) printf("%04x",*s++);puts("");}
   }
   if(say && strcmp(e,"sfx")''')
    for n,s in files.items():(out/(n+'.c')).write_text(s,'utf8')
    unchanged=[p for p in engine.glob('*.obj') if p.stem not in files]
    for p in unchanged+[src/'SDL2.dll']:shutil.copy2(p,out/p.name)
    vc=Path(r'C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat')
    includes=[src/'lib/SDL2-2.32.10/include',engine,src/'sdlpal',src/'sdlpal/sdl_compat']
    cmds=['@echo off',f'call "{vc}" > nul','cl /nologo /MD /utf-8 /O2 /std:c11 /MP2 /DSDL_MAIN_HANDLED /D_CRT_SECURE_NO_WARNINGS /DPAL_HAS_MP3=0 /DPAL_HAS_OGG=0 /DPAL_HAS_OPUS=0 /DNDEBUG '+ ' '.join(f'/I"{p}"' for p in includes)+' /c '+' '.join(n+'.c' for n in files)+' || exit /b 1',
          f'link /nologo /SUBSYSTEM:CONSOLE /OUT:c1_keys03.exe *.obj "{src}/lib/SDL2-2.32.10/lib/x64/SDL2.lib" shell32.lib user32.lib advapi32.lib']
    (out/'build.cmd').write_text('\n'.join(cmds)+'\n',encoding='ascii')
    subprocess.run(['cmd.exe','/d','/c','build.cmd'],check=True,cwd=out)
    sources=[engine/(n+'.c') for n in files]+unchanged+[src/'pal_rec.exe',Path(__file__),out/'c1_keys03.exe']
    (out/'build_inputs.json').write_text(json.dumps({p.relative_to(repo).as_posix():sha(p) for p in sources},ensure_ascii=False,indent=2),'utf8')
    print(out/'c1_keys03.exe',sha(out/'c1_keys03.exe'))
if __name__=='__main__':build()
