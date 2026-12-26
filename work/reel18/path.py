from shoot import *
g=np.load('../walkfloor18.npy')
def scan(z,x0,x1,trans=False):
 v=g.T if trans else g
 a=v[round((z+(260 if trans else 240))*8)]
 b=(260 if not trans else 240)
 k=np.arange((x0+b)*8,(x1+b)*8)
 u=a[k]
 print(z,[(float((q[0]+q[-1])/16-b),round(len(q)/8,2),int(a[q[0]])) for q in np.split(k,np.flatnonzero(np.diff(u))+1) if len(q)>1 and a[q[0]]!=1])
for z in [41,30,20,12,4]:scan(z,-85,-48)
for z in [-32,-47,-65,-80,-96,-112]:scan(z,102,217)
for x in [2,15,25,45]:scan(x,-65,-8,True)
for x in [-184,-160,-140,-125,-110,-82,-66]:scan(x,174,228,True)
for x in [-125,-116,-106,-99]:scan(x,56,82,True)
