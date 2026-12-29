"""Which colour of light does a plate record? One strip of the scan, the stars on it, and their magnitudes in U, B, V, R and I from the spectra of Gaia (GSPC).
functions: stars(...) get the list from ESA, strip(...) reads the scan, measure(...) gives the wavelength. Rules: IMAGE_PROTOCOL_5.md"""
import sys,os,io,json,time,urllib.request,urllib.parse,numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','image','code')); import fetch,sources as S
LAM=np.array([.366,.438,.545,.641,.798]); GRID=np.arange(.340,.801,.005); EDGE=[('U',0,.408),('B',.408,.497),('V',.497,.597),('R',.597,.9)]; KNOT=9; DISC=(2,3.5,6,9)
SCALE=lambda n:1.7 if n[0]=='A' else .8
PART=lambda n:(.45,.55) if n[0]=='A' else (.35,.65)
def head(file):
    with fetch.get('http://dc.g-vo.org/getproduct/lswscans/data/'+file,0,57599) as r: return fetch.cards(r.read())[0]
def esa(q):
    for t in range(8):
        try:
            b=urllib.request.urlopen(urllib.request.Request('https://gea.esac.esa.int/tap-server/tap/sync',data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=1000000,QUERY=q)).encode(),headers={'User-Agent':'research-client/1.0'}),timeout=240).read().decode('latin1')
            if 'VOTABLE' in b[:300]: raise OSError(b[:200])
            return b
        except Exception as e: print('   ESA',repr(e)[:100],flush=True); time.sleep(10+20*t)
    raise OSError('no star list')
def field(H,f0,f1):
    nx,ny=H['NAXIS1'],H['NAXIS2']; CD=np.array([[H['CD1_1'],H['CD1_2']],[H['CD2_1'],H['CD2_2']]]); P=[]
    for x in np.linspace(0,nx,9):
        for y in (ny*f0,ny*(f0+f1)/2,ny*f1): c=np.array([x-H['CRPIX1'],y-H['CRPIX2']])@CD.T; P.append(S.untan(*c,H['CRVAL1'],H['CRVAL2']))
    ra,de=np.array(P,'f8').T; r0=ra[len(ra)//2]; d=(ra-r0+180)%360-180; m=.05; c=np.cos(np.radians(min(85,abs(de).max()+m))); return r0+d.min()-m/c,r0+d.max()+m/c,de.min()-m,de.max()+m
def stars(H,f0,f1,gmax=18.):
    a,b,d0,d1=field(H,f0,f1); R=[(a,b)] if a>=0 and b<=360 else [(a%360,360),(0,b%360)]; T=[]
    for r0,r1 in R:
        t=esa(f"SELECT g.ra,g.dec,g.pmra,g.pmdec,g.phot_g_mean_mag,s.u_jkc_mag,s.b_jkc_mag,s.v_jkc_mag,s.r_jkc_mag,s.i_jkc_mag,s.u_jkc_flag,s.b_jkc_flag,s.v_jkc_flag,s.r_jkc_flag,s.i_jkc_flag FROM gaiadr3.gaia_source AS g LEFT OUTER JOIN gaiadr3.synthetic_photometry_gspc AS s ON g.source_id=s.source_id WHERE g.phot_g_mean_mag<{gmax} AND g.ra BETWEEN {r0:.5f} AND {r1:.5f} AND g.dec BETWEEN {d0:.5f} AND {d1:.5f}")
        T.append(np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,ndmin=2).reshape(-1,15))
    return np.concatenate(T)
def match(src,G,epoch):
    z=np.load(src); r0,d0=float(z['ra0']),float(z['de0']); pm=np.nan_to_num(G[:,2:4]); st,cz=S.tan(G[:,0]+pm[:,0]*(epoch-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(epoch-2016)/3.6e6,r0,d0); k=cz>.5; st,G=st[k],G[k]
    X=z['X']; lim=2.5*float(z['scale']); d,j=cKDTree(st).query(X); d2,i2=cKDTree(X).query(st[j]); own=(d<lim)&(i2==np.arange(len(X)))
    # no neighbour of more than a tenth of the light within 12 arcsec (6 for the small fields)
    rad=12. if z['scale']>1.2 else 6.; T=cKDTree(st); nb=T.query_ball_point(st[j],rad); alone=np.array([all(q==p or G[q,4]>G[p,4]+2.5 for q in L) for p,L in zip(j,nb)])
    k=own&alone; return z,X[k],z['flux'][k].astype('f8'),z['npix'][k],G[j[k]]
def design(lf,X,S0,KNOT=KNOT):
    """brightness as a curve of the measured light, plus slow changes along and across the strip"""
    u=(lf-np.median(lf))/max(np.ptp(lf)/2,1e-6); i=int(np.ptp(X[:,1])>np.ptp(X[:,0])); a,b=X[:,i]/S0,X[:,1-i]/S0; k=np.linspace(-1,1,KNOT); hat=[np.clip(1-abs(a-q)/(k[1]-k[0]),0,1) for q in k]; return np.stack([u**i for i in range(1,6)]+hat+[a*u,b,b*b],1)
def mags(M,lam):
    L=np.log(LAM); g=np.log(lam); i=np.clip(np.searchsorted(L,g)-1,0,3); w=(g-L[i])/(L[i+1]-L[i]); return M[:,i]*(1-w)+M[:,i+1]*w
def scatter(A,y,it=4):
    m=np.isfinite(y)
    for _ in range(it): c=np.linalg.lstsq(A[m],y[m],rcond=None)[0]; r=y-A@c; s=1.4826*np.median(abs(r[m]-np.median(r[m]))); m=np.isfinite(r)&(abs(r)<3.5*s)
    return s,m
def curve(A,M): return np.array([scatter(A,mags(M,l))[0] for l in GRID])
def low(c):
    i=int(np.argmin(c)); 
    if 0<i<len(c)-1:
        a,b,d=c[i-1:i+2]; q=a-2*b+d; return GRID[i]+.005*(.5*(a-d)/q if q>0 else 0)
    return float(GRID[i])
def band(l): return next(n for n,a,b in EDGE if a<=l<b) if l<.8 else 'I'
def sky(H,x,y):
    """pixel to sky with the plate solution of the header, with its distortion terms"""
    u,v=x-H['CRPIX1'],y-H['CRPIX2']; d=[u.copy(),v.copy()]
    for i,c in enumerate('AB'):
        for k,w in H.items():
            p=k.split('_')
            if len(p)==3 and p[0]==c and p[1].isdigit() and p[2].isdigit(): d[i]=d[i]+w*u**int(p[1])*v**int(p[2])
    q=np.stack(d,-1)@np.array([[H['CD1_1'],H['CD1_2']],[H['CD2_1'],H['CD2_2']]]).T; return S.untan(q[:,0],q[:,1],H['CRVAL1'],H['CRVAL2'])
def locate(scan,G,out,epoch):
    """sources of the strip with their places on the sky, fitted to the stars of Gaia"""
    z=np.load(scan); I=z['I']; H=json.loads(str(z['H'])); b=int(z['b']); y0=int(z['y0']); ny,nx=I.shape; d=S.detect(I); px=lambda x,y:((np.asarray(x,'f8')+.5)*b+.5,(np.asarray(y,'f8')+.5)*b+.5+y0)
    r0,d0=[float(q[0]) for q in sky(H,*px([nx/2-.5],[ny/2-.5]))]; T=lambda x,y:S.tan(*sky(H,*px(x,y)),r0,d0)[0]; X=T(d[:,0],d[:,1]); c=T([nx/2,nx/2+1],[ny/2,ny/2]); scale=float(np.hypot(*(c[1]-c[0]))); half=np.abs(T([0,nx-1.],[ny/2,ny/2])[1]-T([0,nx-1.],[ny/2,ny/2])[0]).max()/2
    pm=np.nan_to_num(G[:,2:4]); st,cz=S.tan(G[:,0]+pm[:,0]*(epoch-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(epoch-2016)/3.6e6,r0,d0); k=(cz>.5)&(np.abs(st)<half*1.1).all(1); st,g=st[k],G[k,4]; o=np.argsort(-d[:,6]); best=None
    for nb in (400,1200,3000):
        lim=np.sort(g)[min(len(g)-1,nb)]; B=st[g<lim]; t=cKDTree(B); q=X[o[:nb]]; V=np.concatenate([B[j]-q[i] for i,j in enumerate(t.query_ball_point(q,120)) if j]+[np.zeros((0,2))]); h,ex,ey=np.histogram2d(V[:,0],V[:,1],bins=80,range=[[-120,120]]*2); f=S.nd.uniform_filter(h,3); i,j=np.unravel_index(f.argmax(),f.shape); sn=(f.max()-f.mean())/f.std()
        if best is None or sn>best[0]: best=(sn,nb,ex[i]+1.5,ey[j]+1.5)
    X=X+best[2:]; lim=np.sort(g)[min(len(g)-1,best[1]+1000)]; B=st[g<lim]; t=cKDTree(B); q=o[:best[1]+1000]; tol=10*scale; L=half
    for it in range(8):
        D,j=t.query(X[q],distance_upper_bound=tol); k=np.isfinite(D); od=1 if it<2 else 2 if it<4 else 3; A=S.poly(X[q][k,0]/L,X[q][k,1]/L,od); r=B[j[k]]-X[q][k]; m=np.ones(len(r),bool)
        for _ in range(4): cf=np.linalg.lstsq(A[m],r[m],rcond=None)[0]; e=np.hypot(*(r-A@cf).T); m=e<3*np.median(e[m])+.1*scale
        X=X+S.poly(X[:,0]/L,X[:,1]/L,od)@cf; rms=float(np.sqrt(np.mean((r-A@cf)[m]**2))); tol=max(2.5*scale,tol*.7)
    np.savez_compressed(out,X=X.astype('f4'),npix=d[:,5].astype('i4'),flux=d[:,6].astype('f4'),scale=scale,half=np.array([half,half]),ra0=r0,de0=d0,rms=rms,nstar=int(m.sum()),share=float(m.sum()/len(q)),peak=float(best[0]),H=json.dumps(H)); return int(m.sum()),round(rms/scale,2),round(float(best[0]),1),round(float(m.sum()/len(q)),2)
def disc(I,cx,cy,r,ri,ro):
    """sum inside r above the median of the ring ri to ro, for sources at (cx,cy) in pixels"""
    m=int(ro)+1; yy,xx=np.mgrid[-m:m+1,-m:m+1]; P=np.pad(I.astype('f4'),m+1,mode='edge'); out=np.full((len(cx),len(r)+1),np.nan)
    for a in range(len(cx)):
        x0,y0=int(round(cx[a])),int(round(cy[a])); w=P[y0+1:y0+2*m+2,x0+1:x0+2*m+2]; d=np.hypot(xx-(cx[a]-x0),yy-(cy[a]-y0)); b=np.median(w[(d>ri)&(d<ro)]); out[a]=[np.sum((w-b)*np.clip(q+.5-d,0,1)) for q in r]+[b]
    return out
def measure(scan,src,G,epoch,boots=40):
    """the wavelength at which the plate orders the stars best. The brightness on the plate is described by four discs, the sum over the image and the local sky; the same description is used for every wavelength"""
    I=np.load(scan)['I']; det=S.detect(I); z,X,f,npix,g=match(src,G,epoch); ix={tuple(x):i for i,x in enumerate(np.load(src)['X'].tolist())}; d=det[[ix[tuple(x)] for x in X.tolist()]]; M=g[:,5:10]; F=disc(I,d[:,0],d[:,1],DISC,14,20); base=np.log10(f); full=np.isfinite(M).all(1)&(F[:,:4]>0).all(1); o=np.argsort(base); med=np.array([np.median(g[o[max(0,i-25):i+25],4]) for i in range(0,len(o),10)])
    for gl in(15.5,16.5):
        hit=med<gl; k=full&(base>(base[o[::10]][np.argmax(hit)] if hit.any() else 99)); n=int(k.sum())
        if n>=100: break
    r=dict(stars_on_strip=len(g),stars_used=n,faint_limit=gl)
    if n<40: return r
    T=dict(discs=np.log10(F[k][:,:4]),base=base[k],sky=F[k,4],X=X[k],M=M[k],G=g[k,4]); A=basis(T,float(max(z['half']))); c=curve(A,T['M']); l=low(c); rng=np.random.default_rng(20261228); q=[]
    for _ in range(boots): j=rng.integers(0,n,n); q.append(low(curve(A[j],T['M'][j])))
    at=[round(float(scatter(A,T['M'][:,i])[0]),4) for i in range(5)]; r.update(wavelength_um=round(l,4),error_um=round(float(np.std(q)),4),low_um=round(float(np.percentile(q,5)),4),high_um=round(float(np.percentile(q,95)),4),scatter_mag=round(float(c.min()),4),scatter_U=at[0],scatter_B=at[1],scatter_V=at[2],scatter_R=at[3],scatter_I=at[4],band=band(l)); return r,T,c
def basis(T,S0):
    D=T['discs']; A=[design(D[:,2],T['X'],S0,9 if len(D)>=400 else 4)]+[((D[:,a]-D[:,2])**e)[:,None] for a in(0,1,3) for e in(1,2)]+[T['base'][:,None],T['base'][:,None]**2,((T['sky']-np.median(T['sky']))/T['sky'].std())[:,None]]; return np.concatenate(A,1)
