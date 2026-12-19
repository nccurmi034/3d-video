import {THREE,std,neon,box,canvasTex,glowTex,city,rng,clamp,lerp,sstep,mergeGeometries,windowTex} from './lib.js';
import {sky,track,catenary,viaduct,tunnelPortal,person,animPerson,signTex,ZT} from './world.js';
const GL=glowTex();
function tower101(g,x,z,sc=1){
  const t=new THREE.Group();const m=new THREE.MeshStandardMaterial({color:0x103a40,roughness:.35,metalness:.6,emissive:0x2fe0d0,emissiveIntensity:.55});
  const band=neon(0x5dfff0,2.6);let y=0;
  box(t,90,18,90,std(0x16202a,.5,.4),0,9,0);y=18;
  for(let i=0;i<8;i++){const hh=42;const w0=36+i*.8,w1=w0+7;const c=new THREE.Mesh(new THREE.CylinderGeometry(w1/2,w0/2,hh,4,1),m);c.rotation.y=Math.PI/4;c.position.y=y+hh/2;t.add(c);box(t,w1*.78,1.0,w1*.78,band,0,y+hh,0);y+=hh}
  const top=new THREE.Mesh(new THREE.CylinderGeometry(11,17,40,4,1),m);top.rotation.y=Math.PI/4;top.position.y=y+20;t.add(top);y+=40;
  box(t,3,70,3,std(0x889,.3,.8),0,y+35,0);box(t,.8,40,.8,neon(0xff3040,3),0,y+90,0);
  t.position.set(x,-70,z);t.scale.setScalar(sc);g.add(t);return t;
}
function ridge(g,{x=0,z=-1200,w=4000,h=220,col=0x1a2030,seed=1,y=-70,emis=0}){
  const R=rng(seed);const n=160;const pos=[],idx=[];const ph=[R()*9,R()*9,R()*9];
  for(let i=0;i<=n;i++){const u=i/n,xx=x-w/2+u*w;const hh=h*(.35+.65*Math.abs(Math.sin(u*7+ph[0])*.5+Math.sin(u*17+ph[1])*.3+Math.sin(u*41+ph[2])*.2));pos.push(xx,y,z,xx,y+hh,z)}
  for(let i=0;i<n;i++){const a=i*2;idx.push(a,a+2,a+1,a+1,a+2,a+3)}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));geo.setIndex(idx);
  const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:col,side:THREE.DoubleSide,fog:true}));g.add(m);return m;
}
function forest(g,R,{x0,x1,z0,z1,n,y=-.5,sc=[.8,1.6],col=0x14301f,emis=0x06180c}){
  const geo=mergeGeometries([new THREE.ConeGeometry(2.2,6,7).translate(0,6,0),new THREE.ConeGeometry(1.8,5,7).translate(0,9.5,0),new THREE.CylinderGeometry(.3,.3,3,5).translate(0,1.5,0)]);
  const im=new THREE.InstancedMesh(geo,new THREE.MeshStandardMaterial({color:col,roughness:.9,emissive:emis,emissiveIntensity:1}),n);const m4=new THREE.Matrix4(),q=new THREE.Quaternion(),s=new THREE.Vector3(),p=new THREE.Vector3();
  for(let i=0;i<n;i++){const k=sc[0]+R()*(sc[1]-sc[0]);p.set(x0+R()*(x1-x0),y,z0+R()*(z1-z0));s.set(k,k*(.9+R()*.6),k);m4.compose(p,q,s);im.setMatrixAt(i,m4)}g.add(im);return im;
}
function lights(g,spec){for(const l of spec){const o=new THREE.PointLight(l.c,l.k*.012,l.d||120,1.6);o.position.set(...l.p);g.add(o)}}
function platform(g,x0,x1,{y=.0,z0=-3.7,z1=-16,neonA=0x40e8ff,neonB=0xff3aa8,canopy=true,name=['台北','TAIPEI'],R,onLights=0}){
  const L=x1-x0,cx=(x0+x1)/2;const pf=std(0x2c2f40,.45,.3);
  box(g,L,1.2,z0-z1,pf,cx,y+.5,(z0+z1)/2);
  box(g,L,.04,.55,std(0xf2b705,.6),cx,y+1.12,z0-.4);                       // tactile
  box(g,L,.06,.12,neon(0xffb347,4),cx,y+1.14,z0+.05);                      // edge glow
  const res={};
  if(canopy){
    const roof=std(0x1b1d2a,.5,.5);box(g,L,.7,16,roof,cx,y+9.2,(z0+z1)/2-1);
    for(const [zz,c] of[[z0-1,neonB],[(z0+z1)/2,neonA],[z1+1,neonB]])box(g,L,.12,.35,neon(c,4),cx,y+8.78,zz);
    const nc=Math.floor(L/20);for(let i=0;i<=nc;i++){box(g,.8,9,.8,std(0x23263a,.5,.5),x0+i*20,y+4.6,z1+.8);box(g,.12,8.4,.12,neon(neonA,2.5),x0+i*20,y+4.6,z1+1.3)}
    // signage
    for(const sx of[.22,.5,.78]){const sg=new THREE.Mesh(new THREE.PlaneGeometry(10,2.5),new THREE.MeshBasicMaterial({map:signTex(name[0],name[1]),toneMapped:false}));sg.position.set(x0+L*sx,y+6.4,z0-1.2);sg.rotation.y=Math.PI;g.add(sg);
      const sg2=sg.clone();sg2.rotation.y=0;sg2.position.z=z0-1.25;g.add(sg2)}
    // light panels on the underside
    const pan=new THREE.InstancedMesh(new THREE.BoxGeometry(5,.06,1.2),neon(0xfff0d8,2.2),Math.floor(L/14));const m4=new THREE.Matrix4();for(let i=0;i<Math.floor(L/14);i++){m4.makeTranslation(x0+7+i*14,y+8.8,(z0+z1)/2-1);pan.setMatrixAt(i,m4)}g.add(pan);res.panels=pan;
  }
  // benches & vending
  const bm=std(0x20222e,.6,.4);for(let i=0;i<10;i++){const bx=x0+25+i*(L-50)/9;box(g,2.4,.1,.6,bm,bx,y+1.65,z1+3.2);box(g,2.4,.5,.08,bm,bx,y+2.0,z1+2.9);box(g,2.4,.03,.03,neon(i%2?neonA:neonB,3),bx,y+1.55,z1+3.52)}
  for(let i=0;i<5;i++){const vx=x0+40+i*(L-80)/4;box(g,1.1,2.1,.9,std(0x15151d,.5,.5),vx,y+2.1,z1+.5);box(g,.9,1.4,.04,neon(i%2?neonA:neonB,2.6),vx,y+2.3,z1+1.0)}
  // people
  const people=[];const cols=[0xff8a4a,0x39d0ff,0xff49a8,0xc6d4ff,0x9bff8a,0xffd34a];
  for(let i=0;i<34;i++){const p=person(R,cols[(R()*cols.length)|0]);p.position.set(x0+25+R()*(L-50),y+1.12,z0-3.2-R()*8.5);p.rotation.y=R()*6.28;p.userData.y0=y+1.12;p.userData.vx=R()<.4?(R()-.5)*1.6:0;p.userData.ph=R()*6;if(p.userData.vx)p.rotation.y=p.userData.vx>0?Math.PI/2:-Math.PI/2;g.add(p);people.push(p)}
  res.people=people;return res;
}
function mkScene(sc){const g=new THREE.Group();g.visible=false;sc.g=g;return sc}
// =================== S1 ===================
export function S1(renderer){
  const R=rng(11);const g=new THREE.Group();
  const sk=sky({hor:0x6a3a7a,mid:0x25254f,zen:0x05081a,cloud:0x39406a,cov:.62,sun:[.3,.2,-1],sunK:0,stars:.0});g.add(sk);
  const ct=city(R,420,[-500,1700,-700,700,-72],[50,210],['#3be8ff','#ff3da8','#ffb347','#9b7bff','#e8f6ff'],3,(x,z)=>Math.abs(z-4.6)<34&&true);g.add(ct);
  const ct2=city(R,180,[-400,1600,-1500,-300,-72],[80,320],['#3be8ff','#ff3da8','#ffb347'],4,null,[20,46]);g.add(ct2);
  tower101(g,420,-520,1.0);
  viaduct(g,-420,1500,{y:0,ground:-72,w:36});track(g,-420,1500,{y:0});catenary(g,-420,1500);
  const st=platform(g,20,300,{R,name:['台北','TAIPEI']});
  // below-street neon spill
  g.add(new THREE.AmbientLight(0x5a4a9a,.5));
  lights(g,[{c:0xff3da8,k:5000,p:[150,12,-12],d:220},{c:0x39d0ff,k:5000,p:[260,12,-9],d:220},{c:0xff9a4a,k:3000,p:[60,8,-8],d:150}]);
  const sc={g,sky:sk,fog:{c:0x2a2250,d:.0011},exp:.95,rig:{key:[0x9bb4ff,1.4],fill:[0xff4ab0,.35],rim:[0x39d8ff,.9]},people:st.people,rainOn:1,trainX:t=>262+5.5*t*t,speed:t=>Math.min(66,11*t),doors:t=>t<1?1:t<1.6?1-(t-1)/.6:0,portal:null};
  return sc;
}
// =================== S2 ===================
export function S2(renderer){
  const R=rng(21);const g=new THREE.Group();
  const sk=sky({hor:0x315a8a,mid:0x172a56,zen:0x050a1e,cloud:0x3a4a78,cov:.75,sun:[0,.1,-1],sunK:0});g.add(sk);
  g.add(city(R,520,[-500,1800,-800,800,-72],[40,240],['#3be8ff','#ff3da8','#ffb347','#e8f6ff'],5,(x,z)=>Math.abs(z-4.6)<34));
  g.add(city(R,200,[-300,1800,-1600,-300,-72],[90,360],['#3be8ff','#ff3da8','#9b7bff'],6,null,[24,50]));
  tower101(g,700,-330,1.35);
  viaduct(g,-420,1600,{y:0,ground:-72,w:36,neonA:0x40e8ff,neonB:0xff3aa8});track(g,-420,1600);catenary(g,-420,1600);
  tunnelPortal(g,0,1,{col:0x2a3044,hillH:30});
  g.add(new THREE.AmbientLight(0x4a5a9a,.6));
  lights(g,[{c:0x39d0ff,k:6000,p:[120,10,-8],d:260},{c:0xff3da8,k:6000,p:[300,10,16],d:260}]);
  return {g,sky:sk,fog:{c:0x1a2448,d:.0009},exp:.95,rig:{key:[0x9bb4ff,1.4],fill:[0xff4ab0,.35],rim:[0x39d8ff,.9]},rainOn:1,trainX:t=>-12+66*t,speed:t=>66,doors:t=>0,flash:true};
}
// =================== S3 ===================
export function S3(renderer){
  const R=rng(31);const g=new THREE.Group();
  const sk=sky({hor:0xc0654a,mid:0x5a3a66,zen:0x0c1230,cloud:0x6a4560,cov:.6,sun:[.5,.04,-1],sunCol:0xff9a5a,sunK:.8});g.add(sk);
  const gm=std(0x1a3326,.95,0,{emissive:0x0a1a10});box(g,3200,2,1400,gm,700,-1.6,-300);
  const hill=std(0x101f19,.95);
  for(const [x,z,w,h] of[[900,-380,1400,90],[400,260,900,50]])ridge(g,{x,z:z,w,h,col:0x14281f,seed:x+3,y:-2});
  ridge(g,{x:600,z:-700,w:4200,h:420,col:0x23283f,seed:3,y:-4});ridge(g,{x:700,z:-1300,w:5000,h:560,col:0x3a3350,seed:5,y:-4});ridge(g,{x:700,z:-2100,w:6000,h:640,col:0x5a4560,seed:8,y:-4});
  forest(g,R,{x0:-200,x1:1500,z0:-130,z1:-30,n:1100,y:-1});forest(g,R,{x0:-200,x1:1500,z0:40,z1:160,n:700,y:-1});forest(g,R,{x0:-200,x1:1500,z0:-400,z1:-130,n:1800,y:-1,sc:[2,4]});
  const emb=std(0x1b1b1f,.95);box(g,1900,1.6,34,emb,650,-.9,4.6);track(g,-200,1500);catenary(g,-200,1500);
  tunnelPortal(g,0,1,{col:0x2a3a30,hillH:30});
  // glowing lamps
  for(let i=0;i<30;i++){const x=20+i*45;box(g,.2,6,.2,std(0x2a2f3a),x,3,-4);box(g,.7,.12,.7,neon(0xffb36a,3),x,6,-4)}
  g.add(new THREE.AmbientLight(0x9a7aaa,1.1));lights(g,[{c:0xff7a3a,k:4000,p:[200,10,-14],d:200}]);
  return {g,sky:sk,fog:{c:0x4a3550,d:.0011},bgI:.32,envI:.3,exp:1.05,rig:{key:[0xffb890,2.4],fill:[0x7a60c0,.5],rim:[0xff7a4a,1.2]},rainOn:0,trainX:t=>-12+66*t,speed:t=>66,doors:t=>0,flash:true};
}
// =================== S4 ===================
export function S4(renderer){
  const R=rng(41);const g=new THREE.Group();
  const sk=sky({hor:0xf2b27a,mid:0x6f8fb0,zen:0x1b2f66,cloud:0x9aa6c8,cov:.5,sun:[-.6,.12,-1],sunCol:0xffc98a,sunK:1});g.add(sk);
  const water=new THREE.Mesh(new THREE.PlaneGeometry(6000,4000),new THREE.MeshStandardMaterial({color:0x0f3c4a,roughness:.07,metalness:.85,envMapIntensity:.7}));water.rotation.x=-Math.PI/2;water.position.set(700,-14,0);g.add(water);
  ridge(g,{x:500,z:-500,w:3600,h:260,col:0x23402f,seed:2,y:-14});ridge(g,{x:800,z:-900,w:4500,h:420,col:0x3a5a58,seed:6,y:-14});ridge(g,{x:700,z:-1500,w:5500,h:560,col:0x6a7f8f,seed:9,y:-14});
  ridge(g,{x:500,z:400,w:3000,h:140,col:0x1f3a2c,seed:12,y:-14});ridge(g,{x:700,z:900,w:4500,h:320,col:0x4a6a6a,seed:14,y:-14});
  forest(g,R,{x0:-300,x1:1500,z0:-380,z1:-160,n:900,y:-12,sc:[2,4],col:0x1b3b2a,emis:0x0a2014});
  // pagoda
  const pg=new THREE.Group();for(let i=0;i<7;i++){const s=1-i*.1;const c=new THREE.Mesh(new THREE.CylinderGeometry(6.5*s,7.5*s,5,8),std(0x8a5a2a,.6,.2,{emissive:0xff9a3a,emissiveIntensity:.6}));c.position.y=i*6+3;pg.add(c);const r=new THREE.Mesh(new THREE.CylinderGeometry(9*s,6.5*s,1.6,8),neon(0xffb347,2.4));r.position.y=i*6+6.2;pg.add(r)}
  pg.position.set(520,-8,-200);pg.scale.setScalar(1.3);g.add(pg);
  viaduct(g,-300,1500,{y:0,ground:-14,w:36,neonA:0x40e8ff,neonB:0xff9a4a,pillar:36});track(g,-300,1500);catenary(g,-300,1500);
  tunnelPortal(g,0,1,{col:0x2c4034,hillH:26,trim2:0xff9a4a});
  g.add(new THREE.AmbientLight(0x6a7aa0,.25));lights(g,[{c:0x40e8ff,k:3500,p:[150,9,-10],d:200}]);
  return {g,sky:sk,fog:{c:0x8a8aa0,d:.0007},bgI:.5,envI:.35,exp:1.15,rig:{key:[0xffe0b8,1.3],fill:[0x80a0d0,.4],rim:[0xffc080,.8]},rainOn:0,water,trainX:t=>-12+66*t,speed:t=>66,doors:t=>0,flash:true};
}
// =================== S5 ===================
export function S5(renderer){
  const R=rng(51);const g=new THREE.Group();
  const sk=sky({hor:0xff8a3a,mid:0xc2506a,zen:0x1c2a6a,cloud:0xe07a6a,cov:.55,sun:[.55,.08,-1],sunCol:0xffb060,sunK:1.2});g.add(sk);
  const sea=new THREE.Mesh(new THREE.PlaneGeometry(6000,4000),new THREE.MeshStandardMaterial({color:0x17384f,roughness:.08,metalness:.9,envMapIntensity:.7}));sea.rotation.x=-Math.PI/2;sea.position.set(700,-12,-1000);g.add(sea);
  const beach=std(0x7a6a58,.95);box(g,2400,1,160,beach,600,-12.5,-60);
  ridge(g,{x:400,z:400,w:3000,h:240,col:0x2a3a2a,seed:3,y:-12});
  forest(g,R,{x0:-100,x1:1300,z0:60,z1:300,n:600,y:-12,sc:[2,3.5],col:0x1f4a2a,emis:0x0a2a14});
  // palms
  const palm=mergeGeometries([new THREE.CylinderGeometry(.35,.5,14,6).translate(0,7,0),new THREE.ConeGeometry(6,1.2,8).translate(0,14.2,0)]);const pi=new THREE.InstancedMesh(palm,std(0x1f3a1f,.9,0,{emissive:0x0a1a0a}),70);const m4=new THREE.Matrix4();for(let i=0;i<70;i++){m4.makeTranslation(-80+R()*1100,-11,-20-R()*80);const s=.8+R()*.6;m4.scale(new THREE.Vector3(s,s,s));pi.setMatrixAt(i,m4)}g.add(pi);
  viaduct(g,-300,520,{y:0,ground:-12,w:36,neonA:0x40e8ff,neonB:0xff9a4a,pillar:30});track(g,-300,520);catenary(g,-300,520);
  tunnelPortal(g,0,1,{col:0x3a3030,hillH:22,trim:0xffb347,trim2:0xff4aa0});
  const st=platform(g,40,330,{R,name:['墾丁','KENTING'],neonA:0xffb347,neonB:0xff4aa0,onLights:1});
  // end buffer & station wall
  box(g,2,4,36,std(0x2b2b34,.6,.4),335,2,4.6);
  g.add(new THREE.AmbientLight(0xaa7a7a,.18));
  const pl=[];for(let i=0;i<6;i++){const o=new THREE.PointLight(0xffd9a8,0,60,1.4);o.position.set(70+i*50,8,-9);g.add(o);pl.push(o)}
  const T0=2.0,Tt=3.5;const x=t=>{if(t<=T0)return -12+66*t;const u=Math.min((t-T0)/Tt,1);return -12+66*T0+66*Tt*(u-u**3+u**4/2)};
  const spd=t=>{if(t<=T0)return 66;const u=Math.min((t-T0)/Tt,1);return 66*(1-3*u*u+2*u**3)};
  return {g,sky:sk,fog:{c:0x9a6a5a,d:.0005},bgI:.1,envI:.12,exp:.85,rig:{key:[0xffa860,1.3],fill:[0xb06070,.35],rim:[0xff8040,.9]},rainOn:0,sea,people:st.people,plights:pl,panels:st.panels,trainX:x,speed:spd,doors:t=>t<5.5?0:t<5.95?(t-5.5)/.45:1,flash:true};
}
