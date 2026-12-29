"""Writes data/filters of the bundle from the results of the filter test. usage: collect_filters.py BUNDLE (in run5)"""
import sys,os,csv,json,glob,shutil,numpy as np
sys.path.insert(0,'filt'); from shift import A,C,pid
B=sys.argv[1]; D=B+'/data/filters'; shutil.rmtree(D,ignore_errors=True); os.makedirs(D+'/stars'); sys.path.insert(0,B+'/code'); import hdap
def table(p,H,R):
    with open(p,'w',encoding='utf8',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(H); w.writerows(R)
P,K=hdap.load(B+'/data'); X={x['file']:x for x in P}; R=[]
for a in A:
    f=a['accref'].split('/data/')[1]; x=X[f]; k=x['cat']; L=C.get(a[pid].strip(),[])
    c=next((c for c in L if k and c['Date']==k['date'] and c['TM_Start']==k['start'] and c['Object']==k['object']),L[0] if L else None)
    if not c: continue
    assert c['Filter']==k['filter'],(a[pid],c,k); R.append([f,a['emulsion'],a['filter'],c['Observer'],c['Emulsion'],c['Colour'],c['Camera']])
table(D+'/entries.csv',['file','archive_emulsion','archive_filter','observers','emulsion','band','camera'],sorted(R)); print(len(R),'entries')
F=('OBSERVER','EMULSION','FILTER','COLOR','INSTRUME','OBJECT','REMARKS'); H=[json.loads(l) for l in open('filt/heads.jsonl')]; table(D+'/headers.csv',['plate','file',*F],sorted([h['plate'],h['file'],*[h[k] or '' for k in F]] for h in H)); print(len(H),'headers')
M=('stars_used','faint_limit','wavelength_um','error_um','low_um','high_um','scatter_mag','scatter_U','scatter_B','scatter_V','scatter_R','scatter_I','band','verdict')
T=[json.loads(l) for l in open('image/filters/results.jsonl')]; table(D+'/test.csv',['plate','file','group','rank','predicted_band','replaced','stars_on_strip',*M],[[r['plate'],r['file'],r['group'],r['rank'],r['predicted_band'],r.get('replaced',''),r.get('stars_on_strip',''),*[r.get(k,'') for k in M]] for r in T]); print(len(T),'plates of the test')
O=[json.loads(l) for l in open('image/filters/old.jsonl')]; table(D+'/old_plates.csv',['plate','development','archive_emulsion','archive_filter','stars_matched',*M],[[r['plate'],'yes' if r['development'] else 'no',r['archive_emulsion'],r['archive_filter'],r.get('stars_matched',''),*[r.get(k,'') for k in M]] for r in O]); print(len(O),'old plates')
for f in glob.glob('image/filters/*_stars.npz')+glob.glob('image/filters/*_old.npz'):
    z=np.load(f); np.savez_compressed(f"{D}/stars/{os.path.basename(f).rsplit('_',1)[0]}.npz",**{k:z[k].astype('f4') for k in z.files if k not in('curve','G')})
print(sum(os.path.getsize(f) for f in glob.glob(D+'/stars/*'))//1024,'KiB of star tables')
