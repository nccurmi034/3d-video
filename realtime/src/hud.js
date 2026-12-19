const NAMES=[['01 / 台北','TAIPEI CENTRAL'],['02 / 信義','XINYI SKYLINE'],['03 / 阿里山','ALISHAN FOREST'],['04 / 日月潭','SUN MOON LAKE'],['05 / 墾丁','KENTING TERMINUS']];
const CY='rgba(90,235,255,',MG='rgba(255,90,190,',AM='rgba(255,190,70,',RD='rgba(255,80,70,';
export function drawHUD(c,o,s){
  const sc_=o.W/1280;const W=1280,H=720;c.save();c.scale(sc_,sc_);c.font='bold 34px "DejaVu Sans Mono",monospace';
  const a=.9;c.lineWidth=2;c.strokeStyle=CY+'.7)';
  for(const [x,y,sx,sy] of[[28,28,1,1],[W-28,28,-1,1],[28,H-28,1,-1],[W-28,H-28,-1,-1]]){c.beginPath();c.moveTo(x,y+sy*34);c.lineTo(x,y);c.lineTo(x+sx*34,y);c.stroke()}
  // speed
  c.fillStyle=CY+a+')';c.textAlign='left';c.fillText(String(Math.round(s.speed)).padStart(3,' '),56,H-70);c.font='17px "DejaVu Sans Mono"';c.fillStyle=CY+'.75)';c.fillText('km/h',152,H-72);c.fillText('SPEED',56,H-102);
  c.strokeStyle=CY+'.5)';c.strokeRect(56,H-50,200,6);c.fillStyle=CY+'.85)';c.fillRect(56,H-50,200*s.speed/238,6);
  // name card (fade in first 2.2s of each scene)
  const [n1,n2]=NAMES[s.k];const fa=Math.min(1,s.tau/.5)*Math.min(1,(3.2-s.tau)/.6);
  if(fa>0){c.globalAlpha=Math.max(0,fa);c.textAlign='left';c.font='bold 48px "Noto Sans CJK TC",sans-serif';c.fillStyle='rgba(255,255,255,.95)';c.fillText(n1.split(' / ')[1],56,118);c.font='16px "DejaVu Sans Mono"';c.fillStyle=MG+'.95)';c.fillText(n1.split(' / ')[0]+' / '+n2,58,146);c.fillStyle='rgba(255,255,255,.7)';c.fillRect(56,60,3,98);c.globalAlpha=1}
  // status
  const st=[];const tau=s.tau,k=s.k;
  if(k===0)st.push(tau<1?['DOORS OPEN',AM]:tau<1.6?['DOORS CLOSING',AM]:['DOORS CLOSED',CY]);
  if(k===2){if(tau>=2.9){st.push([Math.floor(tau*6)%2?'':'IMPACT DETECTED',RD]);st.push(['HULL INTEGRITY 81%',AM])}else if(tau>=2.0)st.push(['THREAT INBOUND',Math.floor(tau*6)%2?RD:AM])}
  if(k===3){if(tau>=1.75&&tau<4){st.push(['SHIELD ONLINE',CY]);st.push([tau>=2.75?'THREAT BLOCKED':'THREAT INBOUND',tau>=2.75?CY:AM])}else if(tau>=4)st.push(['SHIELD STANDBY',CY])}
  if(k===4)st.push(tau>=5.5?['DOORS OPEN',CY]:tau>=4.9?['STOPPED',AM]:['ARRIVING',AM]);
  c.font='bold 22px "DejaVu Sans Mono"';c.textAlign='right';st.reverse().forEach((q,i)=>{if(q[0]){c.fillStyle=q[1]+'.95)';c.fillText(q[0],W-56,H-60-i*30)}});
  c.font='15px "DejaVu Sans Mono"';c.fillStyle=CY+'.6)';c.fillText('N700S  TAIWAN LINE',W-56,H-24-(st.length*30));
  c.restore();
}
