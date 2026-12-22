from live_plan import *
import shoot
shoot.work=t
shoot.scope=read(t/'scope.json')
shoot.auth=auth
if __name__=='__main__':
 assert sha(t/'ready.json')==sha(drama/'production_checklist.json')
 assert set(shoot.scope['packs'])==set(selected)
 assert all([sha(dest/(r['id']+'.mp4'))==r['sha256']for r in read(t/'approval.json')['material']])
 ProductionChecklist().gate(ep)
 shoot.main(selected)

