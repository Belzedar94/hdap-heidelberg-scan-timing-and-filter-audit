"""The year of a scan from the proper motions of its stars. usage: pmclock.py SRC.npz GAIA.npy START_YEAR
Input: positions of the sources on the scan (sources.py) and the stars of Gaia DR3 in the field. The catalogue is moved to a start year, each lone star is matched with the nearest source, and the differences are fitted with a polynomial of the fourth order over the field, terms for the brightness, and one common time. The fit is repeated from the year it finds until the year no longer changes."""
import sys,numpy as np
from scipy.spatial import cKDTree
def tan(ra,de,r0,d0):
    a,d,A,D=map(np.radians,(ra,de,r0,d0)); z=np.sin(D)*np.sin(d)+np.cos(D)*np.cos(d)*np.cos(a-A); return np.stack([np.cos(d)*np.sin(a-A)/z,(np.cos(D)*np.sin(d)-np.sin(D)*np.cos(d)*np.cos(a-A))/z],-1)*np.degrees(3600),z
def once(X,G,r0,d0,half,sc,y0,tol,order=4):
    pm=G[:,2:4]; st,cz=tan(G[:,0]+pm[:,0]*(y0-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(y0-2016)/3.6e6,r0,d0); k=(cz>.5)&(np.abs(st)<half*1.02).all(1); st,g,pm=st[k],G[k,4],pm[k]
    d,j=cKDTree(X).query(st); d2=cKDTree(st).query(st,k=2)[0][:,1]; ii=np.flatnonzero((d<tol*sc)&(d2>4*tol*sc)); _,ix,c=np.unique(j[ii],return_index=True,return_counts=True); ii=ii[ix[c==1]]
    r=X[j[ii]]-st[ii]; v=pm[ii]/1000; H=half.max(); u=st[ii]/H; A=np.array([u[:,0]**a*u[:,1]**b for a in range(order+1) for b in range(order+1-a)]).T; q=g[ii]-g[ii].mean(); A=np.c_[A,q[:,None]*np.c_[np.ones(len(q)),u],q**2]; n=A.shape[1]; m=np.ones(len(r),bool)
    for _ in range(10):
        M=np.zeros((2*n+1,)*2); b=np.zeros(2*n+1); B=A[m]; M[:n,:n]=M[n:2*n,n:2*n]=B.T@B; b[-1]=(v[m]*r[m]).sum(); M[-1,-1]=(v[m]**2).sum()
        for i in (0,1): s=slice(i*n,(i+1)*n); M[s,-1]=M[-1,s]=B.T@v[m,i]; b[s]=B.T@r[m,i]
        p=np.linalg.solve(M,b); e=r-np.c_[A@p[:n],A@p[n:2*n]]-v*p[-1]; s=1.4826*np.median(np.abs(e[m])); new=np.hypot(*e.T)<3.2*s
        if (new==m).all(): break
        m=new
    # formal error of the common time
    sd=np.sqrt(np.linalg.inv(M)[-1,-1]*(e[m]**2).sum()/(2*m.sum()-2*n-1)); return y0+p[-1],float(sd),int(m.sum()),float(s)
def year(src,gaia,start,tol=2.0):
    z=np.load(src); X=z['X'].astype('f8'); G=np.load(gaia); G=G[~np.isnan(G[:,2])]; a=(float(z['ra0']),float(z['de0']),z['half'],float(z['scale'])); y=start
    for i in range(25):
        r=once(X,G,*a,y,tol)
        if abs(r[0]-y)<.05: break
        y=r[0]
    return dict(year=round(float(r[0]),2),sd=round(r[1],2),stars=r[2],scatter_arcsec=round(r[3],2),steps=i+1)
if __name__=='__main__': print(year(sys.argv[1],sys.argv[2],float(sys.argv[3])))
