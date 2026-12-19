import {THREE,std,neon,box,clamp,lerp,sstep,ease,rng,glowTex} from './lib.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {makeTrain,setDoors} from './train.js';
import {rain,animPerson,ZT} from './world.js';
import {envFrom} from './world.js';
import * as SC from './scenes.js';
import {shotsFor} from './shots.js';
import {FX} from './fx.js';
import {drawHUD} from './hud.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
const W=window.W||1280,H=window.H||720,FPS=24;
const renderer=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});renderer.setSize(W,H);renderer.setPixelRatio(1);
renderer.toneMapping=THREE.ACESFilmicToneMapping;document.body.appendChild(renderer.domElement);
const root=new THREE.Scene();
const cam=new THREE.PerspectiveCamera(32,W/H,.3,7000);
const scenes=[SC.S1,SC.S2,SC.S3,SC.S4,SC.S5].map(f=>f(renderer));
const HDR={2:['qwantani_dusk_2_puresky_2k.hdr',1.9],3:['aarfontein_dawn_2k.hdr',.5],4:['qwantani_dusk_2_puresky_2k.hdr',3.9]};
const pm=new THREE.PMREMGenerator(renderer);
scenes.forEach((s,i)=>{root.add(s.g);s.g.visible=false;s.env=envFrom(renderer,s.sky)});
const loader=new RGBELoader();
const hdrReady=Promise.all(Object.entries(HDR).map(([i,[f,rot]])=>new Promise(res=>loader.load('/hdr/'+f,tx=>{tx.mapping=THREE.EquirectangularReflectionMapping;const s=scenes[i];s.hdr=tx;s.hdrRot=rot;s.env=pm.fromEquirectangular(tx).texture;s.sky.visible=false;res()}))));
const train=makeTrain(6,'white'),train2=makeTrain(4,'red');root.add(train);root.add(train2);train2.rotation.y=Math.PI;
const RAIN=rain();root.add(RAIN);
const key=new THREE.DirectionalLight(0xb8c8ff,2.2);key.position.set(-80,120,-60);root.add(key);const fill=new THREE.DirectionalLight(0xff7ac8,1.2);fill.position.set(60,40,90);root.add(fill);const rim=new THREE.DirectionalLight(0x6ae8ff,1.4);rim.position.set(30,30,-100);root.add(rim);
const fx=new FX(root,train,train2);
// post
const comp=new EffectComposer(renderer,new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4}));
comp.addPass(new RenderPass(root,cam));
const bloom=new UnrealBloomPass(new THREE.Vector2(W,H),.32,.55,1.0);comp.addPass(bloom);
const fin=new ShaderPass({uniforms:{tDiffuse:{value:null},flash:{value:0},t:{value:0},vig:{value:.45},ca:{value:.0016},con:{value:1.14},sat:{value:1.18}},vertexShader:`varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec2 vUv;uniform sampler2D tDiffuse;uniform float flash,t,vig,ca,con,sat;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+t)*43758.5453);}
 void main(){vec2 c=vUv-.5;float d=dot(c,c);vec2 o=c*ca*(1.+d*4.);vec3 col=vec3(texture2D(tDiffuse,vUv+o).r,texture2D(tDiffuse,vUv).g,texture2D(tDiffuse,vUv-o).b);
 col*=1.-vig*d*2.4;float l=dot(col,vec3(.2126,.7152,.0722));col=mix(vec3(l),col,sat);col=pow(max(col,0.),vec3(con));col*=vec3(1.02,1.0,1.04);col+=(h(vUv*1000.)-.5)*.018;col=mix(col,vec3(1.6),flash);gl_FragColor=vec4(col,1.);}`});
comp.addPass(fin);comp.addPass(new OutputPass());
const out=document.createElement('canvas');out.width=W;out.height=H;const ctx=out.getContext('2d');
const hud={W,H};
let active=-1;
function activate(k){if(k===active)return;active=k;scenes.forEach((s,i)=>s.g.visible=i===k);const s=scenes[k];root.environment=s.env;root.background=s.hdr||null;if(s.hdr){root.backgroundRotation.set(0,s.hdrRot,0);root.environmentRotation.set(0,s.hdrRot,0);root.backgroundIntensity=s.bgI??.5;root.environmentIntensity=s.envI??.7}else{root.environmentRotation.set(0,0,0);root.environmentIntensity=1}if(s.hdr)s.sky.visible=false;root.fog=new THREE.FogExp2(s.fog.c,s.fog.d);renderer.toneMappingExposure=s.exp;const rg=s.rig||{key:[0xb8c8ff,1.6],fill:[0xff7ac8,.5],rim:[0x6ae8ff,1.0]};key.color.setHex(rg.key[0]);key.intensity=rg.key[1];fill.color.setHex(rg.fill[0]);fill.intensity=rg.fill[1];rim.color.setHex(rg.rim[0]);rim.intensity=rg.rim[1];RAIN.visible=!!s.rainOn;train2.visible=!!(k===0||k===1||k===3);}
window.W=W;
window.frame=(f,opt={})=>{
  const t=f/FPS;const k=Math.min(4,Math.floor(t/6));const tau=t-6*k;const s=scenes[k];activate(k);
  const x=s.trainX(tau);train.position.set(x,0,0);setDoors(train,s.doors(tau));
  const xc=s.trainX(3.9);train2.position.set(xc+66*(3.9-tau),0,ZT[1]);
  if(s.people)for(const p of s.people){const v=p.userData.vx||0;p.position.x+=0;animPerson(p,t+p.userData.ph,v?1:0)}
  if(s.people)for(const p of s.people){const v=p.userData.vx||0;if(v){p.userData.x0=p.userData.x0??p.position.x;p.position.x=p.userData.x0+v*t}}
  if(s.plights){const on=sstep(3.8,5.3,tau);s.plights.forEach(l=>l.intensity=on*80)}
  train.userData.spot.intensity=(k===0||k===1||k===2||k===4)?160*clamp(s.speed(tau)/20):60;
  fx.update(k,tau,x,s);
  const sh=shotsFor(k,tau,x,{t,fx,s});cam.position.set(...sh.pos);cam.lookAt(...sh.look);cam.fov=sh.fov;cam.updateProjectionMatrix();
  if(sh.roll)cam.rotateZ(sh.roll);
  RAIN.material.uniforms.t.value=t;RAIN.material.uniforms.cam.value.copy(cam.position);RAIN.material.uniforms.k.value=s.rainOn?1:0;
  s.sky.userData.u.t.value=t;
  if(s.water){s.water.position.x=700}
  // scene change flash
  const bd=Math.min(...[6,12,18,24].map(b=>Math.abs(t-b)));fin.uniforms.flash.value=bd<.16?(1-bd/.16)*.85:0;
  fin.uniforms.t.value=t%7;
  bloom.strength=.32+(s.flashB||0);
  comp.render();
  ctx.drawImage(renderer.domElement,0,0);
  drawHUD(ctx,hud,{t,k,tau,s,fx,speed:s.speed(tau)*3.6});
  return opt.noimg?'':out.toDataURL('image/jpeg',.93);
};
hdrReady.then(()=>{window.ready=true});
