"""Draws the plates of the filter test. Order inside each group: SHA-256 of 'hdap filter test ' + plate name. usage: sample5.py (in run5)"""
import sys,csv,json,hashlib; sys.path.insert(0,'filt'); from shift import *
key=lambda p:hashlib.sha256(('hdap filter test '+p).encode()).hexdigest(); P={r['file']:r for r in csv.DictReader(open('c3/data/hdap_plates.csv',encoding='utf8'))}
DEV=set('A571 A301 A651 A412 A50 A417 A110 A72 E6877 E6885 H64'.split()); PAN={'IIIaF','098-04','Kodak IIIaF','Kodak 098-04','103aF','Kodak 103aF','Kodak IIaF'}; BLUE={'IIIaJ','IIaO','103aO','Kodak IIIaJ','Kodak IIaO','Kodak 103aO','Kodak 103a-O','Kodak IIaJ'}; GREEN={'IIaD','103aD','Kodak IIaD'}
X=[]
for a in A:
    n=a[pid].strip(); f=a['accref'].split('/data/')[1]; c=C.get(n)
    if not c or n in DEV or not P[f]['ra_deg'] or not a['filter'] or 'prism' in c[0]['Remark']: continue
    c=c[0]; fl=c['Filter'].replace(' ',''); em=c['Emulsion']; s=',' in c['Observer'] and a['filter']!=c['Filter']; X.append(dict(plate=n,file=f,archive_filter=a['filter'],archive_emulsion=a['emulsion'],catalogue_filter=c['Filter'],catalogue_emulsion=em,catalogue_band=c['Colour'],shifted=s,kind='red' if fl[:2]=='RG' else 'ultraviolet' if fl[:3]=='UG1' and em in BLUE else 'yellow, green emulsion' if fl in('GG495','OG530','OG550') and em in GREEN else 'blue' if fl=='GG385' and em in BLUE else 'none, panchromatic' if fl=='no' and em in PAN else 'none, blue emulsion' if fl=='no' and em in BLUE else ''))
W={('red',True):(16,'R'),('ultraviolet',True):(9,'U'),('yellow, green emulsion',True):(5,'V'),('blue',True):(5,'B'),('red',False):(5,'R'),('ultraviolet',False):(3,'U'),('yellow, green emulsion',False):(2,'V'),('none, panchromatic',False):(5,'V'),('none, blue emulsion',False):(3,'B')}
out=[]
for (k,s),(n,b) in W.items():
    L=sorted([x for x in X if x['kind']==k and x['shifted']==s],key=lambda x:key(x['plate'])); print(k,'shifted' if s else 'control',len(L),'wanted',min(n,len(L)),[x['plate'] for x in L[:n]])
    for i,x in enumerate(L[:n+6]): out.append(dict(group=('shifted, ' if s else 'control, ')+k,rank=i,wanted=min(n,len(L)),predicted_band=b,**{q:v for q,v in x.items() if q not in('kind','shifted')}))
json.dump(out,open('image/sample5.json','w',newline='\n'),indent=0)
