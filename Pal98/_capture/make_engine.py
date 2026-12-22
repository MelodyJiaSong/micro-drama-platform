from make_codec import *
import shutil,re,sys
src=Path('sdlpal')
build=Path('motor')
run=Path('run')
run.mkdir(exist_ok=True);build.mkdir(exist_ok=True)
for p in cd.parent.iterdir():
    if p.is_file() and p.suffix.lower() in ('.mkf','.msg','.dat') and not (run/p.name).is_file():
        shutil.copyfile(p,run/p.name)
def setfile(f,s):
    p=build/f
    if p.exists() and p.read_text('utf8')==s:return False
    p.write_text(s,'utf8');return True
cfg=(src/'win32/pal_config.h').read_text('utf8')
for k in ['PAL_HAS_PLATFORM_STARTUP','PAL_HAS_GLSL','PAL_HAS_NATIVEMIDI','PAL_HAS_JOYSTICKS','PAL_HAS_CONFIG_PAGE']:
    cfg=re.sub(r'(#\s*define\s+'+k+r'\s+)1',r'\g<1>0',cfg)
cfg=cfg.replace('SDL_WINDOW_SHOWN','SDL_WINDOW_HIDDEN')
cfg+=r'''
#include "control.h"
'''
changed=setfile('pal_config.h',cfg) or False
def replace(s,a,b,n=1):
    assert a in s,a
    return s.replace(a,b,n)
def insert(s,method,line):
    i=s.index('\n'+method+'(')
    i=s.index('\n{',i)+2
    return s[:i]+'\n   '+line+'\n'+s[i:]
def transform(f):
    s=(src/f).read_text('utf8')
    if f=='main.c':
        s=replace(s,'if (SDL_Init(PAL_SDL_INIT_FLAGS)', 'SDL_SetMainReady(); SDL_SetHint(SDL_HINT_VIDEODRIVER,"dummy"); SDL_SetHint(SDL_HINT_AUDIODRIVER,"dummy"); ctrl_init(argc,argv);\n   if (SDL_Init(SDL_INIT_VIDEO|SDL_INIT_TIMER)')
        s=replace(s,'PAL_TrademarkScreen();','if(ctrl_record) PAL_TrademarkScreen();')
        s=replace(s,'PAL_SplashScreen();','if(ctrl_record) PAL_SplashScreen();')
    if f=='video.c':
        s=replace(s,'SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC','SDL_RENDERER_SOFTWARE')
        s=insert(s,'VIDEO_ShowFrame','ctrl_video(gpScreenReal);return;')
        s=insert(s,'VIDEO_UpdateScreen','if(!ctrl_record){if(g_wShakeTime&&!lpRect)g_wShakeTime--;return;}')
    if f=='input.c':
        s=insert(s,'PAL_ProcessEvent','return;')
    if f=='util.c':
        s=replace(s,'lsrand((unsigned int)time(NULL));','lsrand(19770902u);')
        s=insert(s,'UTIL_Delay','ctrl_wait(ms);return;')
    if f=='game.c':
        s=replace(s,'(BYTE)PAL_OpeningMenu()','(BYTE)ctrl_slot; if(!ctrl_slot && ctrl_record) PAL_PlayAVI("3.avi")')
        s=replace(s,'PAL_StartFrame();','ctrl_step();\n      PAL_StartFrame();')
    if f=='text.c':
        s=replace(s,'if (SDL_TICKS_PASSED(SDL_GetTicks(), dwBeginningTicks))','if (SDL_TICKS_PASSED(SDL_GetTicks(), dwBeginningTicks))') if 'if (SDL_TICKS_PASSED(SDL_GetTicks(), dwBeginningTicks))' in s else s
        s=replace(s,'if (fabs(fMaxSeconds) > FLT_EPSILON', 'if (SDL_GetTicks()-dwBeginningTicks>=1250){ctrl_note("page",g_TextLib.bDialogPosition,g_TextLib.nCurrentDialogLine,0);break;}\n      if (fabs(fMaxSeconds) > FLT_EPSILON')
    if f=='play.c':
        s=insert(s,'PAL_WaitForKeyInternal','ctrl_wait(wTimeOut && wTimeOut<1100?wTimeOut:1100);PAL_ClearKeyState();return;')
        s=replace(s,'p->wTriggerScript = PAL_RunTriggerScript(p->wTriggerScript, wEventObjectID);','ctrl_note("touch",wEventObjectID,p->wTriggerScript,0);p->wTriggerScript = PAL_RunTriggerScript(p->wTriggerScript, wEventObjectID);')
        s=replace(s,'p->wTriggerScript = PAL_RunTriggerScript(p->wTriggerScript, k + 1);','ctrl_note("search",k+1,p->wTriggerScript,0);p->wTriggerScript = PAL_RunTriggerScript(p->wTriggerScript, k + 1);')
    if f=='uigame.c':
        s=insert(s,'PAL_ConfirmMenu','return ctrl_yes();')
        s=insert(s,'PAL_BuyMenu','ctrl_buy(wStoreNum);return;')
        s=insert(s,'PAL_SellMenu','ctrl_sell();return;')
        s=insert(s,'PAL_ItemUseMenu','return ctrl_subject();')
        s=insert(s,'PAL_EquipItemMenu','ctrl_equip(wItem);return;')
    if f=='itemmenu.c':s=insert(s,'PAL_ItemSelectMenu','return ctrl_item(wItemFlags);')
    if f=='battle.c':
        s=insert(s,'PAL_StartBattle','ctrl_battle(wEnemyTeam,fIsBoss);')
        s=replace(s,'i = PAL_BattleMain();','i = PAL_BattleMain();ctrl_note("result",i,g_Battle.iExpGained,g_Battle.iCashGained);')
        s=replace(s,'gpGlobals->fInBattle = FALSE;','gpGlobals->fInBattle = FALSE;ctrl_note("back",i,0,0);')
    if f=='fight.c':
        s=replace(s,'PAL_BattlePlayerValidateAction(wPlayerIndex);','PAL_BattlePlayerValidateAction(wPlayerIndex); ctrl_note("player",wPlayerRole,g_Battle.rgPlayer[wPlayerIndex].action.ActionType,g_Battle.rgPlayer[wPlayerIndex].action.wActionID);')
        s=insert(s,'PAL_BattleEnemyPerformAction','ctrl_note("foe",g_Battle.rgEnemy[wEnemyIndex].wObjectID,wEnemyIndex,g_Battle.rgEnemy[wEnemyIndex].e.wHealth);')
        s=replace(s,'PAL_BattleShowEnemyMagicAnim(wEnemyIndex, wMagic, sTarget);','ctrl_note("foemagic",wMagic,wEnemyIndex,sTarget);PAL_BattleShowEnemyMagicAnim(wEnemyIndex, wMagic, sTarget);')
    if f=='uibattle.c':
        s=replace(s,'case kBattleUISelectMove:','case kBattleUISelectMove:\n        if(ctrl_move())goto end;\n        g_InputState.dwKeyPress=kKeyForce;')
    if f=='script.c':
        s=replace(s,'wLastEventObject = wEventObjectID;','wLastEventObject = wEventObjectID; if(wScriptEntry) ctrl_trigger(wScriptEntry,wEventObjectID);')
        s=replace(s,'pScript = &(gpGlobals->g.lprgScriptEntry[wScriptEntry]);\n\n      UTIL_LogOutput(LOGLEVEL_DEBUG, "[SCRIPT]', 'pScript = &(gpGlobals->g.lprgScriptEntry[wScriptEntry]); ctrl_opcode(wScriptEntry,wEventObjectID,pScript->wOperation,pScript->rgwOperand[0]);\n\n      UTIL_LogOutput(LOGLEVEL_DEBUG, "[SCRIPT]')
        s=replace(s,'PAL_ReloadInNextTick(gpGlobals->bCurrentSaveSlot);','ctrl_note("reset",wScriptEntry,0,0);exit(23);')
        s=replace(s,'PAL_EndingScreen();','{ctrl_note("ending",wScriptEntry,wEventObjectID,0);PAL_EndingScreen();ctrl_note("credits",0,0,0);}')
        s=replace(s,'PAL_Shutdown(0);','ctrl_note("complete",wScriptEntry,wEventObjectID,0);ctrl_finish();PAL_Shutdown(0);')
    if f=='rngplay.c':s=insert(s,'PAL_RNGPlay','ctrl_note("rng",iNumRNG,iStartFrame,iEndFrame);')
    return s
srcs='battle ending fight font game global input itemmenu magicmenu main map overlay palcfg palcommon paldebug palette play res rngplay scene script text ui uibattle uigame util video yj1'.split()
compileall=changed or 'all' in sys.argv or (not (build/'control.h').exists()) or (build/'control.h').stat().st_mtime>(build/'main.obj').stat().st_mtime if (build/'main.obj').exists() else True
changedfiles=[]
for name in srcs:
    f=name+'.c'
    if setfile(f,transform(f)) or compileall or not (build/(name+'.obj')).exists():changedfiles.append('motor\\'+f)
for p in build.glob('ctrl*.c'):
    if compileall or not p.with_suffix('.obj').exists() or p.stat().st_mtime>p.with_suffix('.obj').stat().st_mtime:changedfiles.append(str(p))
cmd='cl /nologo /MD /utf-8 /O2 /std:c11 /MP8 /DSDL_MAIN_HANDLED /D_CRT_SECURE_NO_WARNINGS /DPAL_HAS_MP3=0 /DPAL_HAS_OGG=0 /DPAL_HAS_OPUS=0 /DNDEBUG /Ilib/SDL2-2.32.10/include /Imotor /Isdlpal /Isdlpal/sdl_compat /Fomotor\\ /c ' + ' '.join(changedfiles) + ' || exit /b 1\n'
exe='pal_rec.exe' if 'test' not in sys.argv else 'test_rec.exe'
compile((cmd if changedfiles else '')+'link /nologo /SUBSYSTEM:CONSOLE /OUT:'+exe+' motor\\*.obj lib/SDL2-2.32.10/lib/x64/SDL2.lib shell32.lib user32.lib advapi32.lib')
