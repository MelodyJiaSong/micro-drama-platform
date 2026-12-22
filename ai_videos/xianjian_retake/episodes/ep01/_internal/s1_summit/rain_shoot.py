from rain_ready import *
import shoot
shoot.work=out
shoot.scope=read(out/'scope.json')
shoot.auth=shoot.scope['authorization']
if __name__=='__main__':
 assert (out/'ready.json').exists()
 assert sha(out/'ready.json')==sha(drama/'production_checklist.json')
 shoot.main(sys.argv[1:]or ['ep1_s1_'+k for k in ['g2','g3','g4','g7','g1','g6','g5','g8']])

