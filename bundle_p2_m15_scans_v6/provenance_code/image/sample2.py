"""Draws the added plates of the image test: groups C and F, and the Bruce plates with a copied clock whose right time is not known. usage: sample2.py BUILD_OUTPUTS DATA OUT.json"""
import csv,hashlib,json,sys
O,D,F=sys.argv[1:4]; C=list(csv.DictReader(open(O+'/corrections.csv',encoding='utf8'))); P={r['file']:r for r in csv.DictReader(open(D+'/hdap_plates.csv',encoding='utf8'))}; key=lambda p:hashlib.sha256(('hdap image test '+p).encode()).hexdigest(); out=[]
ok=lambda r:P[r['file']]['ra_deg'] and float(r['logged_exposure_s'] or 0)>=1200 and r['plate'][0] in 'BDG'
G={'F time not known':([r for r in C if r['status']=='time wrong, right time not known' and r['plate'][0]=='B' and ok(r)],99),'F':([r for r in C if r['group']=='F' and r['status']=='shown' and r['corrected_middle_mjd'] and ok(r)],6),'C':([r for r in C if r['group']=='C' and r['status']=='shown' and ok(r)],6)}
for g,(L,n) in G.items():
    L.sort(key=lambda r:key(r['plate'])); n=min(n,len(L)); print(g,len(L),'wanted',n,[r['plate'] for r in L[:n]])
    for i,r in enumerate(L[:n+8]): m=round(float(P[r['file']]['date_obs_mjd']),6); out.append(dict(group=g,rank=-1 if n==len(L) else i,wanted=n,plate=r['plate'],file=r['file'],exposure_s=float(r['logged_exposure_s']),recorded_middle_mjd=m,corrected_middle_mjd=float(r['corrected_middle_mjd'] or m)))
json.dump(out,open(F,'w',newline='\n'),indent=0)
