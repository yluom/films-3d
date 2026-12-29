# rythme.py : solve the pace table of the match so that every contact keeps its film time. python3 perso/rythme.py
import re,sys
s=open('src/examples/flagship/balle_de_match/rally.blood').read()
b=s[s.index('priv fn paces()'):s.index('priv fn world')]
K=[(float(a),float(c)) for a,c in re.findall(r't: ([\d.]+), speed: ([\d.]+)',b)]
def W(k,t):
    w=0
    for (a,x),(c,y) in zip(k,k[1:]):
        h=c-a;d=min(max(t-a,0),h);w+=x*d+(y-x)*d*d/(2*h)
    return w+max(t-k[-1][0],0)
for t in(2.597,3.834,5.5,5.8,6.1,6.325,6.833,7.1,7.8334,8.15,8.95,9.63,10.2):print(t,round(W(K,t),4))
def solve(k,i,t,w):
    # keys numbered i take the same speed so that W(t)=w
    lo,hi=0,3
    for _ in range(60):
        m=(lo+hi)/2;q=[(a,m if j in i else x) for j,(a,x) in enumerate(k)]
        if W(q,t)<w:lo=m
        else:hi=m
    return q
if __name__=='__main__':
    wc=W(K,6.8334);wl=W(K,9.63);wj=W(K,10.2)
    n=[p for p in K if p[0]<=5.6]+[(5.79,.38),(5.83,.13),(6.07,.13),(6.12,-1),(6.62,-1)]+[p for p in K if 6.69<p[0]<7.91]+[(8.13,.38),(8.17,.034),(8.93,.034),(8.98,-2),(9.36,-2),(9.46,.10)]+[p for p in K if p[0]>9.6]
    n=solve(n,[j for j,p in enumerate(n) if p[1]==-1],6.8334,wc)
    n=solve(n,[j for j,p in enumerate(n) if p[1]==-2],9.63,wl)
    print('contacts',W(n,5.5)-W(K,5.5),W(n,6.8334)-wc,W(n,7.8334)-W(K,7.8334),W(n,9.63)-wl,W(n,10.2)-wj,len(n))
    print('ball at cuts',W(n,5.8),W(n,6.1),W(n,8.15),W(n,8.95))
    out='';
    for j in range(0,len(n),4):out+='        '+', '.join('Pace { t: %.4f, speed: %.5f }'%p for p in n[j:j+4])+'\n'
    print(out)
    if len(sys.argv)>1:
        nb=re.sub(r'\[\n.*?\n    \]','[\n'+out+'    ]',b,flags=re.S);nb=re.sub(r'\[Pace; \d+\]','[Pace; %d]'%len(n),nb)
        s=s.replace(b,nb);s=re.sub(r'PACES: u64 = \d+','PACES: u64 = %d'%len(n),s);open('src/examples/flagship/balle_de_match/rally.blood','w').write(s)
