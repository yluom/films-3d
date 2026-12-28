// Builds the five new sounds out of recordings already in assets/club/son: tape speed, filters, flanging, reversal.
const {spawnSync}=require('child_process'),fs=require('fs');const S=48000,D=process.argv[2]+'/',O=process.argv[3]+'/';
const load=n=>{const b=spawnSync('ffmpeg',['-v','error','-i',D+n+'.wav','-ac','2','-ar','48000','-f','f32le','-'],{maxBuffer:1e9}).stdout;const f=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));return [0,1].map(c=>Float64Array.from({length:f.length/2},(_,i)=>f[2*i+c]))};
const T={};for(const n of ['taiko','metal','disjoncteur','souffle-fort','souffle-long','passe','tonnerre','boum','cymbale','ballast'])T[n]=load(n);
const lerp=(k,t)=>{if(t<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(t<k[i][0]){let u=(t-k[i-1][0])/(k[i][0]-k[i-1][0]);u=u*u*(3-2*u);return k[i-1][1]+(k[i][1]-k[i-1][1])*u}return k[k.length-1][1]};
const K=k=>typeof k==='number'?()=>k:t=>lerp(k,t);
// play: recording n from `skip`, `long` s; speed, lp, hp (Hz), gain, pan are numbers or [time,value] curves; rev plays it backwards; jet = flanger delay in ms
const play=(out,at,n,o)=>{const src=T[n],len=src[0].length,N=Math.round(o.long*S),sp=K(o.speed??1),lp=K(o.lp??15000),hp=K(o.hp??25),g=K(o.gain??1),pn=K(o.pan??0),jt=o.jet?K(o.jet):null;
 const st=[0,1].map(()=>[0,0,0,0,0,0]),mem=[0,1].map(()=>new Float64Array(2048));let p=(o.skip??0)*S;
 for(let i=0;i<N;i++){const t=i/S,q=o.rev?((o.skip??0)+o.span)*S-(p-(o.skip??0)*S):p,k=Math.floor(q),f=q-k;p+=sp(t);if(k<0||k+1>=len)continue;
  const up=Math.min(t/(o.up??.004),1),dn=Math.min((o.long-t)/(o.down??.05),1),e=g(t)*(.5-.5*Math.cos(Math.PI*up))*(.5-.5*Math.cos(Math.PI*dn)),a=1-Math.exp(-2*Math.PI*lp(t)/S),b=1-Math.exp(-2*Math.PI*hp(t)/S),pan=pn(t);
  for(let c=0;c<2;c++){let x=src[c][k]*(1-f)+src[c][k+1]*f;const s=st[c];s[0]+=a*(x-s[0]);s[1]+=a*(s[0]-s[1]);s[2]+=a*(s[1]-s[2]);x=s[2];s[3]+=b*(x-s[3]);x-=s[3];s[4]+=b*(x-s[4]);x-=s[4];
   if(jt){const d=Math.max(1,jt(t)*(c?1.12:1)*48),m=mem[c],z=i-d,zi=Math.floor(z),zf=z-zi,y=zi<0?0:m[zi&2047]*(1-zf)+m[(zi+1)&2047]*zf;const w=x+.45*y;m[i&2047]=w;x=.62*(x+.9*y)}
   const j=Math.round(at*S)+i;if(j<out[c].length)out[c][j]+=e*x*Math.sqrt(Math.min(1,c?1+pan:1-pan))}}};
const make=(n,long,peak,f)=>{const o=[new Float64Array(long*S),new Float64Array(long*S)];f(o);save(n,o,peak)};
const save=(n,o,peak)=>{const N=o[0].length;for(const c of o)for(let i=0;i<240;i++)c[N-1-i]*=i/240;let m=0;for(const c of o)for(const v of c)m=Math.max(m,Math.abs(v));const d=Buffer.alloc(44+N*4);d.write('RIFF',0);d.writeUInt32LE(36+N*4,4);d.write('WAVEfmt ',8);d.writeUInt32LE(16,16);d.writeUInt16LE(1,20);d.writeUInt16LE(2,22);d.writeUInt32LE(S,24);d.writeUInt32LE(S*4,28);d.writeUInt16LE(4,32);d.writeUInt16LE(16,34);d.write('data',36);d.writeUInt32LE(N*4,40);for(let i=0;i<N;i++)for(let c=0;c<2;c++)d.writeInt16LE(Math.round(o[c][i]/m*peak*32767),44+4*i+2*c);fs.writeFileSync(O+n+'.wav',d)};
// the contactor of a hall: four takes, one per second
{const all=[new Float64Array(4*S),new Float64Array(4*S)];for(let i=0;i<4;i++){const o=[new Float64Array(S),new Float64Array(S)];
 play(o,0,'taiko',{skip:.5*(i%3),long:.62,speed:[[0,.66],[.25,.5+.02*i]],lp:[[0,1500],[.08,420],[.5,260]],hp:38,gain:1,up:.004,down:.4});
 play(o,.002,'disjoncteur',{skip:.5*i,long:.30,speed:.50+.03*(i%2),lp:2800,hp:90,gain:[.9,1.3,.7,1][i],up:.003,down:.16});
 play(o,.004,'metal',{long:.95,speed:.42+.03*i,lp:[[0,1300],[.5,500]],hp:90,gain:.55,up:.005,down:.7});
 let m=0;for(const c of o)for(const v of c)m=Math.max(m,Math.abs(v));for(let c=0;c<2;c++)for(let k=0;k<S;k++)all[c][i*S+k]=o[c][k]/m*(k>S-960?(S-k)/960:1)}save('contacteur',all,.8)}
// the lamps' hum without its hiss
make('ronflement',T.ballast[0].length/S,.8,o=>play(o,0,'ballast',{long:T.ballast[0].length/S,lp:900,hp:45,up:.02,down:.02}));
// in: air drawn backwards into the racket
make('aspiration',.46,.8,o=>{play(o,0,'souffle-fort',{rev:1,skip:.05,span:1.0,long:.46,speed:[[0,1.2],[.46,2.6]],hp:[[0,150],[.46,700]],gain:[[0,.15],[.3,.5],[.45,1.2]],jet:[[0,5],[.46,.5]],up:.12,down:.010});
 play(o,0,'cymbale',{skip:2.55,long:.46,speed:1.05,lp:9000,gain:[[0,.1],[.46,.7]],up:.1,down:.010})});
// out: the ball leaves like a jet, and the tape slows down with the picture
make('jet',1.3,.85,o=>{play(o,0,'souffle-fort',{skip:.12,long:1.0,speed:[[0,2.7],[.12,2.3],[.55,.55],[1,.32]],hp:140,gain:[[0,.9],[.12,1.2],[1,.35]],jet:[[0,.35],[.25,1.2],[1,7]],pan:[[0,-.6],[.5,.3],[1,.1]],up:.012,down:.5});
 play(o,.01,'souffle-long',{skip:.5,long:1.25,speed:[[0,2.2],[.6,.6],[1.2,.4]],lp:[[0,9000],[.6,2200],[1.2,700]],hp:90,gain:.8,jet:[[0,.5],[1.2,9]],pan:[[0,-.5],[.6,.4]],up:.03,down:.8});
 play(o,0,'tonnerre',{skip:.2,long:.9,speed:[[0,2],[.5,.7]],lp:[[0,1800],[.6,250]],hp:45,gain:.55,up:.008,down:.6})});
// the tape catches up again, faster and faster, and stops just short of the table
make('turbo',.50,.85,o=>{play(o,0,'souffle-long',{skip:.35,long:.49,speed:[[0,.4],[.2,.9],[.49,3.4]],lp:[[0,900],[.49,14000]],hp:[[0,80],[.49,500]],gain:[[0,.3],[.25,.7],[.47,1.5]],jet:[[0,8],[.49,.35]],pan:[[0,-.4],[.49,.55]],up:.08,down:.012});
 play(o,.10,'passe',{skip:.2,long:.39,speed:[[0,.7],[.39,1.7]],hp:200,gain:[[0,.3],[.39,1.1]],pan:[[0,-.2],[.39,.6]],up:.06,down:.012});
 play(o,0,'tonnerre',{skip:1.4,long:.49,speed:[[0,.5],[.49,2]],lp:[[0,200],[.49,1500]],hp:45,gain:.5,up:.1,down:.012})});
// the bounce: a wave that opens from the table, and the ball thrown on, up and away
make('relance',1.5,.85,o=>{play(o,0,'boum',{long:.8,speed:[[0,1.7],[.3,.8]],lp:[[0,9000],[.12,1500],[.6,300]],hp:38,gain:1,up:.001,down:.6});
 play(o,.012,'tonnerre',{skip:.1,long:1.1,speed:[[0,1.6],[.5,.6]],lp:[[0,5000],[.15,2200],[1,200]],hp:45,gain:[[0,.9],[1,.25]],jet:[[0,.4],[1,10]],up:.004,down:.8});
 play(o,.045,'souffle-fort',{skip:.1,long:1.1,speed:[[0,1.1],[.16,3.0],[.3,2.7],[1.0,1.2]],hp:[[0,200],[.2,650]],gain:[[0,.7],[.16,1.6],[1,.3]],jet:[[0,3],[.16,.35],[1,5]],pan:[[0,.3],[.5,.95]],up:.02,down:.7});
 play(o,.05,'passe',{skip:.45,long:.6,speed:[[0,1],[.2,2],[.6,1.1]],hp:300,gain:.7,pan:[[0,.5],[.5,.95]],up:.02,down:.4})});
