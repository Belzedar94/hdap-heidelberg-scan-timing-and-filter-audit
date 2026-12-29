"""Gaia DR3 stars of one field from a VizieR mirror, in strips: usage gaia.py RA DEC WIDTH HEIGHT(deg) GMAX OUT.npy"""
import sys,urllib.request,urllib.parse,numpy as np,time,io
HOSTS=['vizier.idia.ac.za','vizier.cfa.harvard.edu']
def strip(ra,de,w,h,g):
    q=urllib.parse.urlencode([('-source','I/355/gaiadr3'),('-c',f'{ra%360:.5f} {de:+.5f}'),('-c.bd',f'{w:.3f}x{h:.3f}'),('-out','RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag'),('Gmag',f'<{g}'),('-out.max','400000')])
    for n in range(8):
        try:
            t=urllib.request.urlopen(urllib.request.Request(f'https://{HOSTS[n%2]}/viz-bin/asu-tsv?'+q,headers={'User-Agent':'research-client/1.0'}),timeout=120).read().decode('latin1')
            if not t.endswith('\n\n') or '\nRA_ICRS\t' not in t: raise OSError('no end mark '+t[-60:])
            A=[]
            for l in t.split('\n'):
                x=l.split('\t')
                if len(x)==5:
                    try: A.append([float(v) if v.strip() else np.nan for v in x])
                    except ValueError: pass
            return np.array(A).reshape(-1,5)
        except Exception as e: print('star query',HOSTS[n%2],repr(e)[:160],flush=True); time.sleep(3+5*n)
    raise SystemExit('no star catalogue')
def disk(ra,de,w,h,g):
    """the same stars in one request from the Astro Data Lab of NOIRLab"""
    q=f"SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM gaia_dr3.gaia_source WHERE phot_g_mean_mag<{g} AND 't'=Q3C_RADIAL_QUERY(ra,dec,{ra%360:.5f},{de:.5f},{np.hypot(w,h)/2:.4f})"
    t=urllib.request.urlopen(urllib.request.Request('https://datalab.noirlab.edu/tap/sync',data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=500000,QUERY=q)).encode(),headers={'User-Agent':'research-client/1.0'}),timeout=240).read().decode('latin1')
    if not t.startswith('ra,'): raise OSError('error reply')
    return np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,ndmin=2)
def field(ra,de,w,h,g):
    try: return disk(ra,de,w,h,g)
    except Exception as e: print('star query NOIRLab',repr(e)[:100],flush=True)
    n=int(np.ceil(h/2.)); d=h/n; return np.unique(np.concatenate([strip(ra,de-h/2+d*(i+.5),w/np.cos(np.radians(min(80,abs(de)+h/2)))*1.0,d+.02,g) for i in range(n)]),axis=0)
if __name__=='__main__':
    a=list(map(float,sys.argv[1:6])); t=time.time(); A=field(*a); np.save(sys.argv[6],A.astype('f8')); print(len(A),'stars',round(time.time()-t),'s')
