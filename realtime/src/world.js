import {THREE,std,neon,box,canvasTex,glowTex,city,rng,clamp,lerp,sstep,mergeGeometries,windowTex} from './lib.js';
export const ZT=[0,4.6,9.2];           // lateral positions of the three tracks
// ---------- sky dome ----------
export function sky(p){
  const mat=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,uniforms:{
    hor:{value:new THREE.Color(p.hor)},zen:{value:new THREE.Color(p.zen)},mid:{value:new THREE.Color(p.mid||p.hor)},cloud:{value:new THREE.Color(p.cloud||0x445566)},cov:{value:p.cov??.5},
    sunDir:{value:new THREE.Vector3(...(p.sun||[0,.1,-1])).normalize()},sunCol:{value:new THREE.Color(p.sunCol||0xffffff)},sunK:{value:p.sunK??0},stars:{value:p.stars??0},t:{value:0}},
  vertexShader:`varying vec3 vD;void main(){vD=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec3 vD;uniform vec3 hor,zen,mid,cloud,sunDir,sunCol;uniform float cov,sunK,stars,t;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*n(p);p*=2.03;a*=.5;}return s;}
  void main(){vec3 d=normalize(vD);float y=max(d.y,-.05);float k=pow(clamp(y,0.,1.),.55);
   vec3 c=mix(hor,mix(mid,zen,smoothstep(.15,.9,y)),smoothstep(0.,.35,y));
   float sd=max(dot(d,normalize(sunDir)),0.);c+=sunCol*(pow(sd,600.)*6.+pow(sd,40.)*.35*sunK+pow(sd,6.)*.12*sunK)*sunK;
   if(d.y>.0){vec2 uv=d.xz/(d.y+.25)*1.4+vec2(t*.01,0.);float cl=fbm(uv*1.6);float m=smoothstep(1.-cov,1.-cov+.35,cl);float shade=fbm(uv*1.6+vec2(.08,.14));
     vec3 cc=cloud*(.55+.9*clamp((cl-shade)+.5,0.,1.));cc+=sunCol*pow(sd,4.)*.6*sunK;c=mix(c,cc,m*smoothstep(0.,.18,d.y)*.92);
     if(stars>0.){vec2 g=floor(d.xz/(d.y+.1)*140.);float s=step(.9965,h(g));c+=vec3(s)*stars*(1.-m);}}
   gl_FragColor=vec4(c,1.);}`});
  const m=new THREE.Mesh(new THREE.SphereGeometry(4500,32,16),mat);m.frustumCulled=false;m.userData.u=mat.uniforms;return m;
}
export function envFrom(renderer,skyMesh){const s=new THREE.Scene();s.add(skyMesh.clone());const pm=new THREE.PMREMGenerator(renderer);const t=pm.fromScene(s,0,1,5000).texture;pm.dispose();return t}
// ---------- track ----------
export function track(g,x0,x1,{y=0,tracks=[0,1,2],ballast=true}={}){
  const L=x1-x0,cx=(x0+x1)/2;const rail=std(0x8c9096,.35,.9),sl=std(0x1a1a20,.8,.1),bal=std(0x16161c,.95,0);
  for(const ti of tracks){const z=ZT[ti];
    for(const s of[-.7175,.7175])box(g,L,.16,.07,rail,cx,y+.18,z+s);
    const n=Math.floor(L/.62);const im=new THREE.InstancedMesh(new THREE.BoxGeometry(.25,.17,2.6),sl,n);const m4=new THREE.Matrix4();for(let i=0;i<n;i++){m4.makeTranslation(x0+i*.62,y+.085,z);im.setMatrixAt(i,m4)}g.add(im);
    if(ballast)box(g,L,.14,3.4,bal,cx,y+.0,z);
  }
}
export function catenary(g,x0,x1,{y=0,zs=[-3,12.2],cols=[0,1,2]}={}){
  const pm=std(0x2b2f3a,.5,.8);const step=48;const n=Math.floor((x1-x0)/step);
  const pg=new THREE.BoxGeometry(.3,7.6,.3);const arm=new THREE.BoxGeometry(.2,.2,15.4);
  const im=new THREE.InstancedMesh(pg,pm,n*2);const ia=new THREE.InstancedMesh(arm,pm,n*2);const m4=new THREE.Matrix4();let k=0;
  for(let i=0;i<n;i++)for(const z of zs){m4.makeTranslation(x0+i*step,y+3.8,z);im.setMatrixAt(k,m4);m4.makeTranslation(x0+i*step,y+7.3,4.6);ia.setMatrixAt(k,m4);k++}
  g.add(im);g.add(ia);
  const pts=[];for(const ti of cols){const z=ZT[ti];pts.push(x0,y+5.5,z,x1,y+5.5,z,x0,y+6.3,z,x1,y+6.3,z)}
  const lg=new THREE.BufferGeometry();lg.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));g.add(new THREE.LineSegments(lg,new THREE.LineBasicMaterial({color:0x6b7488})));
}
export function viaduct(g,x0,x1,{y=0,ground=-60,neonA=0x40e8ff,neonB=0xff3aa8,pillar=30,w=24}={}){
  const L=x1-x0,cx=(x0+x1)/2;const dk=std(0x2a2c3c,.55,.4);
  box(g,L,1.6,w,dk,cx,y-.9,4.6);
  for(const s of[-1,1]){box(g,L,1.0,.4,dk,cx,y+.5,4.6+s*w/2);box(g,L,.08,.08,neon(s<0?neonA:neonB,4),cx,y+.95,4.6+s*(w/2-.1));box(g,L,.06,.06,neon(s<0?neonA:neonB,3),cx,y-1.55,4.6+s*(w/2-.1))}
  const n=Math.floor(L/pillar);const pm=std(0x262838,.6,.3);const H=y-ground;
  const im=new THREE.InstancedMesh(new THREE.BoxGeometry(3.4,H,5),pm,n);const cap=new THREE.InstancedMesh(new THREE.BoxGeometry(4.2,1.4,w-4),pm,n);const m4=new THREE.Matrix4();
  for(let i=0;i<n;i++){m4.makeTranslation(x0+(i+.5)*pillar,y-1.7-H/2,4.6);im.setMatrixAt(i,m4);m4.makeTranslation(x0+(i+.5)*pillar,y-2.3,4.6);cap.setMatrixAt(i,m4)}
  g.add(im);g.add(cap);
  // neon bands on pillars
  const nb=new THREE.InstancedMesh(new THREE.BoxGeometry(3.5,.12,5.1),neon(neonA,2.2),n*3);let k=0;for(let i=0;i<n;i++)for(let j=0;j<3;j++){m4.makeTranslation(x0+(i+.5)*pillar,y-6-j*9,4.6);nb.setMatrixAt(k++,m4)}g.add(nb);
}
export function tunnelPortal(g,x,dir=1,{y=0,col=0x3a3f52,hillH=26,trim=0x40e8ff,trim2=0xff3aa8,tex=null}={}){
  const L=260;const zc=4.6,hw=16.5,spring=5.5,top=12.2;
  const sh=new THREE.Shape();const Z0=-70,Z1=80;
  sh.moveTo(-Z1,-1);sh.lineTo(-Z0,-1);sh.lineTo(-Z0,hillH);sh.lineTo(-Z1,hillH);sh.lineTo(-Z1,-1);
  const hole=new THREE.Path();hole.moveTo(-(zc-hw),-1.5);hole.lineTo(-(zc-hw),spring);
  for(let i=0;i<=24;i++){const a=Math.PI*(i/24);const zl=zc-hw*Math.cos(a);hole.lineTo(-zl,spring+(top-spring)*Math.sin(a))}
  hole.lineTo(-(zc+hw),-1.5);hole.lineTo(-(zc-hw),-1.5);sh.holes.push(hole);
  const geo=new THREE.ExtrudeGeometry(sh,{depth:L,bevelEnabled:false,curveSegments:12});geo.rotateY(Math.PI/2);geo.translate(dir>0?x-L:x,y,0);
  const mat=new THREE.MeshStandardMaterial({color:col,roughness:.95,metalness:.05});if(tex){mat.map=tex}
  const m=new THREE.Mesh(geo,mat);g.add(m);
  // face trim: concrete frame + neon arch
  const pts=[];for(let i=0;i<=40;i++){const a=Math.PI*(i/40);pts.push(new THREE.Vector3(x+dir*.05,y+spring+(top-spring)*Math.sin(a)+.4,zc-(hw+.4)*Math.cos(a)))}
  pts.unshift(new THREE.Vector3(x+dir*.05,y-1,zc-hw-.4));pts.push(new THREE.Vector3(x+dir*.05,y-1,zc+hw+.4));
  const tube=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts,false,'catmullrom',.01),80,.22,6),neon(trim,3.2));g.add(tube);
  const pts2=pts.map(p=>new THREE.Vector3(p.x,p.y+.9,p.z*1.0));
  box(g,.3,.15,hw*2+3,neon(trim2,3),x+dir*.05,y+top+1.6,zc);
  // interior lights
  for(let i=0;i<22;i++){box(g,.2,.1,30,neon(0xff9a3a,2.2),x-dir*(10+i*11),y+top+.1,zc)}
  return m;
}
// ---------- rain ----------
export function rain(n=5000){
  const R=rng(7);const pos=[],seed=[];for(let i=0;i<n;i++){const x=R()*2-1,y=R(),z=R()*2-1;pos.push(x,y,z,x,y,z);seed.push(0,R(),0,1,R(),0)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('sd',new THREE.Float32BufferAttribute(seed,3));
  const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{t:{value:0},cam:{value:new THREE.Vector3()},k:{value:1}},
   vertexShader:`attribute vec3 sd;uniform float t;uniform vec3 cam;varying float a;void main(){vec3 b=vec3(70.,40.,70.);float s=sd.y;float fall=fract(position.y-t*(.9+s*.4));
    vec3 p=vec3(position.x*b.x,fall*b.y,position.z*b.z);p.x+=fall*0.;vec3 w=cam+vec3(p.x,p.y-b.y*.3,p.z);
    vec3 tail=vec3(sd.x<.5?0.:1.)*0.;float len=1.3;w+=vec3(.35,1.,0.)*len*sd.x*1.0;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);a=.35+.4*s;}`,
   fragmentShader:`varying float a;uniform float k;void main(){gl_FragColor=vec4(vec3(.55,.7,1.)*a*k*.5,a*k*.5);}`});
  const l=new THREE.LineSegments(g,m);l.frustumCulled=false;return l;
}
export function person(R,col){
  const g=new THREE.Group();const skin=std(0xd9a98a,.7);const cloth=new THREE.MeshStandardMaterial({color:col,roughness:.7,emissive:col,emissiveIntensity:.04});const dark=std(0x14141c,.8);
  const torso=new THREE.Mesh(new THREE.CapsuleGeometry(.15,.55,4,8),cloth);torso.position.y=1.15;g.add(torso);
  const head=new THREE.Mesh(new THREE.SphereGeometry(.115,10,8),skin);head.position.y=1.68;g.add(head);
  const legs=[];for(const s of[-1,1]){const p=new THREE.Group();p.position.set(0,.85,s*.09);const l=new THREE.Mesh(new THREE.CapsuleGeometry(.075,.62,3,6),dark);l.position.y=-.38;p.add(l);g.add(p);legs.push(p)}
  const arms=[];for(const s of[-1,1]){const p=new THREE.Group();p.position.set(0,1.38,s*.27);const l=new THREE.Mesh(new THREE.CapsuleGeometry(.055,.5,3,6),cloth);l.position.y=-.3;p.add(l);g.add(p);arms.push(p)}
  const hair=new THREE.Mesh(new THREE.SphereGeometry(.12,10,8,0,6.3,0,1.7),dark);hair.position.y=1.71;g.add(hair);if(R()<.5){const u=new THREE.Mesh(new THREE.ConeGeometry(.55,.28,14,1,true),new THREE.MeshBasicMaterial({color:new THREE.Color(col).multiplyScalar(1.8),side:THREE.DoubleSide,toneMapped:false}));u.position.y=2.15;g.add(u);const h=new THREE.Mesh(new THREE.CylinderGeometry(.01,.01,.5,4),dark);h.position.y=1.95;g.add(h)}
  g.userData={legs,arms,torso,head};return g;
}
export function animPerson(p,t,walk){const u=p.userData;const a=Math.sin(t*6)*.5*walk;u.legs[0].rotation.z=a;u.legs[1].rotation.z=-a;u.arms[0].rotation.z=-a*.8;u.arms[1].rotation.z=a*.8;p.position.y=Math.abs(Math.sin(t*6))*.03*walk+(p.userData.y0||0)}
export function signTex(l1,l2,col='#ffb347',w=1024,h=256){return canvasTex(w,h,(x,W,H)=>{x.fillStyle='#07080f';x.fillRect(0,0,W,H);x.strokeStyle=col;x.lineWidth=6;x.strokeRect(8,8,W-16,H-16);x.fillStyle=col;x.textAlign='center';x.font='bold 120px "Noto Sans CJK TC","Noto Sans TC",sans-serif';x.fillText(l1,W/2,H*.58);x.font='bold 46px monospace';x.fillStyle='#e6f6ff';x.fillText(l2,W/2,H*.86)})}
