"""The filter test. usage: run5.py (in run5). Plates in the order of the draw, one minute between two scans. Rules: image/IMAGE_PROTOCOL_5.md"""
import sys,os,json,time,urllib.error,numpy as np
sys.path.insert(0,'filt'); import bands as B,fetch
F='image/filters/'; os.makedirs(F,exist_ok=True); A=json.load(open('image/sample5.json')); R=F+'results.jsonl'
def state(): return {json.loads(l)['plate']:json.loads(l) for l in open(R)} if os.path.exists(R) else {}
def todo():
    S=state(); out=[]
    for g in dict.fromkeys(x['group'] for x in A):
        good=0
        for x in [x for x in A if x['group']==g]:
            if good>=x['wanted']: break
            r=S.get(x['plate'])
            if r and r.get('replaced'): continue
            good+=1
            if not r: out.append(x)
    return sorted(out,key=lambda x:(x['rank'],x['group']))
def write(r): open(R,'a',newline='\n').write(json.dumps(r,default=float)+'\n'); print({k:v for k,v in r.items() if k in('plate','group','replaced','wavelength_um','error_um','band','stars_used','verdict')},flush=True)
while todo():
    x=todo()[0]; n=x['plate']; o=F+n; base={k:x[k] for k in('plate','file','group','rank','predicted_band')}
    try:
        H=B.head(x['file'])
        if 'CD1_1' not in H: write(dict(base,replaced='no plate solution in the header')); continue
        G=B.stars(H,*B.PART(n)); fetch.main(x['file'],o+'.npz',B.SCALE(n),*B.PART(n)); time.sleep(60)
    except urllib.error.HTTPError as e:
        if e.code in(404,410): write(dict(base,replaced='scan '+repr(e)[:100])); continue
        print(n,repr(e)[:150],flush=True); time.sleep(120); continue
    except (OSError,AssertionError) as e: print(n,'server silent, later again',repr(e)[:150],flush=True); time.sleep(120); continue
    ep=float(H['DATE-OBS'][:4])+.5
    try:
        fit=B.locate(o+'.npz',G,o+'_src.npz',ep)
        if fit[0]<40 or fit[1]>1.2 or fit[3]<.05: write(dict(base,replaced=f'no position solution {fit}')); os.remove(o+'.npz'); continue
        r=B.measure(o+'.npz',o+'_src.npz',G,ep)
    except Exception as e: write(dict(base,replaced='no position solution '+repr(e)[:100])); os.remove(o+'.npz'); continue
    if isinstance(r,dict): write(dict(base,fit=fit,**r,verdict='no answer')); os.remove(o+'.npz'); continue
    r,T,c=r; v='no answer' if r['error_um']>.04 else 'uncertain' if r['stars_used']<100 else 'answer'; H={k:H.get(k) for k in('DATE-OBS','OBJECT','COLOR','EMULSION','FILTER','OBSERVER','REMARKS','TELESCOP')}
    np.savez_compressed(o+'_stars.npz',**{k:q.astype('f4') for k,q in T.items()},half=np.load(o+'_src.npz')['half'],curve=c.astype('f4')); write(dict(base,header=H,fit=fit,**r,verdict=v)); os.remove(o+'.npz'); os.remove(o+'_src.npz')
print('finished',flush=True)
