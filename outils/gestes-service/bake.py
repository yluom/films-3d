# bake.py film_dir solutions_dir steps.json : writes the four tapes into poses.blood, only those that changed
import sys,re,json
F=sys.argv[1]+'/poses.blood';V=sys.argv[2];s=open(F).read()
AL=[chr(c) for c in range(35,127) if c not in(36,92)]
ST=json.load(open('plants.json'))
def tape(nm,fn):
    C=[list(map(float,l.split())) for l in open(fn)];n=45;lo=[float('%.5f'%(min(r[i] for r in C)-1e-5)) for i in range(n)]
    st=[max(float('%.8f'%((max(r[i] for r in C)-a)/8098+5e-9)),1e-7) for i,a in enumerate(lo)]
    row=lambda x,f:', '.join((f%v)+('f32' if i==0 else '') for i,v in enumerate(x))
    o='priv const %s_LO: [f32; %d] = [%s]\npriv const %s_STEP: [f32; %d] = [%s]\npriv const %s_KEYS: [str; %d] = [\n'%(nm,n,row(lo,'%.5f'),nm,n,row(st,'%.8f'),nm,len(C))
    for r in C:
        t=''
        for v,a,b in zip(r,lo,st):q=min(max(round((v-a)/b),0),8099);t+=AL[q//90]+AL[q%90]
        o+='    "'+t+'"\n'
    return o+']\n'
def steps(nm,pl):
    L=[p for p in pl if p[0]==1];R=[p for p in pl if p[0]==0];at=lambda P,t:[p for p in P if p[1]<=t+1e-6][-1]
    F=[(-1.,0.)]+sorted((a[2],b[1]) for P in(L,R) for a,b in zip(P,P[1:]))
    return 'priv const %s_STEPS: [[f32; 6]; %d] = ['%(nm,len(F))+', '.join('['+', '.join(('%.2f'%v)+('f32' if i==0 and k==0 else '') for i,v in enumerate((a,b,*at(L,b)[3:5],*at(R,b)[3:5])))+']' for k,(a,b) in enumerate(F))+']\n'
for nm,fn in(('ONE','one'),('TWO','two'),('WAIT_ONE','w1'),('WAIT_TWO','w2')):
    s=re.sub(r'priv const %s_LO:.*?\n\]\n'%nm,lambda m:tape(nm,V+'/%s.c'%fn),s,flags=re.S)
    if nm in ST:s=re.sub(r'priv const %s_STEPS:.*?\n'%nm,lambda m:steps(nm,ST[nm]),s)
open(F,'w').write(s)
