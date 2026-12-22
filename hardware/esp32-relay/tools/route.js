// Small two-layer maze router with rip-up and retry. Reads geom.json, writes tracks.json. Units: mm.
const fs=require('fs'),path=require('path');const D=JSON.parse(fs.readFileSync(path.join(__dirname,'geom.json')));
const G=0.1,NX=Math.round(D.W/G)+1,NY=Math.round(D.H/G)+1,N=NX*NY,CLR=0.2,EDGE=0.5,VIA=0.6,VDR=0.3;
const width=n=>n==='+5V'?0.8:n==='VBUS'?0.6:n==='+3V3'?0.8:/IR_K|LED\d/.test(n)?0.5:n==='GND'?0.4:0.2;
const nets=[...new Set(D.pads.map(p=>p.net).filter(n=>n&&!n.startsWith('unconnected-')))];
const id=Object.fromEntries(nets.map((n,i)=>[n,i+1]));
const inPoly=(P,x,y)=>{let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const[a,b]=P[i],[e,f]=P[j];if((b>y)!==(f>y)&&x<(e-a)*(y-b)/(f-b)+a)c=!c}return c};
const segD=(x,y,a,b,c,d)=>{const dx=c-a,dy=d-b,l=dx*dx+dy*dy;let t=l?((x-a)*dx+(y-b)*dy)/l:0;t=t<0?0:t>1?1:t;return Math.hypot(x-a-t*dx,y-b-t*dy)};
const polyD=(P,x,y)=>{if(inPoly(P,x,y))return 0;let m=1e9;for(let i=0,j=P.length-1;i<P.length;j=i++)m=Math.min(m,segD(x,y,...P[j],...P[i]));return m};
// distance from each cell to foreign pads, per layer: keep the two nearest different nets
const R=1.0;const near=[0,1].map(()=>({d1:new Float32Array(N).fill(9),n1:new Int16Array(N),d2:new Float32Array(N).fill(9)}));
const put=(L,c,d,n)=>{const q=near[L];if(d<q.d1[c]){if(q.n1[c]!==n)q.d2[c]=q.d1[c];q.d1[c]=d;q.n1[c]=n}else if(n!==q.n1[c]&&d<q.d2[c])q.d2[c]=d};
for(const p of D.pads){if(!p.poly.length)continue;const n=p.net&&id[p.net]?id[p.net]:-1;const xs=p.poly.map(q=>q[0]),ys=p.poly.map(q=>q[1]);
 const pre=p.npth?0.1:0;for(let j=Math.max(0,Math.floor((Math.min(...ys)-R)/G));j<=Math.min(NY-1,Math.ceil((Math.max(...ys)+R)/G));j++)for(let i=Math.max(0,Math.floor((Math.min(...xs)-R)/G));i<=Math.min(NX-1,Math.ceil((Math.max(...xs)+R)/G));i++){const d=polyD(p.poly,i*G,j*G)-pre;if(d<R)put(p.layer,j*NX+i,d,n)}}
const free=(L,c,n,h)=>{const q=near[L];const d=q.n1[c]===n?q.d2[c]:q.d1[c];return d>=h+CLR-1e-6};
const edge=(c,h)=>{const x=(c%NX)*G,y=((c/NX)|0)*G;if(x<EDGE+h||y<EDGE+h||x>D.W-EDGE-h||y>D.H-EDGE-h)return false;for(const[a,b]of[[4,4],[D.W-4,4],[4,D.H-4],[D.W-4,D.H-4]])if(Math.hypot(x-a,y-b)<3.4+h)return false;
 for(const k of D.keep)if(x>k[0]-h&&x<k[2]+h&&y>k[1]-h&&y<k[3]+h)return false;return true};
const routes={};// net -> [{L,pts}|{via:[x,y]}]
// occupancy from routed tracks: list per cell of net ids within reach is costly, so stamp distance fields per net on demand
const stampRoute=(items,fn)=>{for(const t of items){if(t.via){const[x,y]=t.via,r=VIA/2+R;for(let j=Math.max(0,Math.floor((y-r)/G));j<=Math.min(NY-1,Math.ceil((y+r)/G));j++)for(let i=Math.max(0,Math.floor((x-r)/G));i<=Math.min(NX-1,Math.ceil((x+r)/G));i++){const d=Math.hypot(i*G-x,j*G-y)-VIA/2;if(d<R){fn(0,j*NX+i,d);fn(1,j*NX+i,d)}}}
 else for(let k=1;k<t.pts.length;k++){const[a,b]=t.pts[k-1],[c,d]=t.pts[k],h=t.w/2,r=h+R;for(let j=Math.max(0,Math.floor((Math.min(b,d)-r)/G));j<=Math.min(NY-1,Math.ceil((Math.max(b,d)+r)/G));j++)for(let i=Math.max(0,Math.floor((Math.min(a,c)-r)/G));i<=Math.min(NX-1,Math.ceil((Math.max(a,c)+r)/G));i++){const e=segD(i*G,j*G,a,b,c,d)-h;if(e<R)fn(t.L,j*NX+i,e)}}}};
let td,tn;const rebuild=()=>{td=[0,1].map(()=>new Float32Array(N).fill(9));tn=[0,1].map(()=>new Int16Array(N));for(const n in routes)stampRoute(routes[n],(L,c,d)=>{if(d<td[L][c]){td[L][c]=d;tn[L][c]=id[n]}})};
const hist=[new Float32Array(N),new Float32Array(N)];
// binary heap
class H{constructor(){this.k=[];this.v=[]}push(k,v){const K=this.k,V=this.v;let i=K.length;K.push(k);V.push(v);while(i){const p=(i-1)>>1;if(K[p]<=k)break;K[i]=K[p];V[i]=V[p];i=p}K[i]=k;V[i]=v}pop(){const K=this.k,V=this.v,r=V[0],k=K.pop(),v=V.pop(),n=K.length;if(n){let i=0;for(;;){let c=2*i+1;if(c>=n)break;if(c+1<n&&K[c+1]<K[c])c++;if(K[c]>=k)break;K[i]=K[c];V[i]=V[c];i=c}K[i]=k;V[i]=v}return r}get n(){return this.k.length}}
const dirs=[[1,0,1],[-1,0,1],[0,1,1],[0,-1,1],[1,1,1.414],[1,-1,1.414],[-1,1,1.414],[-1,-1,1.414]];
function search(net,srcs,goal,hard,w){// srcs: [state], goal: Uint8Array over states
 const n=id[net],h=w/2,vh=Math.max(VIA/2,w/2);// a wide track must also fit where it lands
 const dist=new Float32Array(2*N).fill(1e9),prev=new Int32Array(2*N).fill(-1);const q=new H();let pen=hard?1e9:25;
 for(const s of srcs){const L=s>=N?1:0,c=s-L*N;if(!free(L,c,n,h))continue;let k=0;if(tn[L][c]!==n&&td[L][c]<h+CLR-1e-6){if(hard)continue;k=pen}dist[s]=k;q.push(k,s)}
 const done=new Uint8Array(2*N);
 while(q.n){const s=q.pop();if(done[s])continue;done[s]=1;if(goal[s])return{end:s,prev};const L=s>=N?1:0,c=s-L*N,x=c%NX,y=(c/NX)|0,d0=dist[s];
  for(const[dx,dy,l]of dirs){const X=x+dx,Y=y+dy;if(X<0||Y<0||X>=NX||Y>=NY)continue;const c2=Y*NX+X,s2=L*N+c2;if(done[s2])continue;if(!free(L,c2,n,h)||!edge(c2,h))continue;
   let k=l*(L?1.6:1)+hist[L][c2];if(tn[L][c2]!==n&&td[L][c2]<h+CLR-1e-6){if(hard)continue;k+=pen}
   if(d0+k<dist[s2]){dist[s2]=d0+k;prev[s2]=s;q.push(d0+k,s2)}}
  if(net!=='x'){const s2=(1-L)*N+c;if(!done[s2]&&free(0,c,n,vh)&&free(1,c,n,vh)&&edge(c,vh)&&viaOK(c,n)){let k=14+hist[0][c]+hist[1][c];const bad=(tn[0][c]!==n&&td[0][c]<vh+CLR-1e-6)||(tn[1][c]!==n&&td[1][c]<vh+CLR-1e-6);if(bad){if(hard)continue;k+=pen*3}
   if(d0+k<dist[s2]){dist[s2]=d0+k;prev[s2]=s;q.push(d0+k,s2)}}}}
 return null}
// keep vias off surface pads, own net included, so solder is not wicked away
const smd=new Uint8Array(N);for(const p of D.pads){if(p.thru||!p.poly.length)continue;const xs=p.poly.map(q=>q[0]),ys=p.poly.map(q=>q[1]);for(let j=Math.max(0,Math.floor((Math.min(...ys)-.4)/G));j<=Math.min(NY-1,(Math.max(...ys)+.4)/G);j++)for(let i=Math.max(0,Math.floor((Math.min(...xs)-.4)/G));i<=Math.min(NX-1,(Math.max(...xs)+.4)/G);i++)if(polyD(p.poly,i*G,j*G)<VDR/2+0.12)smd[j*NX+i]=1}
const thr=D.pads.filter(p=>p.thru&&p.layer===0);const viaOK=c=>{if(smd[c])return false;const x=(c%NX)*G,y=((c/NX)|0)*G;for(const p of thr)if(Math.hypot(p.x-x,p.y-y)<1.1)return false;return true};
const cellsIn=p=>{const r=[],xs=p.poly.map(q=>q[0]),ys=p.poly.map(q=>q[1]);for(let j=Math.max(0,Math.ceil(Math.min(...ys)/G));j<=Math.min(NY-1,Math.max(...ys)/G);j++)for(let i=Math.max(0,Math.ceil(Math.min(...xs)/G));i<=Math.min(NX-1,Math.max(...xs)/G);i++)if(inPoly(p.poly,i*G,j*G)&&Math.hypot(i*G-p.x,j*G-p.y)<0.75)r.push(p.layer*N+j*NX+i);return r};
const groups=net=>{const m=new Map();for(const p of D.pads)if(p.net===net&&p.poly.length){const k=p.thru?`${p.ref}|${p.x}|${p.y}`:`${p.ref}|${p.num}|${p.x}|${p.y}|${p.layer}`;(m.get(k)||m.set(k,[]).get(k)).push(p)}return[...m.values()]};
function routeNet(net,hard){const g=groups(net),items=[];const n=id[net];
 if(net==='GND'){// each surface ground pad gets its own short stub to a via into the back ground plane
  for(const ps of g){if(ps[0].thru||ps[0].ref==='U4'&&ps[0].num==='39')continue;const goal=new Uint8Array(2*N);const src=ps.flatMap(cellsIn);const p=ps[0];const R2=60,cx=Math.round(p.x/G),cy=Math.round(p.y/G);for(let j=Math.max(0,cy-R2);j<=Math.min(NY-1,cy+R2);j++)for(let i=Math.max(0,cx-R2);i<=Math.min(NX-1,cx+R2);i++)goal[N+j*NX+i]=1;
   const w=Math.min(0.4,padMin(p)*0.8);const r=search(net,src,goal,hard,w);if(!r)return{fail:p.ref+'.'+p.num};items.push(...trace(r,w,ps));}
  return{items}}
 const conn=new Set();let comp=new Set(g[0].flatMap(cellsIn));const left=new Set(g.slice(1));
 while(left.size){const goal=new Uint8Array(2*N),own=new Map();for(const ps of left)for(const c of ps.flatMap(cellsIn)){goal[c]=1;own.set(c,ps)}
  let r=null,w;for(const f of[1,0.7,0.5,0.35]){w=Math.max(0.2,width(net)*f);r=search(net,[...comp],goal,hard,w);if(r||w<=0.2)break}
  if(!r)return{fail:[...left].map(p=>p[0].ref+'.'+p[0].num).join(',')};const ps=own.get(r.end);left.delete(ps);const t=trace(r,w,ps);items.push(...t);for(const c of r.path)comp.add(c);for(const c of ps.flatMap(cellsIn))comp.add(c)}
 return{items}}
const padMin=p=>{const xs=p.poly.map(q=>q[0]),ys=p.poly.map(q=>q[1]);return Math.min(Math.max(...xs)-Math.min(...xs),Math.max(...ys)-Math.min(...ys))};
function trace(r,w){const path=[];for(let s=r.end;s>=0;s=r.prev[s])path.push(s);path.reverse();r.path=path;const out=[];let cur=null,pd=null;const P=s=>{const c=s%N;return[+((c%NX)*G).toFixed(3),+(((c/NX)|0)*G).toFixed(3)]};
 for(let i=0;i<path.length;i++){const s=path[i],L=s>=N?1:0;if(!cur||cur.L!==L){if(cur){if(cur.pts.length>1)out.push(cur);out.push({via:P(s)})}cur={L,w,pts:[P(s)]};pd=null;continue}
  const a=cur.pts[cur.pts.length-1],b=P(s),d=(s%N)-(path[i-1]%N);if(d===pd)cur.pts[cur.pts.length-1]=b;else cur.pts.push(b);pd=d}
 if(cur&&cur.pts.length>1)out.push(cur);return out}
const len=n=>{const g=groups(n);const xs=g.map(p=>p[0].x),ys=g.map(p=>p[0].y);return Math.max(...xs)-Math.min(...xs)+Math.max(...ys)-Math.min(...ys)};
let queue=nets.filter(n=>groups(n).length>1).sort((a,b)=>{const k=n=>n.startsWith('/USB_D')?-100:n==='GND'?-90:n==='VBUS'?-80:/LED|IR_K/.test(n)?-70+len(n)/100:n==='+5V'?-60:n==='+3V3'?-55:len(n);return k(a)-k(b)});
rebuild();const t0=Date.now();let it=0;const fails={};
while(queue.length&&it<400&&Date.now()-t0<100000){it++;const net=queue.shift();delete routes[net];rebuild();let r=routeNet(net,true);if(r.fail){r=routeNet(net,false);if(r.fail){console.log('IMPOSSIBLE',net,r.fail);fails[net]=r.fail;continue}
  routes[net]=r.items;const hit=new Set();const self=id[net];
  // find tracks now too close and rip them up
  const mine=[0,1].map(()=>new Float32Array(N).fill(9));stampRoute(r.items,(L,c,d)=>{if(d<mine[L][c])mine[L][c]=d});
  for(const o in routes){if(o===net)continue;let bad=false;for(const t of routes[o]){if(bad)break;const chk=(L,x,y,h)=>{const c=Math.round(y/G)*NX+Math.round(x/G);if(mine[L][c]<h+CLR-1e-3){bad=true;hist[L][c]+=2}};if(t.via){chk(0,...t.via,VIA/2);chk(1,...t.via,VIA/2)}else for(let k=1;k<t.pts.length;k++){const[a,b]=t.pts[k-1],[c,d]=t.pts[k],m=Math.max(1,Math.round(Math.max(Math.abs(c-a),Math.abs(d-b))/G));for(let q=0;q<=m;q++)chk(t.L,a+(c-a)*q/m,b+(d-b)*q/m,t.w/2)}}if(bad)hit.add(o)}
  for(const o of hit){delete routes[o];queue.push(o)}}
 else routes[net]=r.items}
console.log('rounds',it,'time',((Date.now()-t0)/1000).toFixed(1)+'s','left',queue,'failed',fails);
const all=Object.entries(routes).flatMap(([net,ts])=>ts.map(t=>({net,...t})));console.log('tracks',all.filter(t=>!t.via).length,'vias',all.filter(t=>t.via).length);
fs.writeFileSync(path.join(__dirname,'tracks.json'),JSON.stringify(all));
