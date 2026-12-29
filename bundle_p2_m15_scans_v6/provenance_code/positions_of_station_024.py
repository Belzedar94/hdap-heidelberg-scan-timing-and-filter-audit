"""All lines of an MPC observation file from the stations listed below. Nothing but these lines is stored. Bounded memory; after any error it goes back to the last saved state. usage: positions_of_station_024.py NAME OUT"""
import sys,http.client,zlib,re,time
N,O=sys.argv[1:3]; H='www.minorplanetcenter.net'; U='/iau/ECS/MPCAT-OBS/'+N; rx=re.compile(rb'[^\n]{77}(?:024|025|493|012|020|029|033|049|057|062|094|095|098|381|690|711|760|810|839)(?=\r?\n)'); t0=time.time(); size=None; last=0; back=0; out=open(O,'wb')
st=dict(d=zlib.decompressobj(47),pos=0,tail=b'',n=0,raw=0,off=0); save=dict(st,d=st['d'].copy())
while size is None or st['pos']<size:
    try:
        c=http.client.HTTPSConnection(H,timeout=120); c.request('GET',U,headers={'User-Agent':'python-client','Range':f"bytes={st['pos']}-"}); r=c.getresponse(); assert r.status==206,r.status; size=int(r.getheader('Content-Range').split('/')[1])
        while True:
            b=r.read(1<<18)
            if not b: break
            m=len(b)
            while b:
                x=st['d'].decompress(b,1<<21); st['raw']+=len(x); x=st['tail']+x; k=x.rfind(b'\n')+1; L=rx.findall(x[:k]); st['tail']=x[k:]; st['n']+=len(L)
                for l in L: out.write(l+b'\n'); st['off']+=len(l)+1
                b=st['d'].unconsumed_tail
                if st['d'].eof: b=st['d'].unused_data; st['d']=zlib.decompressobj(47)
            st['pos']+=m
            if st['pos']-save['pos']>1<<26: out.flush(); save=dict(st,d=st['d'].copy())
            if time.time()-last>60: last=time.time(); print(f"{st['pos']/size:.3f} of {size/1e9:.2f} GB, {st['raw']/1e9:.1f} GB text, {st['n']} lines, {time.time()-t0:.0f} s, {back} returns",flush=True)
        c.close()
    except Exception as e:
        back+=1; print('back to',save['pos'],repr(e)[:100],'at',st['pos'],flush=True); st=dict(save,d=save['d'].copy()); out.flush(); out.seek(st['off']); out.truncate(); time.sleep(5)
out.close(); print('end',st['pos'],size,st['raw'],st['n'],'eof tail',len(st['tail']),round(time.time()-t0),flush=True)
