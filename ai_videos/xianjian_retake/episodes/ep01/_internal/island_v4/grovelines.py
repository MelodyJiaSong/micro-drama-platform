def at(t,ks):
 # Monotone cubic interpolation through running targets. Only stop at a true reversal.
 if t<=ks[0][0]:return np.array(ks[0][1:],float)
 if t>=ks[-1][0]:return np.array(ks[-1][1:],float)
 for i in range(len(ks)-1):
  if t<=ks[i+1][0]:break
 a,b=ks[i:i+2];h=b[0]-a[0];s=(t-a[0])/h
 def deriv(j):
  if j==0 or j==len(ks)-1:return 0.
  p,q,r=ks[j-1:j+2]
  h1=q[0]-p[0];h2=r[0]-q[0]
  u=(np.array(q[1:])-p[1:])/h1;v=(np.array(r[1:])-q[1:])/h2
  return np.divide(3*(h1+h2)*u*v,(h1+2*h2)*v+(h2+2*h1)*u,out=np.zeros_like(u),where=u*v>1.e-10)
 return np.array(a[1:])*(1-ease(s))+np.array(b[1:])*ease(s)+h*s*(1-s)*((1-s)*deriv(i)-s*deriv(i+1))
def vec(t,keys):return V(at(t,keys).tolist())
