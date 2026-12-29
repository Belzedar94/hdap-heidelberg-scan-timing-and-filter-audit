"""The same question for the old plates of the clock test, from the source lists that were kept (no scan is read again). usage: old.py PLATE ... | all"""
import sys,os,json,glob,time,hashlib,io,numpy as np
sys.path.insert(0,'filt'); import bands as B
from scipy.spatial import cKDTree
R={'G':(2.0,13.5,(10.5,11.5,12.5)),'D':(1.25,17.,(14.5,15.5)),'B':(1.5,15.5,(12.5,13.5,14.5))}   # half width of the part used (degrees), faintest star, limits tried in turn
def stars(r0,d0,w,g):
    T=[]; n=2
    for i in range(n):
        a,b=d0-w+2*w*i/n,d0-w+2*w*(i+1)/n; c=np.cos(np.radians(max(abs(a),abs(b)))); lo,hi=r0-w/c,r0+w/c
        for x,y in([(lo,hi)] if lo>=0 and hi<=360 else [(lo%360,360),(0,hi%360)]):
            t=B.esa(f"SELECT g.ra,g.dec,g.pmra,g.pmdec,g.phot_g_mean_mag,s.u_jkc_mag,s.b_jkc_mag,s.v_jkc_mag,s.r_jkc_mag,s.i_jkc_mag FROM gaiadr3.gaia_source AS g LEFT OUTER JOIN gaiadr3.synthetic_photometry_gspc AS s ON g.source_id=s.source_id WHERE g.phot_g_mean_mag<{g} AND g.ra BETWEEN {x:.5f} AND {y:.5f} AND g.dec>={a:.5f} AND g.dec<{b:.5f}"); T.append(np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,ndmin=2).reshape(-1,10))
    return np.concatenate(T)
def basis(T):
    s=lambda v:(v-np.median(v))/max(np.ptp(v)/2,1e-6); u,n,p=s(T['base']),s(np.log10(T['npix'])),s(np.log10(T['peak'])); S0=abs(T['X']).max(); P=B.S.poly(T['X'][:,0]/S0,T['X'][:,1]/S0,3 if len(u)>=400 else 2); return np.concatenate([np.stack([u**i for i in range(1,6)]+[n,n*n,p,p*p,n*p],1),P,u[:,None]*P[:,1:3]],1)
def one(src,epoch,boots=40):
    z=np.load(src); t=z.files; w,g,L=R[os.path.basename(src)[0]]; r0,d0=float(z['ra0']),float(z['de0']); f=src.replace('_src.npz','_gspc.npy'); G=np.load(f) if os.path.exists(f) else stars(r0,d0,w,g); np.save(f,G); pm=np.nan_to_num(G[:,2:4]); st=B.S.tan(G[:,0]+pm[:,0]*(epoch-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(epoch-2016)/3.6e6,r0,d0)[0]; X=z['X'].astype('f8'); k=(abs(X)<w*3600*.98).all(1); q=np.nonzero(k)[0]; sc=float(z['scale'])
    d,j=cKDTree(st).query(X[q]); d2,i2=cKDTree(X[q]).query(st[j]); own=(d<2.5*sc)&(i2==np.arange(len(q))); nb=cKDTree(st).query_ball_point(st[j],7*sc); alone=np.array([all(a==p or G[a,4]>G[p,4]+2.5 for a in l) for p,l in zip(j,nb)]); m=own&alone; q,j=q[m],j[m]; base=np.log10(z['flux'][q].astype('f8')); g5=G[j]; full=np.isfinite(g5[:,5:10]).all(1); o=np.argsort(base); med=np.array([np.median(g5[o[max(0,i-25):i+25],4]) for i in range(0,len(o),10)])
    for gl in L:
        h=med<gl; k=full&(base>(base[o[::10]][np.argmax(h)] if h.any() else 99)); n=int(k.sum())
        if n>=(400 if gl!=L[-1] else 0): break
    r=dict(stars_matched=len(q),stars_used=n,faint_limit=gl)
    if n<40: return r,None,None
    T=dict(base=base[k],npix=z['npix'][q][k],peak=z['pk'][q][k],X=X[q][k],M=g5[k,5:10],G=g5[k,4]); A=basis(T); c=B.curve(A,T['M']); l=B.low(c); rng=np.random.default_rng(20261228); b=[]
    for _ in range(boots): i=rng.integers(0,n,n); b.append(B.low(B.curve(A[i],T['M'][i])))
    at=[round(float(B.scatter(A,T['M'][:,i])[0]),4) for i in range(5)]; r.update(wavelength_um=round(float(l),4),error_um=round(float(np.std(b)),4),low_um=round(float(np.percentile(b,5)),4),high_um=round(float(np.percentile(b,95)),4),scatter_mag=round(float(c.min()),4),**{'scatter_'+x:v for x,v in zip('UBVRI',at)},band=B.band(l)); return r,T,c
YEAR=dict(B5260b=1927.7,B5480b=1928.5,B5853b=1932.2,D4849=1936.4,D5028=1938.5,D5029=1941.4,G999=1896.4,G1247=1899.1); DEV=('G1447','D5079','B8104a')
if __name__=='__main__':
    F={os.path.basename(f)[:-8]:f.replace('\\','/') for f in glob.glob('image/test/*_src.npz')+glob.glob('image/years/*_src.npz')}; O='image/filters/old.jsonl'; os.makedirs('image/filters',exist_ok=True); done={json.loads(l)['plate'] for l in open(O)} if os.path.exists(O) else set()
    for n in sorted(F):
        if n in done: continue
        H=json.loads(str(np.load(F[n])['H']))
        try: r,T,c=one(F[n],YEAR.get(n) or float(H['DATE-OBS'][:4])+.5)
        except OSError as e: print(n,repr(e)[:80],flush=True); continue
        except Exception as e: r,T,c=dict(note='no position solution '+repr(e)[:80]),None,None
        r=dict(plate=n,development=n in DEV,archive_emulsion=H.get('EMULSION') or '',archive_filter=H.get('FILTER') or '',**r,verdict='no answer' if T is None or r['error_um']>.04 else 'uncertain' if r['stars_used']<100 else 'answer')
        if T: np.savez_compressed(f'image/filters/{n}_old.npz',**{k:q.astype('f4') for k,q in T.items()},curve=c.astype('f4'))
        open(O,'a',newline='\n').write(json.dumps(r,default=float)+'\n'); print(n,r.get('wavelength_um'),r.get('error_um'),r.get('band'),r.get('stars_used'),r['verdict'],flush=True); time.sleep(3)
    print('finished',flush=True)
