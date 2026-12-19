import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
export {THREE, mergeGeometries};
export function rng(seed){let a=seed>>>0;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const sstep=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const lerp=(a,b,t)=>a+(b-a)*t;
export const ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
export function std(color,rough=.5,metal=0,extra={}){return new THREE.MeshStandardMaterial({color,roughness:rough,metalness:metal,...extra})}
export function neon(color,k=3){const c=new THREE.Color(color).multiplyScalar(k);return new THREE.MeshBasicMaterial({color:c,toneMapped:false})}
export function box(g,w,h,d,mat,x=0,y=0,z=0){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);m.position.set(x,y,z);g.add(m);return m}
export function canvasTex(w,h,draw,rep=null){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping}return t}
export function glowTex(){return canvasTex(128,128,(x,w,h)=>{const g=x.createRadialGradient(w/2,h/2,0,w/2,h/2,w/2);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.55)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,w,h)})}
export function windowTex(pal,seed,dens=.5){const R=rng(seed);return canvasTex(256,512,(x,w,h)=>{x.fillStyle='#000';x.fillRect(0,0,w,h);const cw=16,ch=16;for(let j=0;j<h/ch;j++)for(let i=0;i<w/cw;i++){if(i==0&&j==0)continue;if(R()<dens){const c=pal[(R()*pal.length)|0];x.fillStyle=c;x.globalAlpha=.55+R()*.45;x.fillRect(i*cw+3,j*ch+3,cw-6,ch-6)}}x.globalAlpha=1},true)}
// merged city: returns Mesh
export function city(R,count,area,hr,pal,seed,exclude=null,wr=[10,26]){const geos=[];for(let n=0;n<count;n++){const w=wr[0]+R()*(wr[1]-wr[0]),d=wr[0]+R()*(wr[1]-wr[0]),h=hr[0]+Math.pow(R(),1.6)*(hr[1]-hr[0]);const x=area[0]+R()*(area[1]-area[0]),z=area[2]+R()*(area[3]-area[2]);if(exclude&&exclude(x,z))continue;const g=new THREE.BoxGeometry(w,h,d);g.translate(x,h/2+(area[4]||0),z);const uv=g.attributes.uv;for(let f=0;f<6;f++){for(let v=0;v<4;v++){const i=f*4+v;if(f==2||f==3){uv.setXY(i,.01,.01)}else{const wd=(f<2)?d:w;uv.setXY(i,uv.getX(i)*wd/56,uv.getY(i)*h/128)}}}geos.push(g)}
const geo=mergeGeometries(geos);const tex=windowTex(pal,seed);const mat=new THREE.MeshStandardMaterial({color:0x0b0b14,roughness:.5,metalness:.3,emissive:0xffffff,emissiveMap:tex,emissiveIntensity:1.6});return new THREE.Mesh(geo,mat)}
