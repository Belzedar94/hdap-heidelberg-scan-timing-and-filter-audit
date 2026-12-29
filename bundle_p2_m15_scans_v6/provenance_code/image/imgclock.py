"""Blind asteroid clock for the scans of Heidelberg. The search gets the source list of one scan, the place of the field and the length of the exposure.
It never reads the recorded date. It knows nothing of night and day: every 10 minutes of the window is tried, with the Sun up or down.
Score and reporting rule follow Bloom (2026), eqs. 1 and 2: ln L = sum over asteroids of ln(1 - p + p q), own implementation.
Added here: angle and length of the trail, and the drift of the telescope, read from the images of the stars."""
import numpy as np
from scipy.spatial import cKDTree
STEP=10/1440.; NODES=np.array([-.6,-.3,0,.3,.6])
CONF={'G':dict(sig=6.0,vlim=13.8,pk=4.2,wide=.75),'D':dict(sig=3.0,vlim=15.8,pk=4.2,wide=.5),'B':dict(sig=4.0,vlim=15.8,pk=4.5,wide=.75)}
SHAPE=dict(a0=6.0,a1=150.0,l0=0.0,s0=1.5,s1=0.18,floor=0.05,m0=0.0,m1=0.8)
def lag(u): u=np.atleast_1d(u); return np.array([np.prod([(u-NODES[j])/(NODES[i]-NODES[j]) for j in range(5) if j!=i],0) for i in range(5)])
def pdet(V,vlim): return 0.02+0.75/(1+np.exp((V-vlim+0.7)/0.35))
def drift(z):
    """vector of the trails of the stars (arcsec, sign unknown), from unsaturated stars"""
    s=float(z['scale']); g=(z['near']<3*s)&(z['pk']>5)&(z['pk']<14); d=np.maximum(z['a']**2-z['b']**2,0)[g]*12; w=np.exp(2j*np.radians(z['ang'][g])); c=np.median((d*w).real)+1j*np.median((d*w).imag); L=np.sqrt(abs(c)); t=np.angle(c)/2; return L*np.array([np.cos(t),np.sin(t)])
def magnitudes(z):
    """brightness of every source on the scale of Gaia G, from the stars of the same scan"""
    s=float(z['scale']); g=(z['near']<2.5*s)&np.isfinite(z['gmag']); f=np.log10(np.maximum(z['flux'],1)); m=z['gmag'][g]; q=f[g]; bins=np.arange(np.floor(m.min()*2)/2,m.max()+.5,.5); c=[(b+.25,np.median(q[(m>=b)&(m<b+.5)])) for b in bins if ((m>=b)&(m<b+.5)).sum()>=8]; M=np.array([a for a,_ in c]); F=np.minimum.accumulate(np.array([b for _,b in c])); F=F-1e-6*np.arange(len(F)); return np.interp(-f,-F,M,left=M[0],right=M[-1]+1.)
def broad(z,f):
    """dust and scratches are sharper than anything seen through the telescope: smallest width at least f times that of stars with the same peak"""
    s=float(z['scale']); g=z['near']<2.5*s; p=np.log(z['pk']); q=np.log([4.2,4.7,5.5,7,10,20,60]); c=[(np.median(p[k]),np.median(z['b'][k])) for a,b in zip(q[:-1],q[1:]) for k in [g&(p>=a)&(p<b)] if k.sum()>=8]; return z['b']>f*np.interp(p,[a for a,_ in c],[b for _,b in c])
def detections(z,tel):
    """x, y, angle, length, brightness of all sources without a star of Gaia. length from the second moments: a trail of length L has a^2 - b^2 = L^2 / 12"""
    s=float(z['scale']); k=(z['near']>np.maximum(3.5*s,.35*z['len']))&(z['pk']>CONF[tel]['pk'])&(np.abs(z['X'])<z['half']).all(1)&(z['len']<400)&(z['npix']>=14)&broad(z,CONF[tel]['wide']); L=np.sqrt(12*np.maximum(z['a']**2-z['b']**2,0)); return np.stack([z['X'][:,0],z['X'][:,1],z['ang'],L,magnitudes(z)],1)[k].astype('f8')
class Plate:
    def __init__(s,ms,K,X,v,tel,exposure,half,names=None):
        s.ms,s.K,s.X,s.v,s.half,s.names=ms,K,np.asarray(X,'f8'),v,np.asarray(half,'f8'),names; c=CONF[tel]; s.sig=c['sig']; s.rmax=5*s.sig; s.p=pdet(v,c['vlim']); u=np.arange(-72,72)*STEP; s.u=u; s.nt=len(u); P=[];Q=[];W=[]; o=np.argsort(K,kind='stable'); lo=np.searchsorted(K[o],np.arange(len(ms))); hi=np.searchsorted(K[o],np.arange(len(ms)),side='right'); G=lag(u)
        for k in range(len(ms)):
            m=o[lo[k]:hi[k]]
            if len(m)==0: continue
            x=np.einsum('it,iax->tax',G,s.X[:,m]); a,b=np.nonzero((np.abs(x)<s.half).all(2)); P.append(x[a,b]); Q.append(m[b]); W.append(k*s.nt+a)
        if not P: raise ValueError('no asteroid bright enough comes into this field')
        s.pos=np.concatenate(P); s.ast=np.concatenate(Q); s.ti=np.concatenate(W); s.T=(ms[:,None]+u).ravel(); s.mot=(s.X[3]-s.X[1])/.6*exposure/86400
    def prep(s,D):
        L=D[:,3]; h=2.0; pl=np.array([np.exp(-.5*((L-v)/(h+.1*v))**2).sum()/(np.sqrt(2*np.pi)*(h+.1*v)) for v in L])/len(L); M=D[:,4]; pm=np.array([np.exp(-.5*((M-v)/.25)**2).sum()/(np.sqrt(2*np.pi)*.25) for v in M])/len(M); return dict(tree=cKDTree(D[:,:2]),D=D,rho=len(D)/(4*s.half.prod()),pl=pl,pm=pm)
    def lnl(s,pos,ast,G,dr):
        d,j=G['tree'].query(pos,distance_upper_bound=s.rmax); g=np.isfinite(d); q=np.zeros(len(d)); p=s.p[ast]; j=j[g]; mv=s.mot[ast[g]]+dr; L=np.hypot(*mv.T); an=np.degrees(np.arctan2(mv[:,1],mv[:,0])); D=G['D']; S=SHAPE
        sa=np.minimum(S['a0']+S['a1']/np.maximum(L,2.),70.); da=(D[j,2]-an+90)%180-90; fa=S['floor']+(1-S['floor'])*180/(np.sqrt(2*np.pi)*sa)*np.exp(-da*da/(2*sa*sa)); sl=S['s0']*s.sig/3+S['s1']*L; dl=D[j,3]-L; fl=S['floor']+(1-S['floor'])*np.exp(-dl*dl/(2*sl*sl))/(np.sqrt(2*np.pi)*sl)/G['pl'][j]
        q[g]=np.exp(-d[g]**2/(2*s.sig**2))/(2*np.pi*s.sig**2*G['rho'])*fa*np.minimum(fl,50.)*np.minimum(S['floor']+(1-S['floor'])*np.exp(-(D[j,4]-s.v[ast[g]]-S['m0'])**2/(2*S['m1']**2))/(np.sqrt(2*np.pi)*S['m1'])/G['pm'][j],50.); return np.log(1-p+p*q),d
    def fine(s,G,k,t,dr):
        m=np.where(s.K==k)[0]; x=np.einsum('it,iax->tax',lag(t-s.ms[k]),s.X[:,m]); a,b=np.nonzero((np.abs(x)<s.half).all(2)); l,d=s.lnl(x[a,b],m[b],G,dr); return np.bincount(a,l,minlength=len(t)),(a,m[b],l,d)
    def search(s,D,drv,refine=20):
        G=s.prep(D); C=[]
        for sg in ((1,-1) if np.hypot(*drv)>3 else (0,)):
            l,_=s.lnl(s.pos,s.ast,G,sg*drv); Lk=np.bincount(s.ti,l,minlength=len(s.T)); o=np.argsort(-Lk,kind='stable')[:3000]; pk=[]
            for i in o:
                if all(abs(s.T[i]-s.T[j])>.25 for j in pk): pk.append(i)
                if len(pk)>=refine: break
            for i in pk:
                k=i//s.nt; t=s.T[i]+np.arange(-8,9)/1440; q,_=s.fine(G,k,t,sg*drv); b=q.argmax(); C.append((q[b],t[b],k,sg))
        C.sort(key=lambda r:-r[0]); b=C[0]; o2=next((r for r in C[1:] if abs(r[1]-b[1])>.25),(0.,np.nan,0,0)); t=b[1]+np.arange(-90,91)/1440; q,_=s.fine(G,b[2],t,b[3]*drv); w=np.exp(q-q.max()); w/=w.sum(); mu=(w*t).sum(); sd=np.sqrt((w*(t-mu)**2).sum())
        _,(a,m,l,d)=s.fine(G,b[2],np.array([b[1]]),b[3]*drv); hit=[(int(m[i]),float(s.v[m[i]]),float(min(d[i],999)),float(l[i])) for i in range(len(m))]
        return dict(lnl=float(b[0]),t=float(b[1]),mean=float(mu),sd_min=float(sd*1440),second=float(o2[0]),t2=float(o2[1]),sign=int(b[3]),hits=hit,nmatch=sum(h[2]<3*s.sig and h[3]>1 for h in hit))
def around(P,D,drv,t,width=15):
    """best score within +- width minutes of one given moment. used after the search, for the two dates that are compared"""
    G=P.prep(D); k=int(np.argmin(abs(P.ms-t))); q=t+np.arange(-width,width+1)/1440; best=(0.,t,[])
    for sg in ((1,-1) if np.hypot(*drv)>3 else (0,)):
        if not (P.K==k).any(): break
        l,_=P.fine(G,k,q,sg*drv); i=int(l.argmax())
        if l[i]>best[0]:
            _,(a,m,ll,d)=P.fine(G,k,q[i:i+1],sg*drv); best=(float(l[i]),float(q[i]),[(int(m[j]),float(P.v[m[j]]),float(min(d[j],999)),float(ll[j])) for j in range(len(m))])
    return best
def broken(D,half,seed):
    """15 scrambled lists: 3 mirror images x 5 shifts, angles mirrored as well"""
    rng=np.random.default_rng(seed); h=np.asarray(half)
    for sx,sy in((-1,1),(1,-1),(-1,-1)):
        for _ in range(5):
            r=rng.uniform(300,900); a=rng.uniform(0,2*np.pi); q=D.copy(); q[:,:2]=(D[:,:2]*[sx,sy]+[r*np.cos(a),r*np.sin(a)]+h)%(2*h)-h; q[:,2]=(D[:,2]*sx*sy)%180; yield q
def run(P,D,drv,seed):
    r=P.search(D,drv); nul=[P.search(q,drv,refine=6)['lnl'] for q in broken(D,P.half,seed)]; r['nulls']=[round(x,2) for x in nul]; r['nullmax']=max(nul); r['reported']=bool(r['nmatch']>=1 and r['lnl']-r['second']>=4 and r['lnl']>=max(nul)); r['ndet']=len(D); return r
def predict(E,A,ra0,de0,half,lon,lat,j0,j1,vmax,step=1.0):
    """places at five moments of every day of the window for all asteroids that come into the field"""
    ms=np.arange(np.floor(j0)+.5-lon/360,j1); c=A.unit(ra0,de0); R=np.radians(np.hypot(*half)/3600+1.5); K=[];I=[]; bri=E.H<vmax+1; cr=np.cos(R); wide=np.cos(R+np.radians(14)); old=-1
    def dirs(k): x=np.asarray(E.P[k])-E.earth(E.ep[k]); return ((x@c)/np.sqrt((x*x).sum(1))>wide)&bri
    for i,m in enumerate(ms):
        tt=m+A.dT(m)/86400; k=min(int((tt-E.ep[0])//E.h),len(E.ep)-2); f=(tt-E.ep[k])/E.h
        if k!=old: sub=np.where(dirs(k)|dirs(k+1))[0]; P0=np.asarray(E.P[k])[sub]; P1=np.asarray(E.P[k+1])[sub]; old=k
        if not len(sub): continue
        x=P0*(1-f)+P1*f-E.earth(tt); w=sub[(x@c)/np.sqrt((x*x).sum(1))>cr]; K.append(np.full(len(w),i)); I.append(w)
    K=np.concatenate(K);I=np.concatenate(I); X=[];VV=[]
    for nd in NODES: u,v=A.predict(E,I,ms[K]+nd,lon,lat); X.append(A.tan(u,ra0,de0)); VV.append(v)
    X=np.array(X); v=np.mean(VV,0); near=(np.abs(X)<np.asarray(half)+120).all(2).any(0)&(v<vmax); return ms,K[near],X[:,near],v[near],I[near]
