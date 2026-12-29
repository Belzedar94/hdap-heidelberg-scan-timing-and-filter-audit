import csv,io,collections
A=list(csv.DictReader(open('filt/plates_text.csv',encoding='utf8'))); A=[{k.strip().strip('"').lower():v for k,v in a.items()} for a in A]
pid=[k for k in A[0] if 'plateid' in k or k=='plate'][0]
raw=open('svn/pk9476.csv','rb').read().decode('utf8','replace'); L=list(csv.reader(io.StringIO(raw),delimiter=';')); H=L[0]
C=collections.defaultdict(list)
for r in L[1:]:
    if len(r)==len(H): C[r[0].strip()].append(dict(zip(H,[x.strip() for x in r])))
if __name__=='__main__':
    n=collections.Counter(); ex=collections.defaultdict(list)
    for a in A:
        k=a[pid].strip()
        if k not in C: n['not in catalogue']+=1; continue
        c=C[k][0]; obs=[x.strip() for x in c['Observer'].split(',')]
        s=len(obs)-1
        ar=[a['observer'],a['emulsion'],a['filter'],a['object']]
        if s==0:
            ok=(a['emulsion']==c['Emulsion'],a['filter']==c['Filter'],a['object']==c['Object']); n[('1 obs emul/filt/obj equal',ok)]+=1
            if not ok[1]: ex['1f'].append((k,a['filter'],c['Filter'],a['emulsion'],c['Emulsion']))
        else:
            sh=a['emulsion']==obs[1]; exp=(obs[2] if s>=2 else c['Emulsion']); f=a['filter']==exp
            n[('multi',len(obs),'emulsion=2nd observer',sh,'filter as shift',f,'filter right',a['filter']==c['Filter'])]+=1
            ex[(len(obs),sh,f)].append((k,ar,{q:c[q] for q in('Object','Filter','Colour','Emulsion','Observer','Remark')}))
    for k,v in sorted(n.items(),key=str): print(k,v)
    for k,v in ex.items(): print('==',k,len(v)); [print('  ',x) for x in v[:6]]
