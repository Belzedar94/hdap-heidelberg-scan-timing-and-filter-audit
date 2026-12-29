"""Source list of one binned scan: every source with position, size, angle, brightness, and the star that belongs to it, if any.
usage: sources.py SCAN.npz GAIA.npy OUT.npz EPOCH_FOR_STAR_MOTIONS (only used to move the stars of Gaia)"""
import sys,json,numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import warnings; warnings.filterwarnings('ignore')
def tan(ra,de,r0,d0):
    a,d,A,D=map(np.radians,(ra,de,r0,d0)); z=np.sin(D)*np.sin(d)+np.cos(D)*np.cos(d)*np.cos(a-A); return np.stack([np.degrees(np.cos(d)*np.sin(a-A)/z)*3600,np.degrees((np.cos(D)*np.sin(d)-np.sin(D)*np.cos(d)*np.cos(a-A))/z)*3600],-1),z
def untan(x,y,r0,d0):
    x,y=np.radians(x),np.radians(y); D=np.radians(d0); r=np.hypot(x,y); c=np.arctan(r); r=np.where(r==0,1e-30,r); de=np.arcsin(np.cos(c)*np.sin(D)+y*np.sin(c)*np.cos(D)/r); ra=np.radians(r0)+np.arctan2(x*np.sin(c),r*np.cos(D)*np.cos(c)-y*np.sin(D)*np.sin(c)); return np.degrees(ra)%360,np.degrees(de)
def tile(im,thr):
    im=im.astype('f4'); ny,nx=im.shape; b=48; Y,X=ny//b,nx//b; m=im[:Y*b,:X*b].reshape(Y,b,X,b).transpose(0,2,1,3).reshape(Y,X,-1); bg=nd.median_filter(np.median(m,2),5); sd=nd.median_filter(1.4826*np.median(np.abs(m-np.median(m,2)[:,:,None]),2),5)
    z=lambda q:nd.map_coordinates(q,np.meshgrid(np.clip((np.arange(ny)-b/2+.5)/b,0,Y-1),np.clip((np.arange(nx)-b/2+.5)/b,0,X-1),indexing='ij'),order=1,output='f4'); im-=z(bg); im/=np.maximum(z(sd),1); sm=nd.gaussian_filter(im,1.0); r=1.4826*float(np.median(np.abs(sm))); sm/=r
    lab,n=nd.label(sm>thr,structure=np.ones((3,3))); npix=np.bincount(lab.ravel(),minlength=n+1)[1:]; ok=npix>=6; P=np.nonzero(lab); l=lab[P]-1; k=ok[l]; yy,xx,l=P[0][k].astype('f8'),P[1][k].astype('f8'),l[k]; w=sm[P[0][k],P[1][k]].astype('f8')
    f=lambda v:np.bincount(l,v,minlength=n); W=f(w); W[W==0]=1; cx,cy=f(w*xx)/W,f(w*yy)/W; dx,dy=xx-cx[l],yy-cy[l]; vxx,vyy,vxy=f(w*dx*dx)/W,f(w*dy*dy)/W,f(w*dx*dy)/W; pk=np.zeros(n); np.maximum.at(pk,l,w)
    T=(vxx+vyy)/2; D=np.sqrt(((vxx-vyy)/2)**2+vxy**2); a=np.sqrt(T+D); bb=np.sqrt(np.maximum(T-D,1/12.)); th=.5*np.arctan2(2*vxy,vxx-vyy); c,s=np.cos(th),np.sin(th); al=dx*c[l]+dy*s[l]; ac=np.abs(-dx*s[l]+dy*c[l]); lo=np.zeros(n);hi=np.zeros(n);wi=np.zeros(n); np.minimum.at(lo,l,al); np.maximum.at(hi,l,al); np.maximum.at(wi,l,ac); mid=(lo+hi)/2
    return np.stack([cx+mid*c,cy+mid*s,a,bb,th,npix,W,pk,hi-lo,wi*2],1)[ok]
def detect(I,thr=3.0,h=2000,o=120):
    A=[]; ny=I.shape[0]
    for y in range(0,ny,h):
        a,b=max(0,y-o),min(ny,y+h+o)
        if b-a<200: continue
        t=tile(I[a:b],thr); t[:,1]+=a; A.append(t[(t[:,1]>=y)&(t[:,1]<y+h)])
    return np.concatenate(A)
def poly(x,y,o): return np.array([x**i*y**j for i in range(o+1) for j in range(o+1-i)]).T
def main(scan,gaia,out,epoch):
    z=np.load(scan); I=z['I']; H=json.loads(str(z['H'])); b=int(z['b']); y0=int(z['y0']); d=detect(I); ny,nx=I.shape; G=np.load(gaia)
    CD=np.array([[H['CD1_1'],H['CD1_2']],[H['CD2_1'],H['CD2_2']]])*3600; px=lambda x,y:np.stack([(x+.5)*b+.5-H['CRPIX1'],(y+.5)*b+.5+y0-H['CRPIX2']],-1)@CD.T
    r0,d0=untan(*(px(nx/2-.5,ny/2-.5)/3600),H['CRVAL1'],H['CRVAL2']); r0,d0=float(r0),float(d0); q=px(d[:,0],d[:,1])/3600; X=tan(*untan(q[:,0],q[:,1],H['CRVAL1'],H['CRVAL2']),r0,d0)[0]
    pm=np.nan_to_num(G[:,2:4]); st,cz=tan(G[:,0]+pm[:,0]*(epoch-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(epoch-2016)/3.6e6,r0,d0); k=cz>.5; st,G=st[k],G[k]
    s=px(np.array([0.,1.]),np.array([0.,0.])); scale=float(np.hypot(*(s[1]-s[0]))); half=np.abs(px(np.array([0.,nx-1.,0.]),np.array([0.,0.,ny-1.]))[1:]-s[0]).max(0)/2; S=max(half)
    # stars: a few hundred bright ones, one offset, then a polynomial of the third order
    o=np.argsort(-d[:,6]); area=4*half.prod(); inb=(np.abs(st)<S).all(1); g=np.sort(G[inb,4]); lim=g[min(len(g)-1,1500)]; B=st[G[:,4]<lim]; T=cKDTree(B); c=X[o[:1500]]; V=np.concatenate([B[j]-c[i] for i,j in enumerate(T.query_ball_point(c,150)) if j]+[np.zeros((0,2))]); hh,ex,ey=np.histogram2d(V[:,0],V[:,1],bins=100,range=[[-150,150]]*2); hh=nd.uniform_filter(hh,3); i,j=np.unravel_index(hh.argmax(),hh.shape); X=X+[ex[i]+1.5,ey[j]+1.5]
    tol=40.; T=cKDTree(st[G[:,4]<lim+1.5]); sj=st[G[:,4]<lim+1.5]; q=o[:4000]; hist=[]
    for it in range(9):
        D,j=T.query(X[q],distance_upper_bound=tol); k=np.isfinite(D); od=1 if it<2 else 2 if it<4 else 3; A=poly(X[q][k,0]/S,X[q][k,1]/S,od); r=sj[j[k]]-X[q][k]; m=np.ones(len(r),bool)
        for _ in range(4): cf=np.linalg.lstsq(A[m],r[m],rcond=None)[0]; e=np.hypot(*(r-A@cf).T); m=e<3*np.median(e[m])+.3
        X=X+poly(X[:,0]/S,X[:,1]/S,od)@cf; rms=float(np.sqrt(np.mean((r-A@cf)[m]**2))); tol=max(2.5*scale,tol*.6,5*rms); hist.append((int(m.sum()),round(rms,2)))
    # local direction of the axes on the sky
    J=np.linalg.lstsq(np.c_[d[:,:2]-d[:,:2].mean(0),np.ones(len(d))],X,rcond=None)[0][:2]; v=np.stack([np.cos(d[:,4]),np.sin(d[:,4])],1)@J; ang=np.degrees(np.arctan2(v[:,1],v[:,0]))%180
    near,ig=cKDTree(st).query(X); np.savez_compressed(out,X=X.astype('f4'),a=(d[:,2]*scale).astype('f4'),b=(d[:,3]*scale).astype('f4'),ang=ang.astype('f4'),len=(d[:,8]*scale).astype('f4'),wid=(d[:,9]*scale).astype('f4'),npix=d[:,5].astype('i4'),flux=d[:,6].astype('f4'),pk=d[:,7].astype('f4'),near=near.astype('f4'),gmag=G[ig,4].astype('f4'),half=half,scale=scale,ra0=r0,de0=d0,rms=rms,nstar=hist[-1][0],H=json.dumps(H),J=J)
    print(scan.split('/')[-1],'centre %.3f %.3f half %.2f x %.2f deg'%(r0,d0,*half/3600),'sources',len(X),'fit',hist[0],hist[-1],flush=True)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]))
