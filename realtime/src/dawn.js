import {THREE as T,box,std,neon,city,rng,sstep} from './lib.js';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {express} from './express.js';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(1920,1080);
document.body.append(renderer.domElement);
const gl=renderer.getContext();
window.gpu=gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL);
const scene=new T.Scene(),cam=new T.PerspectiveCamera(38,16/9,.12,3500),R=rng(344);
const sky=new T.Mesh(new T.SphereGeometry(2900,48,32),new T.ShaderMaterial({
 side:T.BackSide,depthWrite:false,
 vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 d;
 float hash(vec2 p){return fract(sin(dot(mod(p,900.),vec2(41.7,79.3)))*43758.545);}
 float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);}
 void main(){
 vec3 v=normalize(d); float h=max(0.,v.y);
 float r=distance(v,normalize(vec3(-.69,.152,-1.)));
 vec3 c=mix(vec3(1.,.51,.32),vec3(.24,.23,.5),smoothstep(.01,.39,h));
 c=mix(c,vec3(.023,.072,.23),smoothstep(.34,.81,h));
 vec2 p=v.xz/max(.035,h)*vec2(1.4,4.5);
 float n=noise(p)*.52+noise(p*2.)*.27+noise(p*4.)*.14+noise(p*8.)*.07;
 c=mix(c,vec3(.96,.5,.45),smoothstep(.51,.78,n)*smoothstep(.04,.28,h)*.64);
 c+=vec3(1.,.44,.11)*exp(-5.*r)+vec3(1.,.8,.4)*exp(-25.*r);
 c+=vec3(2.)*(1.-smoothstep(.041,.042,r));
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
 }`
}));
scene.add(sky);
const env=new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType});
new T.CubeCamera(.2,3400,env).update(renderer,scene);scene.environment=env.texture;
scene.environmentIntensity=.52;
scene.fog=new T.FogExp2(0xffc6ae,.00295);
scene.add(new T.HemisphereLight(0xffebec,0x7876a4,1.25));
const sun=new T.DirectionalLight(0xffca89,2.6);sun.position.set(-.69,.32,-1);scene.add(sun);
const fill=new T.DirectionalLight(0xffe4da,.81);fill.position.set(2,3,3);scene.add(fill);
const train=express();scene.add(train);
const shade=new T.Mesh(new T.PlaneGeometry(199,3.48),new T.MeshBasicMaterial({color:0x11122a,transparent:true,opacity:.51,depthWrite:false}));
shade.rotation.x=-Math.PI/2;shade.position.set(-100,-.134,.16);train.add(shade);
const concrete=std(0x6e7082),steel=std(0x39425b,.4,.6),dark=std(0x192236),edge=std(0xb6b9bf);
const amber=neon(0xffab55,1.55);
function repeated(geo,mat,items){
 const mesh=new T.InstancedMesh(geo,mat,items.length),obj=new T.Object3D();
 items.forEach(([x,y,z,w,h,d,a=0],i)=>{obj.position.set(x,y,z);obj.scale.set(w,h,d);obj.rotation.z=a;obj.updateMatrix();mesh.setMatrixAt(i,obj.matrix)});
 scene.add(mesh);
}
const blocks=(mat,items)=>repeated(new T.BoxGeometry(),mat,items);
box(scene,2250,1.18,6,concrete,570,-1.19,0);
box(scene,2250,.28,5.65,dark,570,-.46,0);
const ties=[],posts=[],columns=[],lamps=[];
for(let j=-520;j<1680;j+=.74)ties.push([j,-.24,0,.3,.18,2.5]);
for(let j=-520;j<1680;j+=32){
 columns.push([j,-10,0,2.4,16.6,3.3],[j,-2.1,0,5,.8,5.55]);
 for(let s of [-1,1]){
   lamps.push([j,-.89,s*3.04,5,.12,.12]);
   for(let k=0;k<16;k++)posts.push([j+k*2,-.13,s*2.81,.084,1.14,.085]);
 }
 posts.push([j,3.34,-2.65,.21,7.7,.21],[j,5.86,-1.03,.135,.13,3.4],[j,5.72,0,.05,.46,.05]);
}
blocks(concrete,columns);blocks(steel,posts);blocks(edge,ties);blocks(amber,lamps);
for(let s of [-1,1]){
 box(scene,2250,.16,.135,steel,570,-.08,s*.76);
 box(scene,2250,.092,.11,edge,570,.423,s*2.81);
 box(scene,2250,.09,.09,steel,570,-.18,s*2.81);
 box(scene,2250,.21,.14,edge,570,-.53,s*3);
}
box(scene,2250,.036,.036,dark,570,5.55,0);
// A stepped skyline and the eight modules of Taipei 101.
scene.add(city(R,460,[-490,435,-320,-58,-17],[17,74],['#efaa70','#ffde9a','#74b5ce'],45,(x,z)=>Math.abs(x-180)<48));
const jade=std(0x206179,.23,.52);
function tower(x,z){
 box(scene,32,66,32,jade,x,16,z);
 for(let j=0;j<8;j++){
  const y=49+j*17;
  for(let k=0;k<8;k++){
   const w=22+k*.88;
   box(scene,w,2.16,w,jade,x,y+2.1*k,z);
   box(scene,w+.3,.26,w+.3,k===7?amber:steel,x,y+2.1*k+.87,z);
  }
 }
 box(scene,13,14,13,jade,x,192,z);box(scene,5,15,5,steel,x,205,z);box(scene,1,30,1,amber,x,221,z);
}
const beforeTower=scene.children.length;
tower(180,-242);
for(const part of scene.children.slice(beforeTower)){part.position.y*=.81;part.scale.y*=.81;}
// Layered ridges with smaller rocky islands along the railway.
for(let k=0;k<4;k++){
 const g=new T.PlaneGeometry(3800,410,720,60);g.rotateX(-Math.PI/2);
 const p=g.attributes.position;
 for(let i=0;i<p.count;i++){
  const x=p.getX(i),z=p.getZ(i);
  const peak=73+29*k+27*Math.sin(.022*x+k)+16*Math.sin(.061*x)+9*Math.cos(.154*x);
  p.setY(i,-22+peak*Math.exp(-((z+23*Math.sin(.02*x))**2)/7300)+R()*4);
 }
 g.computeVertexNormals();
 const m=new T.Mesh(g,std(0x263957));m.position.set(570,0,-385-k*177);scene.add(m);
}
const trees=[],trunks=[],rocks=[];
for(let j=0;j<52;j++){
 const x=300+R()*1350,z=-80-R()*195,h=22+R()*54,w=44+R()*79;
 rocks.push([x,-23,z,w,h,48]);
 for(let n=0;n<82;n++){
  const a=R()*2*Math.PI,r=Math.sqrt(R())*.95;
  const y=-23+h*Math.sqrt(1-r*r),b=5+R()*10;
  const tx=x+w*r*Math.cos(a),tz=z+48*r*Math.sin(a);
  for(let l=0;l<3;l++)trees.push([tx,y+b*(.47+l*.21),tz,b*(.28-l*.046),b*.68,b*(.28-l*.046)]);
  trunks.push([tx,y,tz,.46,b,.46]);
 }
}
repeated(new T.SphereGeometry(1,20,12),std(0x273e4c),rocks);
repeated(new T.ConeGeometry(1,1,8),std(0x123845),trees);blocks(dark,trunks);
// Mirror the geometry in real time, perturb the projected UVs in world space.
const water=new Reflector(new T.PlaneGeometry(4800,3400),{textureWidth:960,textureHeight:540,color:0x7793ab,clipBias:.002});
water.rotation.x=-Math.PI/2;water.position.set(560,-15,0);scene.add(water);
const mat=water.material;
mat.uniforms.clock={value:0};
mat.vertexShader='varying vec2 planePos;\n'+mat.vertexShader.replace('vUv =','planePos=position.xy; vUv =');
mat.fragmentShader='uniform float clock;varying vec2 planePos;\n'+mat.fragmentShader.replace('texture2DProj( tDiffuse, vUv )',`texture2D(tDiffuse,vUv.xy/vUv.w+vec2(.003,.009)*sin(planePos.y*4.+sin(planePos.x*.55+clock)+sin(planePos.y*1.7+clock*1.7)))`);
window.drawFrame=n=>{
 const t=n/24,x=42*t;
 train.position.x=x;mat.uniforms.clock.value=t;
 function shot(dx,y,z,tx,ty,fov){
  cam.position.set(x+dx,y,z);cam.lookAt(x+tx,ty,0);cam.fov=fov;cam.updateProjectionMatrix();
 }
 if(t<5){const u=sstep(0,5,t);shot(16-9*u,1.5+4*u,6+7*u,-6-u*3,1.88,28+6*u)}
 else if(t<10){const u=(t-5)/5;shot(15-57*u,19+14*u,95+38*u,-29-26*u,34,51)}
 else if(t<14){const u=(t-10)/4;shot(-34+48*u,4.6-3*u,10+u*2,-41+38*u,1.75,31)}
 else if(t<18){const u=(t-14)/4;shot(58-u*131,4+u*7,17+u*9,48-131*u,1.3,42)}
 else if(t<24){const u=(t-18)/6;shot(75-35*u,52-41*u,108-64*u,-56+45*u,1,35)}
 else {const u=sstep(24,30,t);shot(8+29*u,3+32*u,12+132*u,-5-59*u,1+8*u,32+6*u)}
 sky.position.copy(cam.position);renderer.render(scene,cam);
 return renderer.domElement.toDataURL('image/jpeg',.97);
};
