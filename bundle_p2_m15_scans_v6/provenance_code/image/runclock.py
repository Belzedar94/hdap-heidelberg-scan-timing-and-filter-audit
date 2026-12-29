"""usage: runclock.py FOLDER OUT.jsonl YEARS PLATE[:shift_days] ...   the recorded date only sets the middle of the window, moved by a random amount"""
import sys,os,json,time,hashlib,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ephem import *; import imgclock as C
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','b2','code')); from hdap import load
def window(plate,rec,years):
    """window of +- years around a moment that lies up to 100 days away from the recorded date; the search is not told where the recorded date is"""
    r=np.random.default_rng(int(hashlib.sha256(('window '+plate).encode()).hexdigest()[:12],16)); c=rec+2400000.5+r.uniform(-100,100); return c-365.25*years,c+365.25*years
def one(E,d,n,rec,exp,years,keep=None):
    z=np.load(f'{d}/{n}_src.npz'); tel=n[0]; j0,j1=window(n,rec,years); j0,j1=max(j0,E.ep[0]+30),min(j1,E.ep[-1]-30); t0=time.time(); half=z['half']; ms,K,X,v,I=C.predict(E,A,float(z['ra0']),float(z['de0']),half,LON,LAT,j0,j1,C.CONF[tel]['vlim']+1.); X=np.round(np.clip(X,-32000,32000)); v=np.round(v,2)
    D=np.round(C.detections(z,tel),2); dr=np.round(C.drift(z),1); P=C.Plate(ms,K,X,v,tel,exp,half,I); seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16); t1=time.time(); r=C.run(P,D,dr,seed); r['hits']=[(str(E.name[I[m]]).strip(),round(a,1),round(b,1),round(c,1)) for m,a,b,c in r['hits']]; r.update(plate=n,drift=dr.tolist(),nights=len(ms),predicted=len(K),seconds=round(time.time()-t0))
    if keep: np.savez_compressed(f'{keep}/{n}.npz',ms=ms,K=K.astype('i2'),X=X.astype('i2'),v=v.astype('f4'),I=I.astype('i2'),D=D.astype('f4'),drift=dr,half=half,exposure=exp,seed=seed)
    return r
def show(r,rec,cor): return '%-8s ndet %d drift %.0f lnl %.1f second %.1f null %.1f match %d %s | from recorded %+.3f d, from corrected %+.1f min (sd %.1f) | %s'%(r['plate'],r['ndet'],np.hypot(*r['drift']),r['lnl'],r['second'],r['nullmax'],r['nmatch'],'REPORTED' if r['reported'] else '-',r['t']-rec-2400000.5,(r['t']-cor-2400000.5)*1440,r['sd_min'],[(h[0][:14],h[1],h[2],h[3]) for h in r['hits'] if h[3]>1])
if __name__=='__main__':
    E=eph(); T={x['plate']:x for x in load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','b2','data'))}
    for a in sys.argv[4:]:
        n,k=(a.split(':')+['0'])[:2]; x=T[n]
        try: r=one(E,sys.argv[1],n,x['rec'],x['exp'],float(sys.argv[3]))
        except ValueError as e: print(n,e,flush=True); continue
        print(show(r,x['rec'],x['cor']+float(k)),r['seconds'],'s',flush=True); open(sys.argv[2],'a').write(json.dumps(r)+'\n')
