import {THREE,std,neon,box,clamp,lerp,sstep,mergeGeometries} from './lib.js';
const NOSE=15, HEADLEN=27, MID=25, GAP=.5;
// section at distance s from the tip (s>=0). returns {hw,top,bot}
function sect(s,len){
  const u=clamp(s/NOSE);
  const hw=1.68*Math.pow(u,.5)*0.98+0.12*(1-u)+ (u<1?0:0);
  const top=1.15+(3.55-1.15)*(1-Math.pow(1-u,2.4));
  let bot=0.55+0.15*(1-u);
  return {hw:Math.max(.22,hw*(u<1?1:1)),top,bot};
}
function loft(len,{nose=false,tail=false,pal}){
  const ns=[];const N=nose?34:2;
  if(nose){for(let i=0;i<N;i++){const f=i/(N-1);ns.push(Math.pow(f,1.35)*NOSE)}ns.push(len)}else{ns.push(0,len)}
  const ring=28,pos=[],col=[],idx=[],nor=[],gl=[];const gidx=[];
  const secs=ns.map(s=>nose?sect(s):{hw:1.68,top:3.55,bot:.55});
  const C=pal;
  for(let i=0;i<secs.length;i++){
    const {hw,top,bot}=secs[i];const s=ns[i];const ym=(top+bot)/2,hh=(top-bot)/2;
    for(let j=0;j<ring;j++){
      const th=j/ring*Math.PI*2;const cs=Math.cos(th),sn=Math.sin(th);const n=4.2;
      const z=hw*Math.sign(cs)*Math.pow(Math.abs(cs),2/n),y=ym+hh*Math.sign(sn)*Math.pow(Math.abs(sn),2/n);
      pos.push(-s,y,z);
      // colours: lower skirt dark, blue stripe, white body, windshield glass
      const rel=(y-bot)/(top-bot);let c=C.white;
      if(rel<.2)c=C.grey;else if(rel<.34)c=C.blue;else if(rel>.86&&sn>0)c=C.white2;
      if(nose&&s>3.2&&s<NOSE*.72&&rel>.62&&sn>0.2)c=C.glass;
      if(nose&&s>NOSE*.72&&rel>.7&&rel<.88&&sn>0)c=C.glass2;
      col.push(c.r,c.g,c.b);gl.push(c===C.glass||c===C.glass2?1:0);
    }
  }
  for(let i=0;i<secs.length-1;i++)for(let j=0;j<ring;j++){const a=i*ring+j,b=i*ring+(j+1)%ring,c=(i+1)*ring+j,d=(i+1)*ring+(j+1)%ring;(gl[a]&&gl[b]&&gl[c]&&gl[d]?gidx:idx).push(a,c,b,b,c,d)}
  // nose cap
  if(nose){const c0=pos.length/3;const t=secs[0];pos.push(0,(t.top+t.bot)/2,0);col.push(C.grey.r,C.grey.g,C.grey.b);for(let j=0;j<ring;j++){idx.push(c0,j,(j+1)%ring)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setIndex(idx.concat(gidx));g.addGroup(0,idx.length,0);g.addGroup(idx.length,gidx.length,1);g.computeVertexNormals();return g;
}
let _streak=null;function streakMat(l){if(_streak)return _streak;const c=document.createElement('canvas');c.width=1024;c.height=128;const x=c.getContext('2d');x.clearRect(0,0,1024,128);for(let i=0;i<7;i++){const g=x.createLinearGradient(0,0,1024,0);g.addColorStop(0,'rgba(255,60,170,0)');g.addColorStop(.3,'rgba(255,60,170,.8)');g.addColorStop(.6,'rgba(60,220,255,.8)');g.addColorStop(1,'rgba(60,220,255,0)');x.strokeStyle=g;x.lineWidth=3+i%3*2;x.beginPath();for(let u=0;u<=1024;u+=8){const y=64+Math.sin(u*.012+i*1.3)*34+(i-3)*6;u?x.lineTo(u,y):x.moveTo(u,y)}x.stroke()}const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;_streak=new THREE.MeshBasicMaterial({map:tx,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,opacity:.28,toneMapped:false});return _streak}
export function makeTrain(nMid,livery='white'){
  const root=new THREE.Group();root.name='train';
  const P=livery==='white'?{white:new THREE.Color(.86,.89,.93),white2:new THREE.Color(.92,.94,.97),grey:new THREE.Color(.05,.055,.07),blue:new THREE.Color(.02,.15,.55),glass:new THREE.Color(.01,.02,.035),glass2:new THREE.Color(.03,.15,.28)}
   :{white:new THREE.Color(.22,.03,.06),white2:new THREE.Color(.35,.04,.09),grey:new THREE.Color(.03,.03,.04),blue:new THREE.Color(1,.12,.45),glass:new THREE.Color(.01,.01,.02),glass2:new THREE.Color(.25,.04,.15)};
  const bodyMat=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.16,metalness:.55,clearcoat:1,clearcoatRoughness:.06,envMapIntensity:2.2});const glassMat=new THREE.MeshPhysicalMaterial({color:0x04070c,roughness:.03,metalness:1,envMapIntensity:3,clearcoat:1});const BM=[bodyMat,glassMat];
  const warm=neon(0xffcf8a,.9), cyan=neon(0x40e8ff,3.5), head=neon(0xfff2d8,3.2), tail=neon(0xff2010,5);
  const doors=[]; const cars=[];
  let x=0; // x of car front (tip), cars extend towards -x
  function addCar(geo,len,isHead){
    const g=new THREE.Group();g.position.x=-x;root.add(g);
    g.add(new THREE.Mesh(geo,BM));
    // windows (instanced emissive panes) on both sides
    const start=isHead?NOSE+2.5:1.6, count=Math.floor((len-start-1.5)/1.0);
    const wg=new THREE.BoxGeometry(.76,.62,.05);const wi=new THREE.InstancedMesh(wg,warm,count*2);const m4=new THREE.Matrix4();
    for(let i=0;i<count;i++)for(const sd of[-1,1]){m4.makeTranslation(-(start+i*1.0),2.35,sd*1.72);wi.setMatrixAt(i*2+(sd>0?1:0),m4)}g.add(wi);
    // dark band under windows
    // cyan stripe
    const st=new THREE.Mesh(new THREE.BoxGeometry(len-(isHead?NOSE:0),.035,.02),cyan);st.position.set(-(isHead?NOSE:0)-(len-(isHead?NOSE:0))/2,1.62,1.715);g.add(st);const st2=st.clone();st2.position.z=-1.715;g.add(st2);
    // doors (sliding panel + glowing opening) at two positions
    const dxs=isHead?[NOSE+4.5]:[3.6,len-3.6];
    for(const dx of dxs)for(const sd of[-1,1]){
      const inn=new THREE.Mesh(new THREE.BoxGeometry(1.3,2.0,.02),neon(0xffe0b0,1.4));inn.position.set(-dx,1.62,sd*1.7);g.add(inn);
      const pan=new THREE.Mesh(new THREE.BoxGeometry(1.34,2.02,.05),new THREE.MeshStandardMaterial({color:0xd8dfe8,roughness:.25,metalness:.3}));pan.position.set(-dx,1.62,sd*1.70);g.add(pan);
      doors.push({m:pan,x0:-dx});
    }
    // light-streak decals
    {const dm=streakMat(livery);for(const sd of[-1,1]){const pl=new THREE.Mesh(new THREE.PlaneGeometry(len-(isHead?NOSE:0),1.5),dm);pl.position.set(-(isHead?NOSE:0)-(len-(isHead?NOSE:0))/2,2.9,sd*1.725);pl.rotation.y=sd>0?0:Math.PI;g.add(pl)}}
    // bogies
    for(const bx of[4.2,len-4.2]){const b=box(g,3.0,.45,2.2,std(0x0a0a10,.6,.4),-bx,.55,0);}
    // skirt
    box(g,len-1,.3,3.1,std(0x08080c,.7,.3),-len/2,.62,0);
    // pantograph
    if(!isHead&&livery==='white'&&cars.length%3==1){const pb=box(g,2.4,.12,1.5,std(0x222226,.5,.6),-len/2,3.7,0);box(g,.07,1.4,.07,std(0x9aa,.4,.8),-len/2-.5,4.4,0).rotation.z=.5;box(g,.07,1.3,.07,std(0x9aa,.4,.8),-len/2+.1,5.0,0).rotation.z=-.6;box(g,.1,.06,2.2,std(0xaab,.4,.8),-len/2-.15,5.55,0)}
    x+=len+GAP;cars.push(g);return g;
  }
  const headGeo=loft(HEADLEN,{nose:true,pal:P});
  const hg=addCar(headGeo,HEADLEN,true);
  // headlights
  for(const sd of[-1,1]){const l=new THREE.Mesh(new THREE.SphereGeometry(.2,10,8),head);l.position.set(-NOSE*.2-.4,1.15,sd*.55);hg.add(l)}
  const midGeo=loft(MID,{pal:P});
  for(let i=0;i<nMid;i++)addCar(midGeo,MID,false);
  const tailGeo=loft(HEADLEN,{nose:true,pal:P});const tg=addCar(tailGeo,HEADLEN,true);tg.rotation.y=Math.PI;tg.position.x=-(x-GAP)+0;
  // fix tail: its tip points backwards, so place group so tip is at end
  tg.position.x=-(x-GAP);
  const spotL=new THREE.SpotLight(0xfff0d8,0,200,.4,.7,1.6);spotL.position.set(-3,1.4,0);spotL.target.position.set(60,1.0,0);hg.add(spotL);hg.add(spotL.target);
  root.userData={doors,len:x-GAP,spot:spotL,cars};
  return root;
}
export function setDoors(train,open){for(const d of train.userData.doors){d.m.position.x=d.x0-open*1.5}}
