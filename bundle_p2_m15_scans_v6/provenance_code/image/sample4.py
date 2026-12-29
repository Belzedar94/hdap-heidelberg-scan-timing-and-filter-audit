"""Draws the fourth part of the image test: plates without a known fault on which the observers measured at least two asteroids at the archive's time. usage: sample4.py BUILD_OUTPUTS DATA CODE OUT.json"""
import csv,hashlib,json,re,sys
O,D,K,F=sys.argv[1:5]; sys.path.insert(0,K); from hdap import *
P,_=load(D); S=Positions(D+'/published_positions.txt'); R={r['file']:r['result'] for r in rows(O+'/checked_plates.csv')}; old={x['plate'] for x in json.load(open('image/sample_all.json'))}; key=lambda p:hashlib.sha256(('hdap image test '+p).encode()).hexdigest(); out=[]
def good(x): return x['tel'] in 'BDG' and x['ra'] is not None and (x['exp'] or 0)>=1200 and R[x['file']]=='time agrees with published positions' and x['plate'] not in old and len({S.line[i][:12] for i in S.near(x,x['rec']) if re.match(r'\d{5}',S.line[i])})>=2
for t,g,n,a,b in (('B','control Bruce, asteroids measured',3,1920,1965),('G','control Wolf, asteroids measured',3,1891,1902),('D','control Walz, asteroids measured',2,1920,1942)):
    L=sorted({x['plate']:x for x in P if x['tel']==t and a<=x['s'].year<=b and good(x)}.values(),key=lambda x:key(x['plate'])); print(g,len(L),[x['plate'] for x in L[:n]])
    for i,x in enumerate(L[:n+8]): m=round(x['rec'],6); out.append(dict(group=g,rank=i,wanted=n,plate=x['plate'],file=x['file'],exposure_s=x['exp'],recorded_middle_mjd=m,corrected_middle_mjd=m))
json.dump(out,open(F,'w',newline='\n'),indent=0)
