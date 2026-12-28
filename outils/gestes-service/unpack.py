# unpack.py poses.blood outdir : the baked keys back to coefficient files
import re,sys
s=open(sys.argv[1]).read();O=sys.argv[2]
n=lambda c:c-35-(c>36)-(c>92)
for nm,fn in(('ONE','one'),('TWO','two'),('WAIT_ONE','w1'),('WAIT_TWO','w2')):
    g=lambda k:[float(x.replace('f32','')) for x in re.search(r'const %s_%s: \[f32; 45\] = \[(.*?)\]\n'%(nm,k),s).group(1).split(',')]
    lo,st=g('LO'),g('STEP');ks=re.findall(r'"(.*)"',re.search(r'const %s_KEYS: .*?= \[\n(.*?)\n\]\n'%nm,s,re.S).group(1))
    with open(O+'/%s.c'%fn,'w') as f:
        for k in ks:
            b=k.encode();assert len(b)==90;f.write(' '.join('%.9g'%(lo[i]+st[i]*(90*n(b[2*i])+n(b[2*i+1]))) for i in range(45))+'\n')
    print(fn,len(ks))
