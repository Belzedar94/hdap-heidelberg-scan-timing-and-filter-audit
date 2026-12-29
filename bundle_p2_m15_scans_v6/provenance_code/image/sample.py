"""Draws the plates of the image test. Order inside each group: SHA-256 of 'hdap image test ' + plate name. usage: sample.py BUNDLE_WITH_TABLES OUT.json"""
import csv,hashlib,json,sys,os
sys.path.insert(0,os.path.join(sys.argv[1],'code')); from hdap import *
P={x['file']:x for x in load(sys.argv[1]+'/data')}; C=rows(sys.argv[1]+'/outputs/corrections.csv'); S={x['file']:x for x in rows(sys.argv[1]+'/outputs/single_slips.csv')}; key=lambda p:hashlib.sha256(('hdap image test '+p).encode()).hexdigest()
M='D4650 D4661 D4672 D4700 D4711 D4713 D4716 D4727 D4750 D4762 D4785 D4800 D4810 D4821 D4835 D4877 D4956 D4962 D4969 D4976 D4983 D5009 D5019 D5023 D5030 D5035 D5057 D5113 D5128 D5140'.split()   # minus start time in the header of the scan next to a date in UT
DEV={'G1155','D4882','B8904b','D4057','G724','D4794','B7359a'}; DOUBT={'G965','G1214'}; bad={x['file'] for x in C}|set(S)|{x['file'] for x in P.values() if x['plate'] in M}
clean=lambda x:x['file'] not in S and x['plate'] not in M; E=[P[x['file']] for x in C if x['group']=='E']; N=[P[x['file']] for x in C if x['group']=='N']; ok=lambda x:x['file'] not in bad and possible(x,x['rec'])
G={'N':([x for x in N if clean(x)],8,lambda x:0),'E Walz':([x for x in E if x['tel']=='D' and clean(x)],8,lambda x:0),'M':([x for x in P.values() if x['plate'] in M and x['plate']!='D5128'],8,lambda x:1),'E Bruce':([x for x in E if x['tel']=='B' and clean(x)],4,lambda x:0),
 'S':([P[f] for f,x in S.items() if x['status']=='shown' and not x['other_fault'] and x['plate'] not in M and x['plate'] not in DOUBT and 1<=abs(float(x['change_days']))<=400],8,lambda x:float(S[x['file']]['change_days'])),
 'control Wolf':([x for x in P.values() if x['tel']=='G' and 1892<=x['s'].year<=1896 and ok(x)],4,lambda x:0),'control Walz':([x for x in P.values() if x['tel']=='D' and 1925<=x['s'].year<=1942 and ok(x)],4,lambda x:0),'control Bruce':([x for x in P.values() if x['tel']=='B' and 1948<=x['s'].year<=1963 and ok(x)],3,lambda x:0)}
out=[]
for g,(L,n,k) in G.items():
    L=sorted([x for x in L if x['ra'] is not None and x['exp'] and x['exp']>=1200 and x['plate'] not in DEV],key=lambda x:key(x['plate'])); print(g,len(L),'wanted',n,[x['plate'] for x in L[:n+3]])
    for i,x in enumerate(L[:n+10]): out.append(dict(group=g,rank=i,wanted=n,plate=x['plate'],file=x['file'],exposure_s=x['exp'],recorded_middle_mjd=round(x['rec'],6),corrected_middle_mjd=round(x['cor']+k(x),6)))
with open(sys.argv[2],'w',newline='\n') as f: json.dump(out,f,indent=0)
