"""Read-only event log on top of C1's existing keyboard recorder. Reuse actual game objects. Do not write PAL data."""
from build_input import *
import difflib
out=home/'runtime/meter'
studio=home/'runtime'
def build_extra():
    out.mkdir(exist_ok=True)
    assert not (out/'c1_meter04.exe').exists()
    previous=json.loads((studio/'build_inputs.json').read_text('utf8'))
    for p,q in previous.items():assert sha(repo/p)==q,p
    before=(studio/'fight.c').read_text('utf8');c=before
    def add(anchor,report,after=False,number=1):
        nonlocal c
        if c.count(anchor)!=number:raise AssertionError((anchor,c.count(anchor)))
        c=c.replace(anchor,anchor+'\n'+report if after else report+'\n'+anchor)
    # Never call gameplay routines here. Log existing scalar reads and events only.
    add('   return wDexterity;',r'''   ctrl_note("dexterity",wPlayerRole,wDexterity,gpGlobals->rgPlayerStatus[wPlayerRole][kStatusHaste]);''')
    add('                  gpGlobals->rgPlayerStatus[wPlayerRole][j]--;',r'''                  ctrl_note("tick",wPlayerRole,j,gpGlobals->rgPlayerStatus[wPlayerRole][j]);''')
    add('      ctrl_note("select_target",',r'''   for(int h=0;h<kStatusAll;h++)if(gpGlobals->rgPlayerStatus[wPlayerRole][h])
        ctrl_note("status",wPlayerRole,h,gpGlobals->rgPlayerStatus[wPlayerRole][h]);''')
    add('ctrl_note("hp_post",r,gpGlobals->g.PlayerRoles.rgwHP[r],gpGlobals->g.PlayerRoles.rgwMP[r]);',r'''          for(int h=0;h<kStatusAll;h++)if(gpGlobals->rgPlayerStatus[r][h])
              ctrl_note("after",r,h,gpGlobals->rgPlayerStatus[r][h]);''',after=True,number=c.count('ctrl_note("hp_post",r,gpGlobals->g.PlayerRoles.rgwHP[r],gpGlobals->g.PlayerRoles.rgwMP[r]);'))
    add('            sDamage += RandomLong(1, 2);\n\n            if (RandomLong(0, 5)',r'''            ctrl_note("roll",wPlayerRole,t,sDamage);''')
    add('            g_Battle.rgEnemy[sTarget].e.wHealth -= sDamage;\n\n            if (t == 0)',r'''            ctrl_note("blow",wPlayerRole,sTarget,sDamage);
            ctrl_note("before_blow",sTarget,g_Battle.rgEnemy[sTarget].wObjectID,(short)g_Battle.rgEnemy[sTarget].e.wHealth);''')
    add('            PAL_BattleShowPlayerAttackAnim(wPlayerIndex, fCritical);',r'''            ctrl_note("swing",wPlayerRole,t,fCritical);''',number=2)
    add('      if (iCoverIndex != -1)\n      {\n         iSound =',r'''      ctrl_note("guard",wPlayerRole,iCoverIndex,fAutoDefend);
      ctrl_note("incoming",wPlayerRole,g_Battle.rgEnemy[wEnemyIndex].wObjectID,g_Battle.rgPlayer[sTarget].fDefending);''')
    add('         if (gpGlobals->rgPlayerStatus[wPlayerRole][kStatusProtect])\n         {\n            sDamage /= 2;\n         }',r'''         ctrl_note("pre_ward",wPlayerRole,sDamage,gpGlobals->rgPlayerStatus[wPlayerRole][kStatusProtect]);''')
    add('         if (gpGlobals->rgPlayerStatus[wPlayerRole][kStatusProtect])\n         {\n            sDamage /= 2;\n         }',r'''         ctrl_note("post_ward",wPlayerRole,sDamage,gpGlobals->rgPlayerStatus[wPlayerRole][kStatusProtect]);''',after=True)
    add('   if (g_Battle.rgEnemy[wTarget].e.nStealItem > 0 &&',r'''   ctrl_note("pocket",wTarget,g_Battle.rgEnemy[wTarget].e.wStealItem,g_Battle.rgEnemy[wTarget].e.nStealItem);''')
    add('         gpGlobals->dwCash += c;\n\n         if (c > 0)',r'''         ctrl_note("coins",wTarget,c,gpGlobals->dwCash);''')
    add('         PAL_AddItemToInventory(g_Battle.rgEnemy[wTarget].e.wStealItem, 1);',r'''         ctrl_note("received",wTarget,g_Battle.rgEnemy[wTarget].e.wStealItem,g_Battle.rgEnemy[wTarget].e.nStealItem);''',after=True)
    (out/'fight.c').write_text(c,'utf8')
    delta=''.join(difflib.unified_diff(before.splitlines(True),c.splitlines(True),fromfile='03/fight.c',tofile='04/fight.c'))
    assert all(not line.startswith('-') or line.startswith('---') for line in delta.splitlines())
    (out/'observers.diff').write_text(delta,'utf8')
    for p in studio.glob('*.obj'):
        if p.name!='fight.obj':shutil.copyfile(p,out/p.name)
    shutil.copyfile(studio/'SDL2.dll',out/'SDL2.dll')
    args=(studio/'build.cmd').read_text('ascii').replace('uibattle.c ctrl.c fight.c magicmenu.c battle.c','fight.c').replace('c1_keys03.exe','c1_meter04.exe')
    (out/'compile.cmd').write_text(args,'ascii')
    subprocess.run(['cmd.exe','/d','/c','compile.cmd'],cwd=out,check=True)
    paths=[Path(__file__),studio/'build_inputs.json',studio/'fight.c',out/'fight.c',out/'observers.diff',out/'c1_meter04.exe',out/'SDL2.dll',*sorted(out.glob('*.obj'))]
    (out/'inputs.json').write_text(json.dumps({p.relative_to(repo).as_posix():sha(p)for p in paths},ensure_ascii=False,indent=1),'utf8')
    print('observers loaded',sha(out/'c1_meter04.exe'))
if __name__=='__main__':build_extra()
