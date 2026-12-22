#define MAGIC(n) (G->g.lprgMagic[G->g.rgObject[(n)].magic.wMagicNumber])
#define ITEM(n) (G->g.rgObject[(n)].item)
#define SPELL(n) (G->g.rgObject[(n)].magic)
#define ROLE(i) (G->rgParty[(i)].wPlayerRole)
#define EN(i) (g_Battle.rgEnemy[i])
static int planned[200],nplanned,used[6],lastpart;
static int partypos(int r){
    for(int j=0;j<=G->wMaxPartyMemberIndex;j++)if(ROLE(j)==r)return j;
    return -1;
}
static int known(int r,int n,int flags){
    if(n<295||n>=410||G->rgPlayerStatus[r][kStatusSilence]>0||
       !(SPELL(n).wFlags&flags)||MAGIC(n).wCostMP>R.rgwMP[r])return 0;
    for(int k=0;k<MAX_PLAYER_MAGICS;k++)if(R.rgwMagic[k][r]==n)return 1;
    return 0;
}
static void field_cast(int r,int n,int target){
    if(partypos(r)<0||partypos(target)<0||!R.rgwHP[r]||!known(r,n,kMagicFlagUsableOutsideBattle)){
        ctrl_note("invalid",n,r,target);return;
    }
    ctrl_note("cast",n,r,target);
    if(SPELL(n).wFlags&kMagicFlagApplyToAll)target=0;
    SPELL(n).wScriptOnUse=PAL_RunTriggerScript(SPELL(n).wScriptOnUse,target);
    if(g_fScriptSuccess){
        SPELL(n).wScriptOnSuccess=PAL_RunTriggerScript(SPELL(n).wScriptOnSuccess,target);
        if(g_fScriptSuccess)R.rgwMP[r]-=MAGIC(n).wCostMP;
    }
}
static int ready(int it){
    for(int i=0;i<MAX_INVENTORY;i++)if(G->rgInventory[i].wItem==it)return G->rgInventory[i].nAmount>G->rgInventory[i].nAmountInUse;
    return 0;
}
static int choose(int action,int id,int tgt){
    UI.wActionType=action;UI.wObjectID=id;
    UI.iSelectedIndex=tgt;
    ctrl_note("choose",UI.wCurPlayerIndex,action,id);
    if(tgt>=0 && (action==kBattleActionUseItem || (action==kBattleActionMagic && !(SPELL(id).wFlags&kMagicFlagUsableToEnemy))))used[tgt]=1;
    if(tgt<0 && ((action==kBattleActionUseItem && id==62) || (action==kBattleActionMagic && id==300)))memset(used,1,sizeof(used));
    PAL_BattleCommitAction(FALSE);return 1;
}
static int tactic(int i,int r,int n){
    int target=-1,least=99999,alive=0,total=0;
    int big=g_Battle.fIsBoss||mode==4||mode==7;
    if(act==1||i<=lastpart)memset(used,0,sizeof(used));
    lastpart=i;
    for(int j=0;j<=G->wMaxPartyMemberIndex;j++){
        int a=ROLE(j);ctrl_note("hp",a,R.rgwHP[a],R.rgwMP[a]);
    }
    for(int j=0;j<=g_Battle.wMaxEnemyIndex;j++){
        int hp=EN(j).e.wHealth;
        if(!EN(j).wObjectID||hp<=0)continue;
        ctrl_note("enemy",EN(j).wObjectID,hp,j);
        if(hp<least){target=j;least=hp;}
        total+=hp;alive++;
    }
    if(target<0)target=PAL_BattleSelectAutoTarget();
    if(n){
        int pos=abs(n)/1000,idx=abs(n)%1000;
        int trg=pos?pos-1:target;
        if(n==-1)return choose(kBattleActionDefend,0,i);
        if(n==1)return choose(kBattleActionAttack,0,PAL_PlayerCanAttackAll(r)?-1:trg);
        if(n==2&&!g_Battle.fIsBoss)return choose(kBattleActionFlee,0,-1);
        if(n==3&&G->wMaxPartyMemberIndex>0){
            int ok=1;
            for(int j=0;j<=G->wMaxPartyMemberIndex;j++)if(G->rgPlayerStatus[ROLE(j)][kStatusSleep]||G->rgPlayerStatus[ROLE(j)][kStatusConfused]||PAL_IsPlayerDying(ROLE(j))||G->rgPlayerStatus[ROLE(j)][kStatusSilence])ok=0;
            if(ok)return choose(kBattleActionCoopMagic,PAL_GetPlayerCooperativeMagic(r),-1);
        }
        if(idx>=295&&idx<410&&known(r,idx,kMagicFlagUsableInBattle)){
            if(!(SPELL(idx).wFlags&kMagicFlagUsableToEnemy)&&!pos)trg=i;
            return choose(kBattleActionMagic,idx,(SPELL(idx).wFlags&kMagicFlagApplyToAll)?-1:trg);
        }
        if(idx>60&&idx<295&&ready(idx)){
            if(n<0&&(ITEM(idx).wFlags&kItemFlagThrowable))return choose(kBattleActionThrowItem,idx,(ITEM(idx).wFlags&kItemFlagApplyToAll)?-1:trg);
            if(n>0&&(ITEM(idx).wFlags&kItemFlagUsable))return choose(kBattleActionUseItem,idx,(ITEM(idx).wFlags&kItemFlagApplyToAll)?-1:pos?trg:i);
        }
    }
    int lowest=100,jmin=-1,weak=0;
    for(int j=0;j<=G->wMaxPartyMemberIndex;j++){
        int a=ROLE(j),maxhp=R.rgwMaxHP[a];
        if(used[j])continue;
        if(R.rgwHP[a]==0 && !G->rgPlayerStatus[a][kStatusPuppet] && (big||total>180)){
            if(known(r,302,2))return choose(kBattleActionMagic,302,j);
            if(known(r,301,2))return choose(kBattleActionMagic,301,j);
            int rev[]={98,97,96,95};
            for(int k=0;k<4;k++)if(ready(rev[k]))return choose(kBattleActionUseItem,rev[k],j);
        }
        if(!maxhp||R.rgwHP[a]==0)continue;
        int pct=100*R.rgwHP[a]/maxhp;
        if(pct<lowest){lowest=pct;jmin=j;}
        if(pct<58)weak++;
    }
    if(jmin>=0 && lowest<(big?46:26) && (total>70||alive>1) && act<150){
        if(weak>1&&known(r,300,2))return choose(kBattleActionMagic,300,-1);
        if(weak>1&&big&&ready(62))return choose(kBattleActionUseItem,62,-1);
        int a=ROLE(jmin),needed=R.rgwMaxHP[a]-R.rgwHP[a];
        if(needed>300 && known(r,299,2))return choose(kBattleActionMagic,299,jmin);
        if(needed>170 && known(r,298,2))return choose(kBattleActionMagic,298,jmin);
        if(known(r,297,2))return choose(kBattleActionMagic,297,jmin);
        if(needed>250 && ready(102))return choose(kBattleActionUseItem,102,jmin);
        if(needed>240 && ready(103))return choose(kBattleActionUseItem,103,jmin);
        if(needed>140 && ready(101))return choose(kBattleActionUseItem,101,jmin);
        if(needed>130 && ready(131))return choose(kBattleActionUseItem,131,jmin);
        if(ready(61))return choose(kBattleActionUseItem,61,jmin);
        if(ready(100))return choose(kBattleActionUseItem,100,jmin);
        if(known(r,298,2))return choose(kBattleActionMagic,298,jmin);
        if(known(r,299,2))return choose(kBattleActionMagic,299,jmin);
        if(known(r,300,2))return choose(kBattleActionMagic,300,-1);
        if(known(r,296,2))return choose(kBattleActionMagic,296,jmin);
        if(needed<180&&ready(99))return choose(kBattleActionUseItem,99,jmin);
    }
    if(big&&R.rgwMP[r]<18&&total>680&&act<100){
        int mp[]={108,107,106,105,104,109,110,131};
        for(int k=0;k<8;k++)if(ready(mp[k]))return choose(kBattleActionUseItem,mp[k],i);
    }
    if(mode==5 || (mode==7&&r==0))return choose(kBattleActionAttack,0,PAL_PlayerCanAttackAll(r)?-1:target);
    int best=-10000,spell=0;
    for(int m=0;m<MAX_PLAYER_MAGICS;m++){
        int x=R.rgwMagic[m][r];if(!x||!known(r,x,2)||(SPELL(x).wFlags&8)==0)continue;
        int val=(short)MAGIC(x).wBaseDamage,cost=MAGIC(x).wCostMP;
        if(val<=0||cost==1||x==370||x==349&&!ready(82))continue;
        int all=SPELL(x).wFlags&16,elem=MAGIC(x).wElemental;
        int score=0;
        for(int j=0;j<=g_Battle.wMaxEnemyIndex;j++){
            if((!all&&j!=target)||!EN(j).wObjectID||!EN(j).e.wHealth)continue;
            int resist=elem&&elem<=5?EN(j).e.wElemResistance[elem-1]:5;
            int damage=(val+R.rgwMagicStrength[r]/3)*(10-resist)/5;
            if(damage>EN(j).e.wHealth)damage=EN(j).e.wHealth;
            score+=damage;
        }
        score-=big?cost/2:cost*2;
        if(mode==6)score+=((bt*29+act*133+x*45+r*7)%80);
        if(score>best){best=score;spell=x;}
    }
    if(spell && (big||mode==6||best>PAL_GetPlayerAttackStrength(r)/3 && (alive>1||act%2||total>220)))
        return choose(kBattleActionMagic,spell,(SPELL(spell).wFlags&16)?-1:target);
    return choose(kBattleActionAttack,0,PAL_PlayerCanAttackAll(r)?-1:target);
}
