import {THREE,lerp,ease,clamp,sstep} from './lib.js';
const v=(a,b,t)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t),lerp(a[2],b[2],t)];
const X1=(s)=>s.trainX;
export function shotsFor(k,tau,x,ctx){
  const P=(t0,t1)=>ease(clamp((tau-t0)/(t1-t0)));const tx=(t)=>ctx.s.trainX(t);
  const door1=x-31.1, car3=x-78.5;
  if(k===0){
    if(tau<1.8){const e=P(0,1.8);return{pos:v([188,1.7,-8.6],[196,1.7,-8.6],e),look:[door1+8,1.9,0],fov:36}}
    if(tau<3.0){const e=P(1.8,3.0);return{pos:v([x+18,4,-22],[x+16,16,-26],e),look:[x-60,2,0],fov:34}}
    if(tau<4.2){return{pos:[tx(3.0)+44,1.3,-6.8],look:[tx(3.0)+26,2.4,0],fov:27}}
    const e=P(4.2,6);return{pos:v([x-95,14,20],[x-85,11,17],e),look:[x+25,0.5,2],fov:36}
  }
  if(k===1){
    if(tau<1.6)return{pos:[70,2.4,-10],look:[0,3,4.6],fov:32};
    if(tau<2.8){const e=P(1.6,2.8);return{pos:v([x+46,-4,-26],[x+30,-2,-24],e),look:[x-55,3,2],fov:42}}
    if(tau<4.2){const e=P(2.8,4.2);return{pos:v([x-40,36,-44],[x-30,28,-30],e),look:[x+40,0,4.6],fov:34}}
    const e=P(4.2,6);return{pos:[x+52,3.2-e,-14],look:[x,1.6,0],fov:30}
  }
  if(k===2){
    if(tau<1.6)return{pos:[70,2.0,-9],look:[0,3,4.6],fov:32};
    const hx=ctx.fx.hit?ctx.fx.hit[0]:x-78;
    if(tau<4.2){const e=P(1.6,4.2);return{pos:v([hx+46,6,-30],[hx+30,4.4,-24],e),look:[hx,2.6,-1.5],fov:v([36,0,0],[30,0,0],e)[0]}}
    if(tau<5.0){const e=P(4.2,5);return{pos:[x-78+12,3.2,-14],look:[x-78,2.6,-1.8],fov:36}}
    return{pos:[x-110,10,16],look:[x+30,2.5,2],fov:36}
  }
  if(k===3){
    if(tau<1.6)return{pos:[70,2.0,-9],look:[0,3,4.6],fov:32};
    if(tau<2.6){const e=P(1.6,2.6);return{pos:v([x+36,1.5,-16],[x+30,1.8,-14],e),look:[x-40,3,0],fov:36}}
    if(tau<4.3){const e=P(2.6,4.3);return{pos:v([x-60,9,-34],[x-80,11,-30],e),look:[x-92,3,0],fov:40}}
    if(tau<5.2)return{pos:[x+40,12,-22],look:[x-30,1,0],fov:32};
    return{pos:[x+60,1.4,-8],look:[x-60,2.4,0],fov:30}
  }
  if(tau<1.6)return{pos:[70,2.2,-9],look:[0,3,4.6],fov:32};
  if(tau<2.8){const e=P(1.6,2.8);return{pos:v([x+60,5,26],[x+40,5,22],e),look:[x-80,3,0],fov:34}}
  if(tau<4.2)return{pos:[x-46,2.6,6],look:[x+50,3,0],fov:30};
  if(tau<5.4)return{pos:[x+10,2.5,-6.4],look:[x-36,2.3,0],fov:40};
  const e=P(5.4,6);return{pos:v([x-18,2.0,-8],[x-22,1.8,-6],e),look:[x-31,1.9,0],fov:36};
}
