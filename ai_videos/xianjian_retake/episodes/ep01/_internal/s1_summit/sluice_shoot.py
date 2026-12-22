from sluice_ready import *
import shoot
shoot.work=out
shoot.scope=read(out/'scope.json')
shoot.auth=shoot.scope['authorization']
if __name__=='__main__':
 assert (out/'ready.json').exists()
 assert sha(out/'ready.json')==sha(drama/'production_checklist.json')
 shoot.main(sys.argv[1:]or starting)
