from vortexvoice import *
import inspect
if __name__=='__main__':
 record()
 if not (d/'take.json').exists():
  status.dest=d;status.r=rd(d/'request.json')['request_id']
  exec(inspect.getsource(status.check_take).replace("'audio_omni'","'audio'"),vars(status))
  if status.check_take():print(''.join(w['text']for w in status.words()))
