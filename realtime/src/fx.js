import {THREE,std,neon,glowTex,clamp,lerp,sstep,rng} from './lib.js';
const GL=glowTex();
export class FX{
  constructor(root,train,train2){
    this.root=root;this.train=train;this.hit=null;this.R=rng(77);
    this.mis=new THREE.Group();const body=new THREE.Mesh(new THREE.CylinderGeometry(.35,.35,5,10),std(0xbfc4cc,.3,.8));body.rotation.z=Math.PI/2;this.mis.add(body);
    const nose=new THREE.Mesh(new THREE.ConeGeometry(.35,1.4,10),std(0xdd3322,.4,.5));nose.rotation.z=-Math.PI/2;nose.position.x=3.2;this.mis.add(nose);
    this.mis.add(this.spr(0xffa050,9,16));this.mis.children[2].position.x=-3;this.mis.visible=false;root.add(this.mis);
    this.trail=[];for(let i=0;i<28;i++){const s=this.spr(0xff8a3a,5,1);s.visible=false;root.add(s);this.trail.push(s)}
    this.exp=[];for(const [c,sz,d] of[[0xffe0b0,16,0],[0xff9a40,34,0],[0xff5a1a,50,.05],[0x331a1a,50,.3]]){const s=this.spr(c,sz,1,THREE.AdditiveBlending);s.visible=false;root.add(s);this.exp.push({s,sz,d,c})}
    this.smoke=[];for(let i=0;i<46;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GL,color:0x1c1618,transparent:true,depthWrite:false,opacity:0}));s.visible=false;root.add(s);this.smoke.push(s)}
    this.sparkG=new THREE.BufferGeometry();const N=140;this.sN=N;this.sparkG.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(N*3),3));this.sparks=new THREE.Points(this.sparkG,new THREE.PointsMaterial({color:0xffb050,size:.5,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));this.sparks.frustumCulled=false;this.sparks.visible=false;root.add(this.sparks);
    this.sv=[];for(let i=0;i<N;i++){const a=this.R()*6.28,b=(this.R()-.2)*2.4;this.sv.push([Math.cos(a)*b*14,Math.abs(Math.sin(b))*18+4,Math.sin(a)*b*14,.4+this.R()*1.4])}
    this.light=new THREE.PointLight(0xff8040,0,150,1.5);root.add(this.light);
    this.warn=new THREE.PointLight(0xff2010,0,40,1.6);train.userData.cars[3].add(this.warn);this.warn.position.set(-12.5,5,-2);
    this.fire=this.spr(0xff6a20,6,1,THREE.AdditiveBlending);this.fire.position.set(-12.5,2.3,-1.9);train.userData.cars[3].add(this.fire);this.fire.visible=false;
    this.strip=new THREE.Mesh(new THREE.BoxGeometry(3,.12,.5),new THREE.MeshBasicMaterial({color:0xff2010}));this.strip.position.set(-12.5,3.75,0);train.userData.cars[3].add(this.strip);
    this.scorch=new THREE.Mesh(new THREE.CircleGeometry(1.4,20),new THREE.MeshBasicMaterial({color:0x050404,transparent:true,opacity:.9}));this.scorch.position.set(-12.5,2.2,-1.72);this.scorch.rotation.y=Math.PI;this.scorch.visible=false;train.userData.cars[3].add(this.scorch);
    // shield
    const mat=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,uniforms:{on:{value:0},hitP:{value:new THREE.Vector3()},tt:{value:-1},t:{value:0}},
     vertexShader:`varying vec3 vW;varying vec3 vN;varying vec3 vL;void main(){vL=position;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}`,
     fragmentShader:`varying vec3 vW;varying vec3 vN;varying vec3 vL;uniform float on,tt,t;uniform vec3 hitP;
      float hexd(vec2 p){p*=vec2(1.,1.1547);vec2 q=vec2(p.x*1.1547,p.y+p.x*.5773);vec2 f=fract(q)-.5;vec2 a=abs(f);return max(a.x,max(a.y,abs(f.x+f.y)));}
      void main(){vec3 V=normalize(cameraPosition-vW);float fr=pow(1.-abs(dot(normalize(vN),V)),2.2);
       vec2 uv=vec2(vL.x*17.,atan(vL.z,vL.y)*2.0);float hx=hexd(uv);float line=smoothstep(.40,.49,hx)*.55+smoothstep(.46,.49,hx)*.4;
       float d=length(vW-hitP);float r=(tt)*70.;float ring=exp(-pow((d-r)/3.2,2.))*step(0.,tt)*exp(-tt*2.2);float core=exp(-d*d/60.)*exp(-tt*5.)*step(0.,tt);
       float a=on*(fr*.32+line*(.10+fr*.35)+ring*1.0+core*1.8+.02);
       vec3 col=mix(vec3(.12,.7,1.),vec3(.7,.95,1.),ring+core);gl_FragColor=vec4(col*a,1.);}`});
    this.shield=new THREE.Mesh(new THREE.SphereGeometry(1,48,32),mat);this.shield.visible=false;root.add(this.shield);
    this.flashL=new THREE.PointLight(0x80d8ff,0,100,1.4);root.add(this.flashL);
  }
  spr(c,sz,op=1,bl=THREE.AdditiveBlending){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:GL,color:c,transparent:true,depthWrite:false,blending:bl,opacity:op}));s.scale.set(sz,sz,1);return s}
  update(k,tau,x,s){
    const hide=()=>{this.mis.visible=false;this.trail.forEach(q=>q.visible=false);this.exp.forEach(e=>e.s.visible=false);this.smoke.forEach(q=>q.visible=false);this.sparks.visible=false;this.light.intensity=0;this.fire.visible=false;this.scorch.visible=false;this.strip.visible=false;this.warn.intensity=0;this.shield.visible=false;this.flashL.intensity=0};
    hide();this.hit=null;if(k===2)this.s3(tau,x,s);if(k===3)this.s4(tau,x,s);
  }
  carPos(x){return x-this.train.userData.cars[3].position.x*-1-0}
  s3(tau,x,s){
    const th=2.9;const car=this.train.userData.cars[3];const cx=-car.position.x*1+ -0; // car group x offset is negative (-xcar)
    const hx=s.trainX(th)+car.position.x-12.5;const H=new THREE.Vector3(hx,2.3,-1.9);this.hit=[H.x,H.y,H.z];
    const P0=new THREE.Vector3(hx-90,150,-150);
    if(tau>=2.1&&tau<th){const u=(tau-2.1)/(th-2.1);const p=P0.clone().lerp(H,Math.pow(u,1.5));const dir=H.clone().sub(P0).normalize();this.mis.visible=true;this.mis.position.copy(p);this.mis.quaternion.setFromUnitVectors(new THREE.Vector3(1,0,0),dir);
      this.trail.forEach((q,i)=>{const uu=Math.max(0,u-i*.012);const pp=P0.clone().lerp(H,Math.pow(uu,1.5));q.position.copy(pp);q.visible=i<22;q.scale.setScalar(5-i*.14);q.material.opacity=1-i/24})}
    if(tau>=th){const e=tau-th;this.sparks.visible=e<1.6;const pos=this.sparkG.attributes.position;for(let i=0;i<this.sN;i++){const v=this.sv[i];const te=e*v[3];pos.setXYZ(i,H.x+v[0]*e*.8+66*e*0,H.y+v[1]*e-9*e*e,H.z+v[2]*e*.8-3)}pos.needsUpdate=true;this.sparks.material.opacity=1-e/1.6;
      this.exp.forEach((q,i)=>{const e2=e-q.d;if(e2<0||e2>1.4){q.s.visible=false;return}q.s.visible=true;q.s.position.copy(H);const g=1-e2/1.4;q.s.scale.setScalar(q.sz*(.3+Math.sqrt(e2*2.2))*(i==0?.5:1));q.s.material.opacity=(i==3?.5:1)*g*g;if(i==1||i==2)q.s.material.opacity*=.8});
      this.light.position.copy(H);this.light.intensity=Math.max(0,1-e/.5)*2600*(e<.6?1:0);
      this.fire.visible=true;this.fire.material.opacity=.6+.3*Math.sin(tau*40);this.fire.scale.setScalar(3.2+Math.sin(tau*31)*.5);
      this.scorch.visible=true;this.strip.visible=true;this.strip.material.color.setRGB(1,.1,.05).multiplyScalar(Math.floor(tau*8)%2?3:.1);
      this.warn.intensity=Math.floor(tau*8)%2?500:0;
      this.smoke.forEach((q,i)=>{const ts=th+.05+i*.07;if(tau<ts){q.visible=false;return}const age=tau-ts;const xs=s.trainX(ts)+car.position.x-12.5;q.visible=true;q.position.set(xs,3.2+age*2.2,-2.3-age*.5);const sz=3.5+age*7;q.scale.set(sz,sz,1);q.material.opacity=clamp(.55-age*.18)})}
  }
  s4(tau,x,s){
    const on=tau>=1.75&&tau<4.2;const mid=x-90;this.shield.visible=on;
    if(on){this.shield.position.set(mid,2.8,0);this.shield.scale.set(118,7.2,7.2);const u=this.shield.material.uniforms;const grow=sstep(1.75,2.05,tau)*(1-sstep(3.9,4.2,tau));u.on.value=grow;
      const th=2.75;const H=new THREE.Vector3(s.trainX(th)-70,6.4,-5.6);u.hitP.value.set(H.x+66*(tau-th),H.y,H.z);u.tt.value=tau>=th?tau-th:-1;this.hit=[H.x,H.y,H.z];this.shield.scale.multiplyScalar(1+sstep(1.75,2.1,tau)*0);
      if(tau<=th+.4){this.flashL.position.set(u.hitP.value.x,H.y+2,H.z-2);this.flashL.intensity=tau>=th?Math.max(0,1-(tau-th)/.4)*2500:0}
      if(tau>=1.9&&tau<th){const uu=(tau-1.9)/(th-1.9);const P0=new THREE.Vector3(H.x-80,140,-130);const p=P0.clone().lerp(H,Math.pow(uu,1.5));p.x+=66*0;const Hh=new THREE.Vector3(u.hitP.value.x,H.y,H.z);const Pp=P0.clone().lerp(Hh,Math.pow(uu,1.5));const dir=Hh.clone().sub(P0).normalize();this.mis.visible=true;this.mis.position.copy(Pp);this.mis.quaternion.setFromUnitVectors(new THREE.Vector3(1,0,0),dir);
        this.trail.forEach((q,i)=>{const u2=Math.max(0,uu-i*.012);q.position.copy(P0.clone().lerp(Hh,Math.pow(u2,1.5)));q.visible=i<22;q.scale.setScalar(5-i*.14);q.material.opacity=1-i/24})}
      if(tau>=th&&tau<th+1.2){const e=tau-th;this.sparks.visible=true;const pos=this.sparkG.attributes.position;for(let i=0;i<this.sN;i++){const v=this.sv[i];pos.setXYZ(i,u.hitP.value.x+v[0]*e*.7,H.y+v[1]*e*.6-6*e*e+1,H.z+v[2]*e*.5-2)}pos.needsUpdate=true;this.sparks.material.opacity=1-e/1.2;
        const q=this.exp[0];q.s.visible=true;q.s.position.set(u.hitP.value.x,H.y,H.z-1);q.s.scale.setScalar(28*(.3+e*2));q.s.material.color.setHex(0x9fe8ff);q.s.material.opacity=Math.max(0,1-e/.5)}}
  }
}
