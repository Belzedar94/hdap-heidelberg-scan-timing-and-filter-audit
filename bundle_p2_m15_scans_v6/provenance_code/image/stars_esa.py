"""The stars loop of runtest.py with other services: Gaia DR3 from MAST, ESA or VizieR, whichever answers, in boxes of at most 2 degrees. Same field and limits as before. MAST and ESA are asked for the number of stars too, and a list with another number is refused. usage: stars_esa.py SAMPLE.json FOLDER"""
import sys,os,time,re,io,urllib.request,urllib.parse
if __name__=='__main__': sys.argv=['runtest.py','stars',*sys.argv[1:3]]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,runtest as R,gaia
TAP={'MAST':('https://mast.stsci.edu/vo-tap/api/v0.1/gaiadr3/sync','dbo.gaia_source'),'ESA':('https://gea.esac.esa.int/tap-server/tap/sync','gaiadr3.gaia_source_lite')}; used={}
def ask(url,q,n):
    """rows of n numbers"""
    t=urllib.request.urlopen(urllib.request.Request(url,data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='votable/td' if 'mast' in url else 'csv',MAXREC=1000000,QUERY=q)).encode(),headers={'User-Agent':'research-client/1.0'}),timeout=120).read().decode('latin1')
    if '<VOTABLE' in t: v=re.findall(r'<TD[^>]*?(?:/>|>([^<]*)</TD>)',t); return np.array([float(x) if x.strip() else np.nan for x in v]).reshape(-1,n)
    return np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,ndmin=2).reshape(-1,n)
def tap(s,r0,r1,d0,d1,g):
    u,t=TAP[s]; w=f'phot_g_mean_mag<{g} AND ra>={r0:.6f} AND ra<{r1:.6f} AND dec>={d0:.6f} AND dec<{d1:.6f}'; A=ask(u,f'SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM {t} WHERE {w}',5); n=int(ask(u,f'SELECT COUNT(*) AS n FROM {t} WHERE {w}',1)[0,0])
    if n!=len(A): raise OSError(f'{len(A)} of {n} stars')
    return A
def viz(r0,r1,d0,d1,g):
    q=urllib.parse.urlencode([('-source','I/355/gaiadr3'),('-out','RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag'),('Gmag',f'<{g}'),('RA_ICRS',f'{r0:.6f}..{r1:.6f}'),('DE_ICRS',f'{d0:.6f}..{d1:.6f}'),('-out.max','400000')]); e=None
    for host in gaia.HOSTS:
        try:
            t=urllib.request.urlopen(urllib.request.Request(f'https://{host}/viz-bin/asu-tsv?'+q,headers={'User-Agent':'research-client/1.0'}),timeout=120).read().decode('latin1')
            if not t.endswith('\n\n') or '\nRA_ICRS\t' not in t: raise OSError('no end mark')
            A=[]
            for l in t.split('\n'):
                x=l.split('\t')
                if len(x)==5:
                    try: A.append([float(v) if v.strip() else np.nan for v in x])
                    except ValueError: pass
            A=np.array(A).reshape(-1,5); return A[(A[:,0]<r1)&(A[:,1]<d1)]
        except Exception as err: e=err
    raise e
def boxes(ra,de,w,h):
    n=int(np.ceil(h/2)); hd=h/n
    for i in range(n):
        d0=de-h/2+hd*i; c=np.cos(np.radians(min(85,max(abs(d0),abs(d0+hd))))); m=int(np.ceil(w/2)); wr=w/c/m
        for j in range(m):
            a=(ra-w/c/2+wr*j)%360; b=a+wr
            yield from ([(a,b,d0,d0+hd)] if b<=360 else [(a,360.0,d0,d0+hd),(0.0,b-360,d0,d0+hd)])
def field(ra,de,w,h,g):
    out=[]
    for k,(r0,r1,d0,d1) in enumerate(boxes(ra,de,w,h)):
        for t in range(12):
            s=('MAST','ESA','VizieR')[t%3]
            try: A=viz(r0,r1,d0,d1,g) if s=='VizieR' else tap(s,r0,r1,d0,d1,g); used[s]=used.get(s,0)+1; out.append(A); break
            except Exception as e: print('   box',k,s,repr(e)[:70],flush=True); time.sleep(2+2*t)
        else: raise OSError('no star list')
    print('   boxes so far',used,flush=True); return np.concatenate(out)
gaia.field=field
if __name__=='__main__': R.main()
