"""Three plates of 15 October 1963, with the programs of the fifth part. usage: run7.py (in run5)"""
import sys,json; sys.path.insert(0,'filt'); import bands as B
A=[dict(plate=n,file=f'part1/Bruceplatten/FITS/{n}.fits',group='Bruce plates of 15 October 1963',rank=i,wanted=3,predicted_band=b) for i,(n,b) in enumerate((('B9527b','R'),('B9528a','B'),('B9530a','B')))]
B.SCALE=lambda n:3.; B.PART=lambda n:(.40,.60)
s=open('filt/run5.py').read().replace("A=json.load(open('image/sample5.json'))","A=A"); exec(compile(s,'run5.py','exec'))
