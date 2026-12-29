"""data/published_positions.txt: part letter, space, 80 column line. D = seen before the protocol, N = rest of the numbered file, U = unnumbered, C = comets"""
import sys
seen={l.rstrip('\r\n') for l in open('mpc/num_seen.txt',encoding='latin1')}; out=set(); have=set()
for f,p in(('mpc/num_seen.txt','D'),('mpc/num.txt','N'),('mpc/unn.txt','U'),('mpc/cmt.txt','C')):
    for l in open(f,encoding='latin1'):
        l=l.rstrip('\r\n')
        if l[77:80]!='024' or l[14] in 'RVSrvs' or l in have: continue
        try: float(l[23:32]); float(l[32:34]); float(l[45:47])
        except ValueError: continue
        have.add(l); out.add((l[15:32],l,p))
with open('b/data/published_positions.txt','w',newline='\n',encoding='ascii') as f:
    for t,l,p in sorted(out): f.write(p+' '+l+'\n')
print(len(out))
