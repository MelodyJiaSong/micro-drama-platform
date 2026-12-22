from audience import *
import shoot
shoot.work=z
shoot.scope=read(z/'scope.json')
shoot.auth=auth
if __name__=='__main__':
 assert sha(z/'ready.json')==sha(drama/'production_checklist.json')
 assert set(shoot.scope['packs'])==set(selected)
 assert all([sha(white/(r['id']+'.mp4'))==r['sha256'] for r in read(z/'approval.json')['material']])
 ProductionChecklist().gate(ep)
 shoot.main(selected)

