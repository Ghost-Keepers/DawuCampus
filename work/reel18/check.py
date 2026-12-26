from shoot import *
grid=np.load('../walkfloor18.npy')
for i,c in enumerate(cuts):
 if not c[-1] or i==12:continue
 a=np.array([shot(i,t)[2] for t in np.linspace(0,1,(c[0]-cuts[i-1][0])*30)])
 g=grid[np.rint((a[:,2]+240)*8).astype('i'),np.rint((a[:,0]+260)*8).astype('i')]
 assert g.min()>0
 print(i,a[0].round(1),a[-1].round(1),np.unique(g,return_counts=True))

