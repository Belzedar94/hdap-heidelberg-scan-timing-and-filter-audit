import sys,json,time,os; sys.path.insert(0,'filt'); import bands as B; from shift import *
O='filt/heads.jsonl'; done={json.loads(l)['file'] for l in open(O)} if os.path.exists(O) else set(); L=[]
for a in A:
    c=C.get(a[pid].strip())
    if c and ',' in c[0]['Observer']: L.append((a['filter']==c[0]['Filter'],a[pid],a['accref'].split('/data/')[1]))
L.sort(); print(len(L),sum(not x[0] for x in L))
for same,n,f in L:
    if f in done: continue
    for t in range(6):
        try: H=B.head(f); break
        except Exception as e: print(n,repr(e)[:80],flush=True); time.sleep(30)
    else: continue
    open(O,'a',newline='\n').write(json.dumps(dict(plate=n,file=f,**{k:H.get(k) for k in('OBJECT','DATE-OBS','OBSERVER','EMULSION','FILTER','COLOR','REMARKS','TELESCOP','INSTRUME')}))+'\n'); time.sleep(2)
print('finished')
