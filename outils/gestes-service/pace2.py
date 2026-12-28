# After each contact the picture runs a little faster, so the racket finishes its way before the cut.
from pace import *
p=B+'rally.blood';s=open(p).read();k=paces(s);T=[a for a,_ in k]
def bis(f,a,b):
    fa=f(a)
    for _ in range(80):
        m=(a+b)/2
        if (f(m)>0)==(fa>0):a=m
        else:b=m
    return a
pre=[z for z in k if z[0]<=5.5]
A=lambda x:pre+[(5.555,.38),(5.6,.38),(5.625,.075),(x,.075),(5.86,.4646)]
x=bis(lambda x:world(A(x),5.86)-world(k,5.86),5.63,5.855)
m=[z for z in k if 6.6<=z[0]<=7.8335]
C=lambda c:A(x)+m+[(7.875,.38),(7.905,.38),(7.925,.06),(7.95,c),(9.15,c),(9.2,.3044),(9.5,.3044),(9.7,1.)]
c=bis(lambda c:world(C(c),9.2)-world(k,9.2),.005,.2);n=[(round(t,4),round(v,5)) for t,v in C(c)];print(x,c,len(n),len(k))
for W in(2.2,3.56,4.05,4.3,4.51,4.75,5.44):print(W,'%.4f %.4f'%(when(k,W),when(n,W)))
i=s.index('Pace { t: 0.000');j=s.index('}',s.rindex('Pace {'))+1;t=''
for q in range(0,len(n),4):t+=', '.join('Pace { t: %.4f, speed: %.5f }'%z for z in n[q:q+4])+'\n        '
s=(s[:i]+t.rstrip()+s[j:]).replace('PACES: u64 = %d'%len(k),'PACES: u64 = %d'%len(n)).replace('[Pace; %d]'%len(k),'[Pace; %d]'%len(n));open(p,'w').write(s)
