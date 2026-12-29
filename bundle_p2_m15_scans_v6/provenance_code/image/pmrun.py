"""The third part of the image test. Waits until the scans of the first two parts are read. usage: pmrun.py PLATES.csv FOLDER SCANS_LOG"""
import sys,os,csv,json,time,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); A,F,LOG=sys.argv[1:4]; sys.argv=['runtest.py','stars','image/sample_all.json',F]; sys.path.insert(0,HERE)
import stars_esa,fetch,gaia,sources as S,pmclock as P,runtest as R
from datetime import datetime
os.makedirs(F,exist_ok=True); yr=lambda s:(lambda t:t.year+(t.timetuple().tm_yday-.5)/365.25)(datetime.fromisoformat(s)); done={json.loads(l)['plate'] for l in open(F+'/years.jsonl')} if os.path.exists(F+'/years.jsonl') else set()
while 'finished' not in open(LOG).read(): time.sleep(30)
for x in csv.DictReader(open(A)):
    n=x['plate']; p=lambda e:f'{F}/{n}{e}'
    if n in done: continue
    a,b=yr(x['recorded']),yr(x['corrected'])
    for k in range(20):
        try:
            if not os.path.exists(p('.npz')): fetch.main(x['file'],p('.part.npz'),R.SC[n[0]],*((.25,.75) if n[0]=='B' else ())); os.replace(p('.part.npz'),p('.npz')); time.sleep(60)
            if not os.path.exists(p('_gaia.npy')):
                with fetch.get('http://dc.g-vo.org/getproduct/lswscans/data/'+x['file'],0,57599) as r: H,_=fetch.cards(r.read())
                ny,y0=(H['NAXIS2']//2,H['NAXIS2']//4) if n[0]=='B' else (H['NAXIS2'],0); np.save(p('_gaia.npy'),gaia.field(*R.field(H,ny,H['NAXIS1'],1,y0),R.GLIM[n[0]]))
            break
        except (Exception,SystemExit) as e: print(n,repr(e)[:200],flush=True); time.sleep(120)
    else: continue
    r=dict(plate=n,recorded=round(a,2),corrected=round(b,2))
    try:
        S.main(p('.npz'),p('_gaia.npy'),p('_src.npz'),(a+b)/2); z=np.load(p('_src.npz')); fit=(int(z['nstar']),round(float(z['rms']/z['scale']),2)); r.update(stars_in_the_position_fit=fit[0],rms_px=fit[1])
        if fit[0]<300 or fit[1]>1.6: r['no_answer']='no position solution'
        else: r.update(from_recorded=P.year(p('_src.npz'),p('_gaia.npy'),a),from_corrected=P.year(p('_src.npz'),p('_gaia.npy'),b))
    except Exception as e: r['no_answer']=repr(e)[:150]
    open(F+'/years.jsonl','a').write(json.dumps(r)+'\n'); print(r,flush=True)
    if os.path.exists(p('.npz')): os.remove(p('.npz'))
