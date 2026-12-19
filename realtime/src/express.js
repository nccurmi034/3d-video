import {THREE as T,box,std,neon,glowTex,canvasTex,clamp,sstep} from './lib.js';

export function express(){
  const train=new T.Group(), pearl=std(0xe4ecf5,.23,.23), ink=std(0x092454,.25,.38),
    black=std(0x121b31,.44,.42), glass=std(0x07152c,.085,.63), trim=std(0x617788,.3,.65);
  const tex=canvasTex(1024,256,c=>{
    c.fillStyle='#173e85';c.font='italic bold 155px Arial';c.fillText('N700',12,180);
    c.fillStyle='#cd8a36';c.font='italic bold 212px Georgia';c.fillText('S',412,190);
    c.fillRect(12,202,510,6);
  });
  const logo=new T.MeshBasicMaterial({map:tex,transparent:true});
  const glow=glowTex();
  for(let i=0;i<8;i++){
    const car=new T.Group(),end=i===0||i===7;
    car.position.x=-25*i;
    if(i===7){car.rotation.y=Math.PI;car.position.x=-199.6}
    train.add(car);
    const profile=(s,a)=>{
      const u=end?clamp(s/13):1, power=.84-.42*u;
      const h=.86+1.12*(1-(1-u)**2)+1.56*sstep(3,10,s)*(end?1:0)+(end?0:1.56);
      const v=.38+.15*(1-u);
      const sign=b=>Math.sign(b)*Math.abs(b)**power;
      return [-s,v+(h-v)*(.5+.5*sign(Math.cos(a))),(.14+1.53*Math.sqrt(1-(1-u)**2))*sign(Math.sin(a))];
    };
    const geo=new T.BufferGeometry(), pos=[],idx=[];
    const N=end?104:2, M=64;
    for(let k=0;k<=N;k++)for(let j=0;j<M;j++){
      const s=k===N?24.6:end?13*(k/(N-1))**1.4:k*12;
      pos.push(...profile(s,2*Math.PI*j/M));
      if(k<N){
        const a=k*M+j,b=k*M+(j+1)%M;
        idx.push(a,a+M,b,b,a+M,b+M);
      }
    }
    for(let j=1;j<M-1;j++)idx.push(0,j,j+1,N*M,N*M+j+1,N*M+j);
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setIndex(idx);geo.computeVertexNormals();
    car.add(new T.Mesh(geo,pearl));
    if(end){
      const cab=new T.Mesh(new T.SphereGeometry(1,48,32),glass);
      cab.scale.set(3.18,.69,1.22);cab.position.set(-7.74,2.62,0);cab.rotation.z=-.279;car.add(cab);
      for(const side of [-1,1]){
        const light=new T.Mesh(new T.SphereGeometry(1,24,16),neon(i?0xff2811:0xffefc2,3));
        light.position.set(-2.55,1.087,.93*side);light.scale.set(.78,.115,.17);
        light.rotation.y=.22*side;light.rotation.z=-.1;car.add(light);
        const halo=new T.Sprite(new T.SpriteMaterial({map:glow,color:i?0xff2611:0xffdb99,opacity:.65,blending:T.AdditiveBlending,depthWrite:false}));
        halo.scale.set(2.5,1.4,1);halo.position.set(-2.2,1.13,side*1.12);car.add(halo);
      }
    }
    const start=end?11:0,len=24.6-start;
    for(const side of [-1,1]){
      for(const [y,h,m] of [[1.27,.32,ink],[1.53,.055,ink],[.78,.09,trim]])
        box(car,len,h,.025,m,-start-len/2,y,side*(y<1?1.561:1.664));
      for(let j=end?16:3;j<22;j++){
        box(car,.82,.81,.073,ink,-j,2.28,side*1.662);
        box(car,.7,.68,.08,glass,-j,2.28,side*1.676);
        box(car,.65,.072,.022,neon(0xffdc9a,.93),-j,2.55,side*1.722);
      }
      for(const j of end?[23.18]:[1.3,23.18]){
        box(car,1.13,2.14,.043,trim,-j,1.88,side*1.665);
        box(car,1.04,2.06,.052,pearl,-j,1.88,side*1.67);
        box(car,.43,.76,.06,glass,-j,2.34,side*1.68);
      }
      if(end){
        const mark=new T.Mesh(new T.PlaneGeometry(3.7,.925),logo);
        mark.position.set(-13.17,2.26,side*1.73);mark.rotation.y=side>0?0:Math.PI;car.add(mark);
      }
    }
    for(const j of end?[11,21]:[3,21]){
      box(car,3.5,.49,2.6,black,-j,.47,0);
      for(const dx of [-1,1])for(const z of [-.76,.76]){
        const wheel=new T.Mesh(new T.CylinderGeometry(.42,.42,.2,20),black);
        wheel.rotation.x=Math.PI/2;wheel.position.set(-j+dx,.42,z);car.add(wheel);
      }
    }
    if(i<7)box(train,.54,2.83,3.06,black,-i*25-24.8,1.94,0);
    if(i===2||i===5){
      box(car,3,.17,1.7,trim,-12,3.58,0);
      for(const sign of [-1,1])box(car,1.67,.082,.12,black,-12,4.56+.46*sign,0).rotation.z=sign*.59;
      box(car,.13,.075,2,black,-11.31,5.5,0);
    }
  }
  return train;
}
