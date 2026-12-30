# Curves of movement in seconds, authored on the joint rig, sampled at 24 fps.
def source(sec):
 return float(np.interp(sec,rec['times']+[rec['frames']/24],rec['timing']))

# No air geometry, particles or lights in either camera.
def riseShift(t,a,b):return max(0.,min(1.,(t-a)/(b-a)))
def approach(t):
 if take=='b':
  return 1.76*min(riseShift(t,8.0,9.33),1-riseShift(t,11.36,13.06))
 if take=='c':return 1.76*riseShift(t,9.68,12.18)
 return 0
