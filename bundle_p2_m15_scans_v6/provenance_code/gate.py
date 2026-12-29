"""Live Gate V0 for the Heidelberg block (HDAP). usage: gate5.py RECEIPTS_DIR. Generic client name, no personal data."""
import sys,os,re,json,csv,time,hashlib,subprocess,datetime as dt,urllib.request,urllib.parse
R=sys.argv[1]; os.makedirs(R,exist_ok=True); W='web/'; os.makedirs(W,exist_ok=True); UA={'User-Agent':'archive-check/1.0'}; now=lambda:dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def get(u,h={}):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={**UA,**h}),timeout=120).read()
        except Exception as e: err=e; time.sleep(8*(k+1))
    raise err
BLOCK=re.compile(r'heidelberg|\bhdap\b|lswscans|k(oe|ö|o)nigstuhl|bruce (telescope|plate|double|astrograph)|walz|wolf.{0,30}astrograph|landessternwarte|lsw\.plates',re.I); DATE=re.compile(r'wrong (date|time|day|year)|misdat|(one|a) day (early|late|off)|hours? (early|late|off)|correct(ed|ion)[^.]{0,60}(date|time)s?\b',re.I)
rows=[]; pages={}
for n,u in(('hunts_mis.txt','https://skydex.org/hunts.txt?id=misdated-historical-images'),('hunt.html','https://skydex.org/hunts/misdated-historical-images'),('llms.txt','https://skydex.org/llms.txt')): b=get(u); open(W+n,'wb').write(b); pages[n]=b.decode('utf8','replace'); rows.append([u,len(b),hashlib.sha256(b).hexdigest(),now()])
subs=re.findall(r'  - (https://skydex.org/\S+\.md) \| (.*)',pages['hunts_mis.txt']); hits=[]; print(now(),'hunt submissions',len(subs))
for u,t in subs:
    b=get(u); n=u.split('/')[-1]; open(W+n,'wb').write(b); s=b.decode('utf8','replace'); rows.append([u,len(b),hashlib.sha256(b).hexdigest(),now()]); m=[s[max(0,x.start()-80):x.end()+80].replace('\n',' ') for x in BLOCK.finditer(s)]; hits.append([n,len(m),m[:6]]); print(n,len(m),m[:3])
lines=[l for l in pages['llms.txt'].splitlines() if BLOCK.search(l)]; print('llms lines with the block',len(lines)); [print('  ',l[:260]) for l in lines]
G='skydex'; subprocess.run(['git','-C',G,'fetch','-q','--depth','1','origin','main'],check=True); head=subprocess.run(['git','-C',G,'log','-1','--format=%h %cI','FETCH_HEAD'],capture_output=True,text=True).stdout.strip()
o=subprocess.run(['git','-C',G,'grep','-I','-n','-i','-E','heidelberg|hdap|lswscans|k(oe|o|ö)nigstuhl|landessternwarte|walz reflector|bruce (double|astrograph)|HEI0[0-9]{2}[AB]?[0-9 ]','FETCH_HEAD','--','*.md','*.txt','*.csv','*.json','*.py'],capture_output=True).stdout.decode('utf8','replace').splitlines(); files=sorted({l.split(':')[1] for l in o}); near=[l for l in o if DATE.search(l)]; print('repository',head,'lines',len(o),'files',files[:40],'| with a date correction',len(near)); [print('  ',l[:300]) for l in near[:15]]
prs=[]
for pg in(1,2,3): prs+=json.loads(get(f'https://api.github.com/repos/macrogrants/skydex/pulls?state=all&sort=created&direction=desc&per_page=100&page={pg}'))
pr=[[p['number'],p['state'],p['created_at'],p['title']] for p in prs if BLOCK.search(p['title']+' '+(p['body'] or ''))]; op=[[p['number'],p['title']] for p in prs if p['state']=='open']; print('last',len(prs),'pull requests with the block',pr,'| open',op)
S=[]
def gh(kind,q):
    time.sleep(7); d=json.loads(subprocess.run(['gh','api','-X','GET','search/'+kind,'-f','q='+q,'-f','per_page=20'],capture_output=True).stdout.decode('utf8') or '{}'); r=[dict(id=(x.get('full_name') or (x.get('repository') or {}).get('full_name') or x.get('html_url')),title=(x.get('title') or x.get('path') or x.get('description') or '')[:140]) for x in d.get('items',[])]; S.append(dict(service='GitHub '+kind,query=q,at=now(),hits=d.get('total_count'),shown=r)); print('GH',kind,q,d.get('total_count'),[(x['id'],x['title'][:50]) for x in r[:6]])
for q in('HDAP heidelberg plates','heidelberg digitized astronomical plates','lswscans','misdated plates','blinddate'): gh('repositories',q)
for q in('"lswscans"','"HDAP" plates heidelberg','"lsw.plates"','"plattenkatalog"'): gh('code',q)
for q in('HDAP plates date','heidelberg plates wrong time','lswscans endTime'): gh('issues',q)
for q in('Heidelberg Digitized Astronomical Plates','HDAP plates time','Heidelberg plates wrong date','misdated photographic plates'):
    d=json.loads(get('https://zenodo.org/api/records?size=25&sort=bestmatch&q='+urllib.parse.quote(q)))['hits']; r=[dict(id=x['id'],title=x['metadata']['title'][:140],date=x['metadata'].get('publication_date')) for x in d['hits']]; S.append(dict(service='Zenodo records',query=q,at=now(),hits=d['total'],shown=r)); print('ZEN',q,d['total'],[(x['id'],x['title'][:60]) for x in r[:5]]); time.sleep(2)
for q in('"Heidelberg Digitized Astronomical Plates"','HDAP plates Heidelberg'):
    d=json.loads(get('https://api.datacite.org/dois?page%5Bsize%5D=25&sort=-created&query='+urllib.parse.quote(q))); r=[dict(id=x['id'],title=x['attributes']['titles'][0]['title'][:140],date=x['attributes']['created'][:10]) for x in d['data']]; S.append(dict(service='DataCite',query=q,at=now(),hits=d['meta']['total'],shown=r)); print('DC',q,d['meta']['total'],[(x['id'],x['title'][:60]) for x in r[:5]])
for q in('all:"Heidelberg" AND all:"photographic plates"','all:"HDAP" AND all:plates','all:"Bruce" AND all:"Heidelberg" AND all:plates'):
    t=get('https://export.arxiv.org/api/query?max_results=20&sortBy=submittedDate&sortOrder=descending&search_query='+urllib.parse.quote(q)).decode('utf8'); e=re.findall(r'<id>http://arxiv.org/abs/([^<]+)</id>.*?<title>(.*?)</title>',t,re.S); S.append(dict(service='arXiv',query=q,at=now(),hits=len(e),shown=[dict(id=a,title=' '.join(b.split())[:140]) for a,b in e])); print('ARX',q,[(a,' '.join(b.split())[:60]) for a,b in e[:6]]); time.sleep(4)
C=json.loads(get('https://api.github.com/repos/profjsb/blinddate/commits?per_page=1')); bl=C[0]['sha'][:7]; print('blinddate',bl,C[0]['commit']['committer']['date'])
BD='blinddate'; subprocess.run(['git','-C',BD,'fetch','-q'],check=True); g=subprocess.run(['git','-C',BD,'grep','-I','-n','-i','-E','heidelberg|hdap|lswscans|k(oe|o)nigstuhl|landessternwarte','origin/HEAD'],capture_output=True,text=True).stdout.splitlines(); print('blinddate lines that name the block',[x[:200] for x in g[:5]])
csv.writer(open(f'{R}/fetched_pages.csv','w',newline='',encoding='utf8'),lineterminator='\n').writerows([['address','bytes','sha256','fetched_utc']]+rows)
D=chr(0x2013)+chr(0x2014); clean=lambda x:re.sub('['+D+']','-',x) if isinstance(x,str) else [clean(y) for y in x] if isinstance(x,(list,tuple)) else {k:clean(v) for k,v in x.items()} if isinstance(x,dict) else x
json.dump(clean(S),open(f'{R}/searches.json','w',encoding='utf8',newline='\n'),indent=1,ensure_ascii=True)
json.dump(clean(dict(last_pass_utc=now(),hunt_submissions=[[u,t] for u,t in subs],mentions_of_the_block=hits,llms_lines=[l[:200] for l in lines],repository=head,repository_files_with_the_block=files,repository_lines_with_a_correction=[l[:240] for l in near],pull_requests_checked=len(prs),pull_requests_on_the_block=pr,open_pull_requests=op,blinddate_commit=bl,blinddate_lines=[x[:200] for x in g])),open(f'{R}/gate.json','w',encoding='utf8',newline='\n'),indent=1,ensure_ascii=True)
