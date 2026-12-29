"""The image test. usage: runtest.py scans|stars|clock SAMPLE.json FOLDER   three loops that wait for each other. Rules: IMAGE_PROTOCOL.md"""
import sys,os,json,time,shutil,hashlib,traceback,urllib.error,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import fetch,gaia,sources as S
SC={'G':5,'D':1.6,'B':3}; GLIM={'G':14.5,'D':17.5,'B':16.5}; job,sample,F=sys.argv[1:4]; A=json.load(open(sample)); os.makedirs(F+'/keep',exist_ok=True); p=lambda n,e:f'{F}/{n}{e}'
def state(): return {json.loads(l)['plate']:json.loads(l) for l in open(F+'/results.jsonl')} if os.path.exists(F+'/results.jsonl') else {}
def todo():
    """plates in the order of the draw; a plate that gives no usable scan is replaced by the next of its group"""
    R=state(); out=[]
    for g in dict.fromkeys(x['group'] for x in A):
        L=[x for x in A if x['group']==g]; n=L[0]['wanted']; good=0
        for x in L:
            if good>=n: break
            r=R.get(x['plate'])
            if r and r.get('replaced'): continue
            good+=1
            if not r: out.append(x)
    return sorted(out,key=lambda x:(x['rank'],x['group']))
def field(H,ny,nx,b,y0):
    CD=np.array([[H['CD1_1'],H['CD1_2']],[H['CD2_1'],H['CD2_2']]]); c=np.array([nx/2*b-H['CRPIX1'],ny/2*b+y0-H['CRPIX2']])@CD.T; r,e=S.untan(*c,H['CRVAL1'],H['CRVAL2']); s=3600*np.hypot(CD[0,0],CD[1,0]); w,h=(ny,nx) if abs(CD[0,1])>abs(CD[0,0]) else (nx,ny); return float(r),float(e),w*b*s/3600+.3,h*b*s/3600+.3
def write(r): open(F+'/results.jsonl','a').write(json.dumps(r)+'\n')
def main():
    if job=='clock': from ephem import eph; import ephem,runclock as RC,imgclock as C; E=eph()
    while True:
        T=todo()
        if not T: print(job,'finished',flush=True); return
        did=False
        for x in T:
            n=x['plate']
            if job=='scans' and not os.path.exists(p(n,'.npz')) and not os.path.exists(p(n,'_src.npz')) and not os.path.exists(p(n,'.bad')) and shutil.disk_usage(F).free>2.5e9:
                did=True
                try: fetch.main(x['file'],p(n,'.part.npz'),SC[n[0]],*((.25,.75) if n[0]=='B' else ())); os.replace(p(n,'.part.npz'),p(n,'.npz')); time.sleep(60)
                except urllib.error.HTTPError as e:
                    print(n,repr(e)[:200],flush=True)
                    if e.code in(404,410): open(p(n,'.bad'),'w').write('scan '+repr(e)[:200])
                    else: time.sleep(300)
                except Exception as e: print(n,'server silent, later again',repr(e)[:120],flush=True); time.sleep(300)
                break
            if job=='stars' and not os.path.exists(p(n,'_gaia.npy')) and not os.path.exists(p(n,'.bad')):
                did=True
                try:
                    with fetch.get('http://dc.g-vo.org/getproduct/lswscans/data/'+x['file'],0,57599) as r: H,_=fetch.cards(r.read())
                    ny,y0=(H['NAXIS2']//2,H['NAXIS2']//4) if n[0]=='B' else (H['NAXIS2'],0); G=gaia.field(*field(H,ny,H['NAXIS1'],1,y0),GLIM[n[0]]); np.save(p(n,'_gaia.part.npy'),G); os.replace(p(n,'_gaia.part.npy'),p(n,'_gaia.npy')); print(n,len(G),'stars',flush=True)
                except (Exception,SystemExit) as e: print(n,'stars',repr(e)[:200],flush=True); time.sleep(120)
                break
            if job=='clock':
                if os.path.exists(p(n,'.bad')): write(dict(plate=n,group=x['group'],replaced=open(p(n,'.bad')).read())); did=True; break
                if not(os.path.exists(p(n,'.npz')) and os.path.exists(p(n,'_gaia.npy'))): continue
                did=True
                try:
                    H=json.loads(str(np.load(p(n,'.npz'))['H'])); S.main(p(n,'.npz'),p(n,'_gaia.npy'),p(n,'_src.npz'),float(H['DATE-OBS'][:4])+.5); z=np.load(p(n,'_src.npz')); fit=(int(z['nstar']),round(float(z['rms']/z['scale']),2))
                    if fit[0]<300 or fit[1]>1.6: write(dict(plate=n,group=x['group'],replaced=f'no position solution, {fit[0]} stars, rms {fit[1]} px')); os.remove(p(n,'.npz')); print(n,'replaced',fit,flush=True); break
                except Exception as e: traceback.print_exc(); write(dict(plate=n,group=x['group'],replaced='no position solution, '+repr(e)[:100])); os.remove(p(n,'.npz')); break
                base=dict(plate=n,group=x['group'],rank=x['rank'],file=x['file'],recorded=x['recorded_middle_mjd'],corrected=x['corrected_middle_mjd'],stars=fit[0],rms_px=fit[1],centre=[round(float(z['ra0']),4),round(float(z['de0']),4)])
                try: r=RC.one(E,F,n,x['recorded_middle_mjd'],x['exposure_s'],1.3,F+'/keep')
                except ValueError as e: write(dict(base,reported=False,lnl=0,note=str(e))); print(n,x['group'],e,flush=True); os.remove(p(n,'.npz')); break
                print(x['group'],RC.show(r,x['recorded_middle_mjd'],x['corrected_middle_mjd']),r['seconds'],'s',flush=True); k=np.load(f'{F}/keep/{n}.npz'); P=C.Plate(k['ms'],k['K'],k['X'],k['v'],n[0],float(k['exposure']),k['half'],k['I']); D=k['D'].astype('f8'); dr=k['drift']; nm=lambda h:[(str(E.name[P.names[m]]).strip(),round(a,1),round(b,1),round(c,1)) for m,a,b,c in h]
                for w in('corrected','recorded'):
                    t=x[w+'_middle_mjd']+2400000.5; l,tt,h=C.around(P,D,dr,t); q=[C.around(P,d,dr,t)[0] for d in C.broken(D,P.half,int(k['seed']))]; r[w+'_lnl'],r[w+'_minutes'],r[w+'_hits'],r[w+'_scrambled']=round(l,2),round((tt-t)*1440,1),nm(h),[round(a,2) for a in q]
                print('    direct: corrected %.1f (%+.0f min) recorded %.1f | scrambled at most %.1f %.1f'%(r['corrected_lnl'],r['corrected_minutes'],r['recorded_lnl'],max(r['corrected_scrambled']),max(r['recorded_scrambled'])),[h for h in r['corrected_hits'] if h[3]>1],flush=True); write(dict(base,**r))
                # small pictures of the asteroids, for the figure
                I=np.load(p(n,'.npz'))['I']; J=np.linalg.pinv(z['J']); X0=z['X']; st={}
                for h in r['corrected_hits']:
                    if h[3]>1:
                        m=[i for i in range(len(P.K)) if P.K[i]==np.argmin(abs(P.ms-(x['corrected_middle_mjd']+2400000.5))) and str(E.name[P.names[i]]).strip()==h[0]][0]; q=np.einsum('i,ix->x',C.lag(x['corrected_middle_mjd']+2400000.5-P.ms[P.K[m]])[:,0],P.X[:,m]); cx,cy=I.shape[1]/2+(q@J)[0],I.shape[0]/2+(q@J)[1]; a,b=int(max(0,cy-100)),int(max(0,cx-100)); st[h[0].replace(' ','_')]=I[a:a+200,b:b+200]
                if st: np.savez_compressed(f'{F}/keep/{n}_stamps.npz',**st)
                os.remove(p(n,'.npz')); break
        if not did: time.sleep(15)
if __name__=='__main__': main()
