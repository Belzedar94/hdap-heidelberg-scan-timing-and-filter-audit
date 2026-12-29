"""usage: collect.py TESTFOLDER SAMPLE.json EPH_NAMES.npz TARGET   writes results.csv and one file per plate for the replay"""
import sys,os,json,csv,numpy as np
F,S,M,T=sys.argv[1:5]; R=[json.loads(l) for l in open(F+'/results.jsonl')]; A={x['plate']:x for x in json.load(open(S))}; N=np.load(M)['name']; os.makedirs(T,exist_ok=True)
head='plate,group,rank,file,replaced_because,recorded_middle_mjd,corrected_middle_mjd,exposure_s,stars_in_the_position_fit,sources,nights,reported,reported_mjd,uncertainty_min,score,second_best_score,best_scrambled_score,score_corrected,score_recorded,best_scrambled_at_corrected,best_scrambled_at_recorded,asteroids_seen_corrected,asteroids_seen_recorded,asteroids'.split(',')
out=[]
for r in sorted(R,key=lambda r:(r['group'],A[r['plate']]['rank'])):
    x=A[r['plate']]; o=dict.fromkeys(head,''); o.update(plate=r['plate'],group=r['group'],rank=x['rank'],file=x['file'],replaced_because=r.get('replaced',''),recorded_middle_mjd=f"{x['recorded_middle_mjd']:.6f}",corrected_middle_mjd=f"{x['corrected_middle_mjd']:.6f}",exposure_s=x['exposure_s'])
    if not r.get('replaced'):
        o.update(stars_in_the_position_fit=r['stars'],reported='yes' if r['reported'] else 'no')
        if 'ndet' in r:
            see=lambda k:[h for h in r[k] if h[3]>1]; o.update(sources=r['ndet'],nights=r['nights'],score=f"{r['lnl']:.2f}",second_best_score=f"{r['second']:.2f}",best_scrambled_score=f"{r['nullmax']:.2f}",score_corrected=f"{r['corrected_lnl']:.2f}",score_recorded=f"{r['recorded_lnl']:.2f}",best_scrambled_at_corrected=f"{max(r['corrected_scrambled']):.2f}",best_scrambled_at_recorded=f"{max(r['recorded_scrambled']):.2f}",asteroids_seen_corrected=len(see('corrected_hits')),asteroids_seen_recorded=len(see('recorded_hits')),asteroids='; '.join(f"{h[0]} (V {h[1]}, {h[2]} arcsec)" for h in see('corrected_hits')))
            o.update(reported_mjd=f"{r['t']-2400000.5:.6f}",uncertainty_min=f"{r['sd_min']:.1f}") if r['reported'] else None
            with np.load(f"{F}/keep/{r['plate']}.npz") as z: q={k:z[k] for k in z.files}
            u,q['I']=np.unique(q['I'],return_inverse=True); q['names']=np.array([str(N[i]).strip() for i in u]); np.savez_compressed(f"{T}/{r['plate']}.npz",**q)
        else: o.update(asteroids=r.get('note',''))
    out.append(o)
with open(T+'/results.csv','w',newline='',encoding='ascii') as f: w=csv.DictWriter(f,head,lineterminator='\n'); w.writeheader(); w.writerows(out)
print(len(out),'plates')
