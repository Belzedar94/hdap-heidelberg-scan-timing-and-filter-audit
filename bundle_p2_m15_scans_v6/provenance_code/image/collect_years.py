"""usage: collect_years.py YEARS_FOLDER TEST_FOLDER SAMPLE_ALL.json TARGET   writes years.csv (nine plates with slips of years, and as control every drawn plate with a position solution) and the matched stars of the nine plates for the replay"""
import sys,os,json,csv,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import pmclock as P
from scipy.spatial import cKDTree
Y,F,S,T=sys.argv[1:5]; os.makedirs(T,exist_ok=True); head='plate,part,recorded_year,corrected_year,year_found,year_found_from_the_other_start,doubled_error,stars,scatter_arcsec,no_answer'.split(','); out=[]
def matched(src,gaia,y0,tol=2.0):
    """the stars that pmclock.once uses at the year y0: place in the field, difference scan minus catalogue, motion, brightness"""
    z=np.load(src); X=z['X'].astype('f8'); G=np.load(gaia); G=G[~np.isnan(G[:,2])]; r0,d0,half,sc=float(z['ra0']),float(z['de0']),z['half'],float(z['scale']); pm=G[:,2:4]
    st,cz=P.tan(G[:,0]+pm[:,0]*(y0-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(y0-2016)/3.6e6,r0,d0); k=(cz>.5)&(np.abs(st)<half*1.02).all(1); st,g,pm=st[k],G[k,4],pm[k]
    d,j=cKDTree(X).query(st); d2=cKDTree(st).query(st,k=2)[0][:,1]; ii=np.flatnonzero((d<tol*sc)&(d2>4*tol*sc)); _,ix,c=np.unique(j[ii],return_index=True,return_counts=True); ii=ii[ix[c==1]]
    return dict(u=(st[ii]/half.max()).astype('f4'),r=(X[j[ii]]-st[ii]).astype('f4'),v=(pm[ii]/1000).astype('f4'),g=g[ii].astype('f4'),y0=y0)
for l in open(Y+'/years.jsonl'):
    r=json.loads(l); o=dict.fromkeys(head,''); o.update(plate=r['plate'],part='slip of years',recorded_year=r['recorded'],corrected_year=r['corrected'],no_answer=r.get('no_answer',''))
    if 'from_corrected' in r:
        a,b=r['from_recorded'],r['from_corrected']; p=f"{Y}/{r['plate']}"; m=matched(p+'_src.npz',p+'_gaia.npy',b['year']); np.savez_compressed(f"{T}/{r['plate']}_stars.npz",**m); o.update(year_found=b['year'],year_found_from_the_other_start=a['year'],doubled_error=round(2*b['sd'],2),stars=b['stars'],scatter_arcsec=b['scatter_arcsec'])
    out.append(o)
done={json.loads(l)['plate']:json.loads(l) for l in open(F+'/results.jsonl')}; A={x['plate']:x for x in json.load(open(S))}; yr=lambda m:round(1858.8761+m/365.2425,2)
for n,r in sorted(done.items()):
    if r.get('replaced') or not os.path.exists(f'{F}/{n}_src.npz') or n not in A: continue
    c,q=yr(A[n]['corrected_middle_mjd']),yr(A[n]['recorded_middle_mjd']); a,b=(P.year(f'{F}/{n}_src.npz',f'{F}/{n}_gaia.npy',s) for s in (c,c-30)); o=dict.fromkeys(head,''); o.update(plate=n,part='control',recorded_year=q,corrected_year=c,year_found=a['year'],year_found_from_the_other_start=b['year'],doubled_error=round(2*a['sd'],2),stars=a['stars'],scatter_arcsec=a['scatter_arcsec']); out.append(o); print(n,c,a,b['year'],flush=True)
with open(T+'/years.csv','w',newline='',encoding='ascii') as f: w=csv.DictWriter(f,head,lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out),'plates')
