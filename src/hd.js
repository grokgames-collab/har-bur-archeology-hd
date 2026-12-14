'use strict';
/* ===== Har-Bur Archeology HD: basecamp store, cash, multi-shovels, master brush, dynamite, jeep, hats, one-time tips ===== */
/* Economy (see notes/HD.md). A site holds ~25,000 soil/sand blocks ($1) and ~2,500 stone/rock/brick blocks ($5): about $37,500 in all.
   Everything in the store together costs ~$33,000 (~88% of a whole site), so owning it all means digging out almost the entire site. */
const PAY_SOIL=1, PAY_STONE=5;
const PRICES={hat:30,brush2:900,epic:1500,jeep:3000,legendary:4500,mythic:9000,dynamite:14000};
const SHOVELS=[{id:'shovel',name:'Shovel',w:1,icon:'tool_shovel'},{id:'epic',name:'Epic Shovel',w:2,icon:'item_epic'},{id:'legendary',name:'Legendary Shovel',w:3,icon:'item_legendary'},{id:'mythic',name:'Mythic Shovel',w:5,icon:'item_mythic'}];
const SHOP_ITEMS=[
  {id:'brush2',name:'Master Brush',icon:'item_brush2',desc:'Brushes twice as fast. Lifts finds out in half the time.'},
  {id:'epic',name:'Epic Shovel',icon:'item_epic',desc:'Digs 2 blocks at a time.'},
  {id:'jeep',name:'Expedition Jeep',icon:'jeep',desc:'Drive the surface (F). Falls into a hole? The wheels fold flat and rockets lift you out.'},
  {id:'legendary',name:'Legendary Shovel',icon:'item_legendary',desc:'Digs 3 blocks at a time.'},
  {id:'mythic',name:'Mythic Shovel',icon:'item_mythic',desc:'Digs 5 blocks at a time.'},
  {id:'dynamite',name:'Dynamite ×3',icon:'item_dynamite',desc:'One-time buy, 3 sticks (T). Each blasts a 25-block radius. Artifacts caught in it crack and are re-buried!'}];
const HATS={meso:['Royal Gold Headdress','Babylonian Felt Cap','Reed Sun Hat'],egypt:['Nemes Headdress','Double Crown','Scarab Pith Helmet'],
  india:['Saffron Turban','Mughal Crown Cap','Marigold Sun Hat'],china:['Scholar’s Winged Hat','Bamboo Farmer Hat','Phoenix Crown'],greece:['Golden Laurel Wreath','Corinthian Helmet','Petasos Travel Hat']};
/* [width × head width, how far the hat sinks over the head (fraction of hat height), x nudge (fraction of head width)] */
const HATFIT={meso_0:[1.05,.42,0],meso_1:[.92,.5,-.04],meso_2:[1.55,.3,0],egypt_0:[1.2,.62,-.06],egypt_1:[.95,.3,-.04],egypt_2:[1.3,.42,0],
  india_0:[1.12,.5,-.04],india_1:[1.0,.45,0],india_2:[1.5,.36,0],china_0:[1.45,.45,0],china_1:[1.65,.28,0],china_2:[1.05,.3,0],
  greece_0:[1.08,.7,0],greece_1:[1.18,.78,-.04],greece_2:[1.55,.32,0]};
const JEEPNAME={meso:'Lapis Ziggurat Jeep',egypt:'Golden Scarab Jeep',india:'Saffron Paisley Jeep',china:'Red Dragon Jeep',greece:'Aegean Meander Jeep'};
const JW=132, SHOP_X=40.6*TS, SHOP_W=150, JEEP_LOT=45.6*TS, DYN_R=25, FUSE=3;
const HD={
  /* ---------- per-site store state (lives in the level state, so it resets on every new site) ---------- */
  sh(st=Dig.st){if(!st)return null;if(!st.shop)st.shop={cash:0,earned:0,own:{},hat:-1,dyn:0,sel:'shovel',jeepX:null};return st.shop},
  owns(id){const s=this.sh();return!!(s&&s.own[id])},
  shovels(){return SHOVELS.filter(s=>s.id==='shovel'||this.owns(s.id))},
  shovel(){const s=this.sh(),id=s&&s.sel;return SHOVELS.find(x=>x.id===id&&(id==='shovel'||this.owns(id)))||SHOVELS[0]},
  cycleShovel(dir){const L=this.shovels();if(L.length<2){Dig.tip('oneShovel','Buy a bigger shovel at the base-camp store, then switch with ↑ ↓.');return}
    const i=L.indexOf(this.shovel()),n=L[(i+dir+L.length)%L.length];this.sh().sel=n.id;Game.setTool('shovel',true);SFX.sfx('click');UI.updTools();UI.flashShovel()},
  pay(t,x,y){const s=this.sh();if(!s)return;const v=t===T_SOIL?PAY_SOIL:PAY_STONE;s.cash+=v;s.earned+=v;this.pop(x,y,v)},
  pops:[],
  pop(x,y,v){const now=Dig.st?Dig.st.time:0;const q=this.pops.find(q=>now-q.t0<.45&&Math.abs(q.x-x)<70&&Math.abs(q.y0-y)<70);if(q){q.v+=v;q.t=0}else this.pops.push({x,y,y0:y,v,t:0,t0:now})},
  buy(id){const s=this.sh();if(!s)return false;const hat=/^hat(\d)$/.exec(id);const price=hat?PRICES.hat:PRICES[id];
    if(s.own[id]){return false}
    if(s.cash<price){SFX.sfx('deny');return false}
    s.cash-=price;s.own[id]=true;SFX.sfx('buy');
    if(id==='dynamite')s.dyn=3;
    if(id==='jeep')this.parkJeep(JEEP_LOT);
    if(['epic','legendary','mythic'].includes(id)){s.sel=id;Game.setTool('shovel',true)}
    if(hat)s.hat=+hat[1];
    UI.updTools();Game.autosave();return true},
  grantAll(){const s=this.sh();['brush2','epic','legendary','mythic','jeep','dynamite','hat0','hat1','hat2'].forEach(k=>s.own[k]=true);s.dyn=3;s.sel='mythic';if(s.hat<0)s.hat=0;
    const p=Dig.p,onTop=p.y<=Dig.groundY(p.x)+2;this.parkJeep(onTop&&!this.J.on?clamp(p.x+p.face*90,JEEP_LOT-200,WW*TS-200):JEEP_LOT);Game.setTool('shovel',true);UI.updTools()},
  /* ---------- multi-square shovel: a strip across the dig direction ---------- */
  shovelArea(tx,ty){const w=this.shovel().w,p=Dig.p,dx=tx*TS+TS/2-p.x,dy=ty*TS+TS/2-(p.y-Dig.PH/2);const hor=Math.abs(dx)>=Math.abs(dy);
    const offs=w===1?[0]:w===2?(hor?[0,-1]:[0,p.face]):w===3?[0,-1,1]:[0,-1,1,-2,2];
    return offs.map(o=>hor?[tx,ty+o]:[tx+o,ty])},
  diggableBy(x,y){if(x<=1||x>=WW-2||y<0||y>=WH-2)return false;const t=Dig.tileAt(x,y);return(t===T_SOIL||t===T_BRICK)&&!Dig.campPad(x,y)},
  /* ---------- dynamite ---------- */
  dyns:[],booms:[],flash:0,
  lightStick(){const s=this.sh(),p=Dig.p;if(!s||!s.own.dynamite)return;if(this.J.on){Dig.tip('dynJeep','Hop out of the jeep (F) before lighting dynamite.');return}
    if(s.dyn<=0){UI.toast('No dynamite left — that was your last stick at this site.');return}
    s.dyn--;this.dyns.push({x:p.x+p.face*10,y:p.y,vy:0,t:FUSE});SFX.sfx('fuse');Dig.tip('dynRun','Fuse lit! Run — the blast clears 25 blocks in every direction.','bad');UI.updTools();Game.autosave()},
  explode(cx,cy){
    const D=Dig,st=D.st,tx=Math.floor(cx/TS),ty=Math.floor((cy-4)/TS),R=DYN_R,R2=R*R;
    const hit=[];
    for(const a of st.arts)if((a.s==='b'||a.s==='e')&&(a.x-tx)**2+(a.y-ty)**2<=R2)hit.push(a);
    let n=0;
    for(let y=Math.max(0,ty-R);y<=Math.min(WH-3,ty+R);y++)for(let x=Math.max(2,tx-R);x<=Math.min(WW-3,tx+R);x++){
      if((x-tx)**2+(y-ty)**2>R2)continue;const i=y*WW+x,t=D.tiles[i];if(t<2||t===T_BED||D.campPad(x,y))continue;D.tiles[i]=T_DUG;n++}
    /* artifacts in the blast crack and are re-buried elsewhere, well outside the crater */
    for(const a of hit){a.s='x';const s=D.randomSpot([[tx,ty,R+4],[Math.floor(D.p.x/TS),Math.floor(D.p.y/TS),20]],7);a.x=s[0];a.y=s[1];a.s='b';D.tiles[a.y*WW+a.x]=T_SOIL;st.stats.mishaps++;st.score=Math.max(0,st.score-150)}
    D.rebuildHints();D.mmDirty=true;
    /* blast fx: fireball, smoke, debris, sparks, shockwave, flash, shake, sound */
    const col=D.L.soil[1][0];
    for(let k=0;k<150;k++){const a=Math.random()*6.283,v=120+Math.random()*1050;D.parts.push({x:cx,y:cy-10,vx:Math.cos(a)*v,vy:Math.sin(a)*v-120,g:260,life:.55+Math.random()*.8,t:0,s:30+Math.random()*70,c:['#fff1c0','#ffc04a','#ff7a1e','#e0451a'][k%4],k:'fire'})}
    for(let k=0;k<90;k++){const a=Math.random()*6.283,v=60+Math.random()*520;D.parts.push({x:cx+(Math.random()-.5)*160,y:cy-10+(Math.random()-.5)*120,vx:Math.cos(a)*v,vy:Math.sin(a)*v-90,g:-30,life:2.2+Math.random()*2.4,t:0,s:45+Math.random()*90,c:'#3a2c22',k:'smoke'})}
    for(let k=0;k<160;k++){const a=Math.random()*6.283,v=150+Math.random()*900;D.parts.push({x:cx,y:cy-8,vx:Math.cos(a)*v,vy:Math.sin(a)*v-260,g:1100,life:1.2+Math.random()*1.4,t:0,s:2.5+Math.random()*6,c:shade(col,(Math.random()-.5)*.5),k:'chunk'})}
    for(let k=0;k<60;k++){const a=Math.random()*6.283,v=200+Math.random()*700;D.parts.push({x:cx,y:cy-10,vx:Math.cos(a)*v,vy:Math.sin(a)*v-120,g:500,life:.4+Math.random()*.6,t:0,s:1.6+Math.random()*1.6,c:'#fff3c0',k:'spark'})}
    this.booms.push({x:cx,y:cy-10,t:0});this.flash=1;D.cam.shake=34;SFX.sfx('boom');
    const p=D.p,d=Math.hypot(p.x-cx,p.y-cy)/TS;if(d<R&&!this.J.on){const k=1-d/R;p.vx+=Math.sign(p.x-cx||1)*520*k;p.vy=Math.min(p.vy,-520*k);p.climb=false;p.ground=false}
    if(this.J.on||this.J.x!=null){const dj=Math.hypot(this.J.x-cx,this.J.y-cy)/TS;if(dj<R){this.J.vy=Math.min(this.J.vy,-380*(1-dj/R));this.J.air=true}}
    if(hit.length)setTimeout(()=>{SFX.sfx('bury');UI.toast(`BOOM! ${hit.length} artifact${hit.length>1?'s':''} caught in the blast cracked and slipped away — re-buried somewhere else in the site. (−${150*hit.length})`,'bad')},500);
    Game.autosave();return{cleared:n,hit:hit.length}},
  updateDyn(dt){
    for(const d of this.dyns){d.t-=dt;const gy=Dig.groundY(d.x,d.y-6);if(d.y<gy){d.vy+=1400*dt;d.y=Math.min(gy,d.y+d.vy*dt)}else{d.y=gy;d.vy=0}
      if(Math.random()<dt*40)Dig.parts.push({x:d.x+5,y:d.y-17,vx:(Math.random()-.5)*90,vy:-60-Math.random()*90,g:300,life:.25+Math.random()*.25,t:0,s:1.2+Math.random(),c:'#ffe28a',k:'spark'});
      d.fz=(d.fz||0)+dt;if(d.fz>.18){d.fz=0;SFX.sfx('fizz')}
      if(d.t<=0){d.done=true;this.explode(d.x,d.y)}}
    this.dyns=this.dyns.filter(d=>!d.done);
    for(const b of this.booms)b.t+=dt;this.booms=this.booms.filter(b=>b.t<1.1);
    if(this.flash>0)this.flash=Math.max(0,this.flash-dt*1.6);
    for(const q of this.pops)q.t+=dt;this.pops=this.pops.filter(q=>q.t<1.1)},
  /* ---------- jeep ---------- */
  J:{x:null,y:0,vx:0,vy:0,on:false,mode:'drive',wf:0,rot:0,tilt:0,susp:0,sv:0,face:1,air:false,thrust:0,airT:0,landT:0,rk:0},
  jm(){return(window.HDMETA&&HDMETA.jeep[Dig.L.id])||{w:556,h:424,wheels:[[108,342,82],[452,340,83]],r:82}},
  jsc(){return JW/this.jm().w},
  parkJeep(x){const J=this.J;J.x=x;J.y=Dig.groundY(x);J.vx=J.vy=0;J.mode='drive';J.wf=0;J.air=false;J.tilt=0;const s=this.sh();if(s)s.jeepX=x},
  wheelX(i){const M=this.jm(),sc=this.jsc();return this.J.x+this.J.face*(M.wheels[i][0]*sc-JW/2)},
  /* first solid surface under px, searching from a little above `ref` (so 1-tile steps are climbable) */
  gAt(px,ref){return Dig.groundY(px,ref-TS*1.15)},
  /* natural (undug) surface height under a world x */
  natY(px){return Dig.surf[clamp(Math.floor(px/TS),0,WW-1)]*TS},
  rimY(){const J=this.J;return Math.min(this.natY(this.wheelX(0)),this.natY(this.wheelX(1)),this.natY(J.x))},
  bodyHit(x,y){const x0=Math.floor((x-JW*.46)/TS),x1=Math.floor((x+JW*.46)/TS),y0=Math.floor((y-JW*.42)/TS),y1=Math.floor((y-TS*.6)/TS);
    for(let ty=y0;ty<=y1;ty++)for(let tx=x0;tx<=x1;tx++)if(Dig.solidAt(tx,ty))return true;return false},
  nearJeep(){const J=this.J,p=Dig.p;return J.x!=null&&this.owns('jeep')&&Math.abs(p.x-J.x)<JW*.62&&Math.abs(p.y-J.y)<TS*1.6},
  toggleJeep(){const J=this.J,p=Dig.p;if(!this.owns('jeep'))return;
    if(J.on){if(J.mode!=='drive'||J.air){Dig.tip('jeepLand','Land first — you can hop out once the wheels are back on the ground.');return}
      J.on=false;p.x=clamp(J.x-J.face*(JW*.5+12),2*TS+12,(WW-2)*TS-12);p.y=Dig.groundY(p.x,J.y-TS*2);if(Dig.boxHit(p.x,p.y))p.x=J.x;p.y=Dig.groundY(p.x,J.y-TS*2);p.vx=p.vy=0;SFX.sfx('door');const s=this.sh();s.jeepX=J.x;Game.autosave();return}
    if(!this.nearJeep()){Dig.tip('jeepFar','Walk up to your jeep and press F to drive it.');return}
    J.on=true;J.face=p.face;p.climb=false;SFX.sfx('engine');Dig.tip('jeepHow','Driving! A/D to drive. Fall into a hole and the wheels fold flat and the rockets fire — hold W or Space for extra thrust. F to hop out.','good')},
  updateJeep(dt){
    const J=this.J,D=Dig,k=D.keys;if(J.x==null)return;
    const M=this.jm(),sc=this.jsc();
    const want=J.on&&!D.paused?((k.KeyD||k.ArrowRight)?1:0)-((k.KeyA||k.ArrowLeft)?1:0):0;
    if(want)J.face=want;
    const top=J.mode==='hover'?320:290;J.vx=lerp(J.vx,want*top,Math.min(1,dt*(want?2.6:J.mode==='hover'?1.6:3.2)));
    const wr=J.face>0?[0,1]:[1,0];
    /* horizontal move with wall check (a wall taller than one step stops the jeep) */
    let nx=clamp(J.x+J.vx*dt,2*TS+JW/2,(WW-2)*TS-JW/2);
    const edge=nx+Math.sign(J.vx||J.face)*JW*.47,gE=this.gAt(edge,J.y);
    if(Math.abs(J.vx)>1&&(gE<J.y-TS*1.1||this.bodyHit(nx,J.y-(J.mode==='hover'?2:TS*.95+2)))){nx=J.x;J.vx=0}
    J.x=nx;
    const xr=this.wheelX(0),xf=this.wheelX(1),gR=this.gAt(xr,J.y),gF=this.gAt(xf,J.y),gMid=this.gAt(J.x,J.y),g=Math.min(gR,gF);
    if(J.mode==='drive'){
      if(J.y<g-1||J.vy<0){J.air=true;J.vy+=1700*dt;J.y+=J.vy*dt;if(J.y>=g&&J.vy>=0){if(J.vy>380){J.sv-=J.vy*.06;SFX.sfx('thud');D.dust(J.x,J.y,8)}J.y=g;J.vy=0;J.air=false}}
      else{J.y=g<J.y?lerp(J.y,g,Math.min(1,dt*18)):g;J.vy=0;J.air=false}
      /* fell into a dig hole: wheels fold flat and the rockets take over */
      const holeR=gR>this.natY(xr)+TS*.9,holeF=gF>this.natY(xf)+TS*.9;
      if(J.air){J.airT+=dt;if((holeR&&holeF&&J.y>Math.max(this.natY(xr),this.natY(xf))+TS*.5)||(J.airT>.35&&holeR&&holeF)){J.mode='hover';J.landT=0;SFX.sfx('rocket');if(J.on)D.tip('jeepHover','Hover mode! Rockets fire to lift you back up to the surface.','good')}}
      else J.airT=0;
      J.rot+=J.vx*dt/(M.r*sc);
    }else{ /* hover */
      const rim=this.rimY()-8,boost=J.on&&(k.KeyW||k.Space||k.ArrowUp),below=J.y-rim;
      let th=below>0?clamp(2050+below*10,2050,2800):below>-TS*2.5?clamp(1700+below*30,0,1700):0;if(boost)th=Math.max(th,2400);
      if(J.y<rim-TS*3)th=0;
      if(!boost&&gR-J.y<18&&gF-J.y<18&&gR-J.y>=0)th=Math.min(th,1100); // firm ground right below: settle down onto it
      J.thrust=lerp(J.thrust,th/2400,Math.min(1,dt*8));
      J.vy+=(1700-th)*dt;J.vy*=Math.pow(.25,dt);J.vy=clamp(J.vy,-380,520);
      let ny=J.y+J.vy*dt;
      if(J.vy<0&&this.bodyHit(J.x,ny-2)){ny=J.y;J.vy=0}
      if(J.vy>0&&ny>=g){ny=g;J.vy=0}
      J.y=ny;
      /* land once both wheels have firm ground right under them at rim height */
      const firm=Math.abs(gR-J.y)<6&&Math.abs(gF-J.y)<6&&Math.abs(gMid-J.y)<TS*1.2&&gR<=this.natY(xr)+TS*.9&&gF<=this.natY(xf)+TS*.9;
      J.landT=firm?J.landT+dt:0;
      if(J.landT>.2){J.mode='drive';J.air=false;J.vy=0;J.y=g;J.thrust=0;SFX.sfx('thud')}
      J.rk+=dt;if(J.rk>.11&&J.thrust>.15){J.rk=0;SFX.sfx('rocketBurst',J.thrust)}
      /* flames + smoke from the folded wheels */
      if(J.thrust>.05)for(let i=0;i<2;i++){const wx=this.wheelX(i),wy=J.y-(M.h-M.wheels[i][1])*sc+M.wheels[i][2]*sc*.35;
        for(let n=0;n<2;n++)D.parts.push({x:wx+(Math.random()-.5)*14,y:wy+4,vx:(Math.random()-.5)*50,vy:220+Math.random()*260*J.thrust,g:-200,life:.18+Math.random()*.2,t:0,s:5+Math.random()*7*J.thrust,c:['#fff4c8','#ffc04a','#ff7a1e'][n%3],k:'fire'});
        if(Math.random()<.5)D.parts.push({x:wx,y:wy+12,vx:(Math.random()-.5)*60,vy:60+Math.random()*80,g:-60,life:1+Math.random(),t:0,s:10+Math.random()*12,c:'#5a4a40',k:'smoke'})}
    }
    J.wf=clamp(J.wf+(J.mode==='hover'?dt*3:-dt*3),0,1);
    /* body tilt + spring suspension */
    const lft=xr<xf,tt=J.mode==='drive'&&!J.air?Math.atan2(lft?gF-gR:gR-gF,Math.abs(xf-xr)||1):0;J.tilt=lerp(J.tilt,clamp(tt,-.35,.35),Math.min(1,dt*8));
    const bump=J.mode==='drive'&&!J.air?Math.sin(J.x*.21)*Math.min(1,Math.abs(J.vx)/200)*1.1:Math.sin(Dig.st.time*5)*1.2;
    J.sv+=(-J.susp*90-J.sv*9)*dt;J.susp+=J.sv*dt;J.bump=bump;
    if(J.on){const p=D.p;p.x=J.x;p.y=J.y-M.h*sc*.4;p.vx=J.vx;p.vy=J.vy;p.face=J.face;p.ground=!J.air&&J.mode==='drive';p.climb=false}
    if(J.mode==='drive'&&!J.air&&Math.abs(J.vx)>30&&Math.random()<dt*10)D.dust(this.wheelX(0),J.y-2,1);
    J.eng=(J.eng||0)+dt;if(J.on&&J.eng>.16&&J.mode==='drive'){J.eng=0;SFX.sfx('motor',Math.min(1,Math.abs(J.vx)/290))}
  },
  /* ---------- one-time tips (shown once ever: localStorage + the save) ---------- */
  seen:null,
  tipSeen(key){if(!this.seen)this.seen=new Set(Store.get('harburhd_tips')||[]);return this.seen.has(key)||!!(Game.prof&&Game.prof.tips&&Game.prof.tips[key])},
  markTip(key){if(!this.seen)this.seen=new Set(Store.get('harburhd_tips')||[]);this.seen.add(key);Store.set('harburhd_tips',[...this.seen]);if(Game.prof){Game.prof.tips=Game.prof.tips||{};Game.prof.tips[key]=1}},
  /* ---------- sand cheat: walking up to an exposed artifact collects it ---------- */
  sandCollect(){const st=Dig.st;if(!st||!st.sandMode||UI.modalOpen)return;const p=Dig.p,cx=p.x,cy=p.y-Dig.PH/2;
    for(const a of st.arts){if(a.s!=='e')continue;const d=Math.hypot(a.x*TS+TS/2-cx,a.y*TS+TS/2-cy)/TS;if(d<1.35){Dig.collect(a);return}}},
  reset(){this.dyns=[];this.booms=[];this.flash=0;this.pops=[];Object.assign(this.J,{x:null,on:false,mode:'drive',wf:0,vx:0,vy:0,air:false,thrust:0,airT:0,landT:0,tilt:0,susp:0,sv:0});
    const s=this.sh();if(s&&s.own.jeep)this.parkJeep(s.jeepX!=null?s.jeepX:JEEP_LOT)}
};
