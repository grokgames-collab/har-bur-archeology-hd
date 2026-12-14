#!/usr/bin/env python3
"""Har-Bur Archeology HD feature tests: cash, store, per-site resets, multi-shovels, master brush, dynamite, jeep, hats,
walk cycle, one-time hints, cheats (indianajones / sand), no high scores after cheats. Screenshots at 1920x1080 -> shots/hd_*.png"""
import asyncio, os, json, sys
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL='file://'+os.path.join(R,'har-bur-archeology-hd.html'); SH=os.path.join(R,'shots'); os.makedirs(SH,exist_ok=True)
res=[]
def check(name,ok,info=''):
    res.append((name,bool(ok)));print(('PASS ' if ok else 'FAIL ')+name+('' if ok else f' — {info}'),flush=True)
SETUP_FLAT="""(lv,x0,x1,y0,y1)=>{const D=HB.Dig;for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)D.tiles[y*360+x]=2;}"""
async def boot(b,lv=0,hero='amara',slot=0):
    pg=await b.new_page(viewport={'width':1920,'height':1080});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL);await pg.wait_for_function('window.__ready===true',timeout=60000);await pg.click('#boot');await pg.wait_for_timeout(400)
    await pg.evaluate(f"HB.newGame({slot},'{hero}');HB.Game.prof.seenTut=true;HB.Game.enterLevel({lv});HB.UI.close()");await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelectorAll('.lvCard').forEach(e=>e.remove())")
    return pg,errs
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg,errs=await boot(b,0)
    # ---------- title ----------
    t=await pg.evaluate("document.title"); check('document title is "Har-Bur Archeology HD"',t=='Har-Bur Archeology HD',t)
    await pg.evaluate("HB.Game.title()");await pg.wait_for_timeout(300)
    lt=await pg.evaluate("document.querySelector('.logoTxt').textContent+' '+document.querySelector('.logoHD').textContent")
    check('title screen reads "Har-Bur Archeology HD"',lt=='Har-Bur Archeology HD',lt)
    await pg.screenshot(path=SH+'/hd_title.png')
    await pg.evaluate("HB.Game.enterLevel(0);HB.UI.close();document.querySelectorAll('.lvCard').forEach(e=>e.remove())");await pg.wait_for_timeout(200)
    # ---------- prices ----------
    P=await pg.evaluate("HB.PRICES")
    check('store prices climb: Master Brush < Epic < Legendary < Mythic shovel',P['brush2']<P['epic']<P['legendary']<P['mythic'],P)
    check('dynamite is the most expensive item; hats cost $30',P['dynamite']==max(P.values()) and P['hat']==30,P)
    site=await pg.evaluate("(()=>{const t=HB.Dig.tiles;let v=0;for(const x of t){if(x===2)v+=1;else if(x===3||x===4)v+=5}return v})()")
    allp=sum(v for k,v in P.items() if k!='hat')+3*P['hat']
    check('grind: Epic→Mythic shovels cost ≥35% of a whole site, everything ≤ one site',(P['epic']+P['legendary']+P['mythic'])>=.35*site and allp<=site,(site,allp))
    # ---------- cash: $1 soil, $5 rock/brick ----------
    r=await pg.evaluate("""(()=>{const D=HB.Dig,s=HB.HD.sh();const x=70,y=D.surf[70];
      for(let yy=y;yy<y+6;yy++)for(let xx=66;xx<76;xx++)D.tiles[yy*360+xx]=2;
      D.tiles[y*360+71]=2;D.tiles[y*360+72]=3;D.tiles[y*360+73]=4;
      HB.tp(69,y);D.p.y=y*32;D.st.arts.forEach(a=>{if(Math.abs(a.x-71)<6&&Math.abs(a.y-y)<6){a.x=300;a.y=80}});D.rebuildHints();
      const c0=s.cash;HB.Game.setTool('shovel');HB.aim(70,y);HB.digFor(3);const c1=s.cash;
      HB.Game.setTool('pick');HB.tp(70,y);D.p.y=y*32;HB.aim(72,y);D.tiles[y*360+71]=1;HB.digFor(4);const c2=s.cash;
      HB.tp(71,y);D.p.y=y*32;HB.aim(73,y);HB.digFor(4);const c3=s.cash;
      return{soil:c1-c0,rock:c2-c1,brick:c3-c2,earned:s.earned,hud:document.querySelector('#hCash')?1:0}})()""")
    check('digging a soil/sand block pays $1',r['soil']==1,r)
    check('digging a stone/rock block pays $5 and mud-brick pays $5',r['rock']==5 and r['brick']==5,r)
    await pg.wait_for_timeout(400)
    hud=await pg.evaluate("document.querySelector('#hCash').textContent")
    check('HUD shows a cash counter',hud.startswith('$'),hud)
    # ---------- store: proximity, UI, buying ----------
    await pg.evaluate("HB.tp(20,HB.Dig.surf[20]);HB.Dig.p.y=HB.Dig.groundY(HB.Dig.p.x)");await pg.wait_for_timeout(150)
    await pg.keyboard.press('b');await pg.wait_for_timeout(250)
    check('B far from the trading post does not open the store',not await pg.evaluate("HB.UI.modalOpen"))
    await pg.evaluate("HB.Dig.p.x=HB.SHOP_X;HB.Dig.p.y=HB.Dig.groundY(HB.Dig.p.x);HB.Dig.cam.x=HB.Dig.p.x;HB.HD.sh().cash=2000");await pg.wait_for_timeout(300)
    await pg.screenshot(path=SH+'/hd_camp_store.png')
    await pg.keyboard.press('b');await pg.wait_for_timeout(400)
    r=await pg.evaluate("({open:HB.UI.modalOpen,items:document.querySelectorAll('.sItem').length,hats:document.querySelectorAll('.hatI').length,txt:document.querySelector('#mbox').innerText})")
    check('store UI opens at the trading post with 6 items + 3 hats',r['open'] and r['items']==9 and r['hats']==3,r)
    check('store lists prices',all(f"${v:,}" in r['txt'] for k,v in P.items()),r['txt'][:300])
    await pg.screenshot(path=SH+'/hd_store_ui.png')
    r=await pg.evaluate("(()=>{const s=HB.HD.sh();const a=HB.HD.buy('legendary');const c=s.cash;const b=HB.HD.buy('epic');return{a,b,cash:s.cash,c,own:{...s.own},sel:s.sel}})()")
    check('cannot buy what you cannot afford; buying deducts the price',(not r['a']) and r['b'] and r['cash']==2000-P['epic'] and r['own'].get('epic') and r['sel']=='epic',r)
    await pg.evaluate("HB.UI.close()")
    # persists in the save for that site
    r=await pg.evaluate("(()=>{HB.Game.save();const d=JSON.parse(localStorage.getItem('harburhd_slot0'));return d.levels.meso.shop})()")
    check('purchases and cash are stored in the save for that site',r and r['own'].get('epic') and r['cash']==2000-P['epic'],r)
    # reset on a new site, back again on return
    await pg.evaluate("HB.Game.prof.unlocked.egypt=true;HB.Game.enterLevel(1);HB.UI.close()");await pg.wait_for_timeout(200)
    r=await pg.evaluate("({own:HB.HD.owns('epic'),cash:HB.HD.sh().cash,shovel:HB.HD.shovel().id})")
    check('entering the next site: gear and cash start fresh (must rebuy)',(not r['own']) and r['cash']==0 and r['shovel']=='shovel',r)
    await pg.evaluate("HB.Game.enterLevel(0);HB.UI.close()");await pg.wait_for_timeout(200)
    r=await pg.evaluate("({own:HB.HD.owns('epic'),cash:HB.HD.sh().cash})")
    check('returning to the first site restores what was bought there',r['own'] and r['cash']==2000-P['epic'],r)
    await pg.evaluate("document.querySelectorAll('.lvCard').forEach(e=>e.remove())")
    # ---------- shovel switching: arrows + wheel; arrows no longer climb ----------
    await pg.evaluate("(()=>{const s=HB.HD.sh();s.own.legendary=true;s.own.mythic=true;s.sel='shovel';HB.Game.setTool('pick')})()")
    seq=[]
    for k in ['ArrowUp','ArrowUp','ArrowUp','ArrowUp','ArrowDown']:
        await pg.keyboard.press(k);seq.append(await pg.evaluate("HB.HD.shovel().id"))
    check('↑/↓ arrows cycle owned shovels (and pick up the shovel)',seq==['epic','legendary','mythic','shovel','mythic'] and await pg.evaluate("HB.Dig.tool")=='shovel',seq)
    await pg.mouse.move(900,500);await pg.mouse.wheel(0,120);await pg.wait_for_timeout(100)
    w=await pg.evaluate("HB.HD.shovel().id");check('mouse wheel cycles shovels while holding a shovel',w=='legendary',w)
    tag=await pg.evaluate("document.querySelector('.tool[data-tool=shovel] .tn').textContent");check('HUD shovel slot shows the selected shovel',tag.startswith('Legendary'),tag)
    r=await pg.evaluate("""(()=>{const D=HB.Dig,x=90;for(let y=0;y<96;y++)D.tiles[y*360+x]=y>=94?5:y<D.surf[x]?0:(y<D.surf[x]+6?1:2);HB.tp(x,D.surf[x]+5);D.p.y=(D.surf[x]+6)*32;
      for(let i=0;i<10;i++)D.updatePlayer(1/60);const y0=D.p.y;D.keys={ArrowUp:true};for(let i=0;i<30;i++)D.updatePlayer(1/60);const y1=D.p.y;D.keys={KeyW:true};for(let i=0;i<30;i++)D.updatePlayer(1/60);const y2=D.p.y;D.keys={};return{y0,y1,y2}})()""")
    check('↑ arrow no longer climbs; W climbs trench walls',abs(r['y1']-r['y0'])<2 and r['y2']<r['y1']-20,r)
    # ---------- multi-square shovels ----------
    MULTI="""(id,dir)=>{const D=HB.Dig,s=HB.HD.sh();s.own[id]=true;s.sel=id;HB.Game.setTool('shovel',true);
      const by=40,bx=150;for(let y=by-8;y<=by+8;y++)for(let x=bx-8;x<=bx+8;x++)D.tiles[y*360+x]=2;
      D.st.arts.forEach(a=>{if(Math.abs(a.x-bx)<12&&Math.abs(a.y-by)<12){a.x=320;a.y=85}});D.rebuildHints();
      let tx,ty;if(dir==='h'){for(let y=by-2;y<by;y++)for(let x=bx-3;x<bx;x++)D.tiles[y*360+x]=1;for(let x=bx-3;x<bx;x++)D.tiles[by*360+x]=2;HB.tp(bx-2,by);D.p.y=by*32;D.p.face=1;tx=bx;ty=by-1}
      else{for(let y=by-3;y<by;y++)for(let x=bx-1;x<=bx+1;x++)D.tiles[y*360+x]=1;HB.tp(bx,by);D.p.y=by*32;D.p.face=1;tx=bx;ty=by}
      const before=D.tiles.slice();HB.aim(tx,ty);HB.digFor(2.5);let n=0,cells=[];for(let i=0;i<D.tiles.length;i++)if(before[i]>=2&&D.tiles[i]===1){n++;cells.push([i%360,(i/360)|0])}return{n,cells}}"""
    for id,w in [('epic',2),('legendary',3),('mythic',5)]:
        rh=await pg.evaluate(f"({MULTI})('{id}','h')");rv=await pg.evaluate(f"({MULTI})('{id}','v')")
        check(f'{id} shovel digs {w} blocks at once (horizontal and vertical digging)',rh['n']==w and rv['n']==w,(rh,rv))
    r=await pg.evaluate("""(()=>{const D=HB.Dig,s=HB.HD.sh();s.sel='mythic';const by=40,bx=150;for(let y=by-8;y<=by+8;y++)for(let x=bx-8;x<=bx+8;x++)D.tiles[y*360+x]=2;
      for(let y=by-3;y<by;y++)for(let x=bx-1;x<=bx+1;x++)D.tiles[y*360+x]=1;const a=D.st.arts.find(q=>q.s==='b');a.x=bx+2;a.y=by;D.rebuildHints();
      HB.tp(bx,by);D.p.y=by*32;const m0=D.st.stats.mishaps;HB.aim(bx,by);HB.digFor(2.5);return{moved:a.x!==bx+2||a.y!==by,s:a.s,mis:D.st.stats.mishaps-m0}})()""")
    check('a big shovel that hits an artifact cracks it and it is re-buried elsewhere',r['moved'] and r['s']=='b' and r['mis']==1,r)
    # ---------- master brush ----------
    r=await pg.evaluate("(()=>{const D=HB.Dig,s=HB.HD.sh();s.own.brush2=false;const a=D.digTime('brush',2);s.own.brush2=true;const b=D.digTime('brush',2);s.own.brush2=false;return[a,b]})()")
    check('Master Brush brushes twice as fast',abs(r[1]*2-r[0])<1e-9,r)
    # ---------- walk cycle frames + hat on the sprite in all poses ----------
    SPY="""()=>{if(window.__spy)return;window.__spy=[];const o=CanvasRenderingContext2D.prototype.drawImage;CanvasRenderingContext2D.prototype.drawImage=function(im,...a){if(window.__spyOn)window.__spy.push({src:im.src?im.src.slice(-40):'',sx:a[0],n:a.length});return o.call(this,im,...a)}}"""
    await pg.evaluate(SPY)
    r=await pg.evaluate("""(()=>{const D=HB.Dig,s=HB.HD.sh();s.own.hat0=true;s.hat=0;const hat=PIC.hat_meso_0.src.slice(-40),hero=PIC['hero_'+D.hero.id].src.slice(-40);
      const x=110;for(let y=0;y<94;y++){D.tiles[y*360+x]=y<D.surf[x]?0:2;D.tiles[y*360+x+1]=y<D.surf[x]?0:2;D.tiles[y*360+x+2]=y<D.surf[x]?0:2}
      HB.tp(x,D.surf[x]);D.p.y=D.surf[x]*32;D.p.ground=true;const frames=new Set();let hatWalk=0;
      for(let i=0;i<40;i++){D.p.vx=180;D.p.walk+=0.21;window.__spy=[];window.__spyOn=1;Render.draw(1/60);window.__spyOn=0;
        for(const c of window.__spy){if(c.src===hero&&c.n===8)frames.add(Math.round(c.sx/200));if(c.src===hat)hatWalk++}}
      D.p.vx=0;const pose=k=>{window.__spy=[];window.__spyOn=1;Render.draw(1/60);window.__spyOn=0;return window.__spy.some(c=>c.src===hat)};
      const idle=pose();D.p.ground=false;D.p.vy=-200;const jump=pose();D.p.ground=true;D.p.vy=0;D.p.climb=true;const climb=pose();D.p.climb=false;D.p.cheer=1;const cheer=pose();D.p.cheer=0;
      const tx=x+1,ty=D.surf[x];D.tiles[(ty-1)*360+tx]=0;HB.aim(tx,ty);D.mouse.down=true;D.tool='pick';const dig=pose();D.mouse.down=false;
      return{frames:[...frames].sort((a,b)=>a-b),hatWalk,idle,jump,climb,cheer,dig}})()""")
    check('walking plays the 4-frame stepping-legs cycle (frames 12-15)',all(f in r['frames'] for f in [12,13,14,15]),r['frames'])
    check('purchased hat renders on the hero while walking, idle, jumping, climbing, digging and cheering',r['hatWalk']>=30 and r['idle'] and r['jump'] and r['climb'] and r['cheer'] and r['dig'],r)
    await pg.evaluate("(()=>{const D=HB.Dig;HB.tp(28,D.surf[28]);D.p.y=D.groundY(D.p.x);D.p.face=1;D.keys={KeyD:true}})()")
    await pg.wait_for_timeout(330);await pg.evaluate("document.querySelector('#toast').innerHTML=''")
    await pg.screenshot(path=SH+'/hd_walk_hat.png')
    await pg.evaluate("HB.Dig.keys={}")
    # ---------- dynamite ----------
    r=await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,s=HD.sh(),st=D.st;s.own.dynamite=true;s.dyn=3;const x=200,y=D.surf[200]+20;
      for(let yy=y-30;yy<=y+30;yy++)for(let xx=x-32;xx<=x+32;xx++)if(yy>=D.surf[xx]&&yy<94)D.tiles[yy*360+xx]=2;
      for(let yy=y-3;yy<y;yy++)D.tiles[yy*360+x]=1;HB.tp(x,y);D.p.y=y*32;
      let bed0=0;for(const v of D.tiles)if(v===5)bed0++;const a=st.arts.find(q=>q.s==='b');a.x=x+10;a.y=y-2;D.tiles[a.y*360+a.x]=2;const m0=st.stats.mishaps,cash0=s.cash;
      HD.lightStick();const n1=s.dyn;const dd=HD.dyns[0];HB.tp(x-40,D.surf[x-40]);D.p.y=D.groundY(D.p.x);
      for(let i=0;i<200&&HD.dyns.length;i++)HD.updateDyn(1/60);
      const cx=Math.floor(dd.x/32),cy=Math.floor((dd.y-4)/32);let inside=0,insideDug=0,ring=0,ringSolid=0;
      for(let yy=0;yy<96;yy++)for(let xx=0;xx<360;xx++){const d2=(xx-cx)**2+(yy-cy)**2,t=D.tiles[yy*360+xx];if(d2<=625&&xx>1&&xx<358&&yy<94&&!D.campPad(xx,yy)){inside++;if(t<2)insideDug++}
        if(d2>=29*29&&d2<=31*31&&yy>=D.surf[xx]&&yy<94&&xx>1&&xx<358&&Math.abs(xx-x)<33&&Math.abs(yy-y)<31){ring++;if(t>=2)ringSolid++}}
      const ad=Math.hypot(a.x-cx,a.y-cy);let bed=0;for(const v of D.tiles)if(v===5)bed++;bed-=bed0;
      return{n1,inside,insideDug,ring,ringSolid,ad,as:a.s,mis:st.stats.mishaps-m0,cashGain:s.cash-cash0,bed,flash:HD.flash>0,booms:HD.booms.length}})()""")
    check('dynamite: one stick used per blast (3 sticks)',r['n1']==2,r)
    check('dynamite clears every block within a 25-block radius (not bedrock / camp)',r['insideDug']==r['inside'] and r['bed']==0,r)
    check('blocks just outside the radius survive',r['ring']>0 and r['ringSolid']==r['ring'],r)
    check('an artifact caught in the blast cracks and is re-buried outside the crater',r['ad']>25 and r['as']=='b' and r['mis']>=1,r)
    check('blasted blocks pay no cash (no farming with dynamite)',r['cashGain']==0,r)
    check('blast plays its effects (flash + shockwave)',r['flash'] and r['booms']==1,r)
    # screenshot a blast mid-explosion near the surface
    await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,x=120;HB.tp(x-9,D.surf[x-9]);D.p.y=D.groundY(D.p.x);HD.dyns.push({x:x*32,y:(D.surf[x]+3)*32,vy:0,t:0.05});D.cam.x=x*32;D.cam.y=(D.surf[x]+2)*32})()""")
    await pg.wait_for_timeout(150);await pg.evaluate("document.querySelector('#toast').innerHTML=''")
    await pg.screenshot(path=SH+'/hd_dynamite_blast.png')
    await pg.wait_for_timeout(1600)
    r=await pg.evaluate("(()=>{const HD=HB.HD,s=HD.sh();s.dyn=0;const before=HD.dyns.length;HD.lightStick();return HD.dyns.length-before})()")
    check('no more blasts after the 3 sticks are used',r==0,r)
    # ---------- jeep ----------
    r=await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,s=HD.sh();s.cash=5000;s.own.jeep=false;HD.J.x=null;const ok=HD.buy('jeep');
      for(let x=58;x<=66;x++)for(let y=0;y<D.surf[x]+12;y++)D.tiles[y*360+x]=y<D.surf[x]?0:1;
      for(let x=48;x<58;x++)for(let y=0;y<96;y++)D.tiles[y*360+x]=y<D.surf[x]?0:(y<94?2:5);
      for(let x=67;x<80;x++)for(let y=0;y<96;y++)D.tiles[y*360+x]=y<D.surf[x]?0:(y<94?2:5);
      D.p.x=HD.J.x;D.p.y=HD.J.y;HD.toggleJeep();return{ok,on:HD.J.on,x:HD.J.x}})()""")
    check('jeep can be bought and entered with F at the jeep',r['ok'] and r['on'],r)
    r=await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,J=HD.J;D.keys={KeyD:true};const log=[];let rot0=J.rot,maxWf=0,maxTh=0,hover=false,landed=false,minY=1e9,dug=0;
      const t0=D.tiles.slice();D.mouse.down=true;
      for(let i=0;i<900;i++){D.update(1/60);if(J.mode==='hover'){hover=true;maxWf=Math.max(maxWf,J.wf);maxTh=Math.max(maxTh,J.thrust);minY=Math.min(minY,J.y)}if(hover&&J.mode==='drive'&&J.x>67*32){landed=true;break}}
      D.mouse.down=false;D.keys={};for(let i=0;i<D.tiles.length;i++)if(t0[i]!==D.tiles[i])dug++;
      return{hover,maxWf,maxTh,landed,x:J.x/32,y:J.y/32,rot:J.rot-rot0,dug,rim:HD.natY(J.x)/32}})()""")
    check('jeep wheels spin while driving',abs(r['rot'])>3,r)
    check('falling into a dig hole switches to hover mode: wheels fold horizontal + rockets fire',r['hover'] and r['maxWf']>.95 and r['maxTh']>.3,r)
    check('rockets lift the jeep out and it lands back on the surface on the far side',r['landed'] and abs(r['y']-r['rim'])<1.05,r)
    check('the jeep cannot dig',r['dug']==0,r)
    # screenshots: driving + rocket mode
    await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,J=HD.J;HD.parkJeep(52*32);J.on=true;J.face=1;J.vx=200;D.keys={KeyD:true}})()""")
    await pg.wait_for_timeout(420);await pg.evaluate("HB.Dig.keys={};document.querySelector('#toast').innerHTML=''")
    await pg.screenshot(path=SH+'/hd_jeep_driving.png')
    await pg.evaluate("""(()=>{const D=HB.Dig,HD=HB.HD,J=HD.J;J.x=62*32;J.y=(D.surf[62]+4)*32;J.mode='hover';J.wf=1;J.thrust=1;J.vx=0;J.vy=-120;J.on=true})()""")
    await pg.wait_for_timeout(380);await pg.evaluate("document.querySelector('#toast').innerHTML=''")
    await pg.screenshot(path=SH+'/hd_jeep_rocket.png')
    r=await pg.evaluate("(()=>{const HD=HB.HD,J=HD.J;HB.Dig.keys={KeyD:true};for(let i=0;i<900&&!(J.mode==='drive'&&J.x>68*32);i++)HB.Dig.update(1/60);HB.Dig.keys={};for(let i=0;i<60;i++)HB.Dig.update(1/60);const a=J.mode;HD.toggleJeep();return{a,on:J.on}})()")
    check('F hops out of the jeep once it has landed',r['a']=='drive' and not r['on'],r)
    # ---------- one-time hints ----------
    r=await pg.evaluate("""(()=>{localStorage.removeItem('harburhd_tips');HB.HD.seen=null;HB.Game.prof.tips={};const D=HB.Dig;const box=document.querySelector('#toast');box.innerHTML='';
      const tx=10,ty=D.surf[10];HB.tp(9,ty);D.p.y=ty*32;for(let k=0;k<4;k++){HB.aim(tx,ty);HB.digFor(.2)}const n=[...box.children].filter(c=>/camp/i.test(c.textContent)).length;
      return{n,stored:(JSON.parse(localStorage.getItem('harburhd_tips'))||[]).length,prof:Object.keys(HB.Game.prof.tips).length}})()""")
    check('a dig hint pops up only once even when triggered repeatedly',r['n']==1 and r['stored']>=1 and r['prof']>=1,r)
    r=await pg.evaluate("""(()=>{const box=document.querySelector('#toast');box.innerHTML='';HB.HD.seen=null;const a=HB.Dig.tip('Bedrock — nothing older than this down here!');const b=HB.Dig.tip('Bedrock — nothing older than this down here!');return{a,b,n:box.children.length}})()""")
    check('the same hint never repeats (tracked in localStorage + save)',r['a'] and not r['b'] and r['n']==1,r)
    # ---------- cheats ----------
    await pg.evaluate("HB.Game.enterLevel(1);HB.UI.close();document.querySelectorAll('.lvCard').forEach(e=>e.remove())");await pg.wait_for_timeout(200)
    m0=await pg.evaluate("SFX.S.muted")
    await pg.keyboard.type('IndianaJones',delay=35);await pg.wait_for_timeout(300)
    r=await pg.evaluate("(()=>{const s=HB.HD.sh();return{own:Object.keys(s.own).filter(k=>s.own[k]).sort(),dyn:s.dyn,sel:s.sel,ch:!!HB.Dig.st.cheated,scr:HB.Game.scr,cash:s.cash,muted:SFX.S.muted,toast:document.querySelector('#toast').innerText}})()")
    check('typing "indianajones" in a dig unlocks every store item for this site',r['own']==sorted(['brush2','epic','legendary','mythic','jeep','dynamite','hat0','hat1','hat2']) and r['dyn']==3 and r['sel']=='mythic',r)
    check('"indianajones" shows a toast, keeps you in the dig, and its letters did not toggle mute',('indianajones' in r['toast'].lower()) and r['scr']=='dig' and r['muted']==m0,r)
    await pg.evaluate("HB.Game.levels()");await pg.wait_for_timeout(200)
    await pg.click('#code');await pg.keyboard.type('sand',delay=30);await pg.wait_for_timeout(200)
    check('cheat words typed into a text box are ignored',await pg.evaluate("!HB.Game.prof.levels.meso.sandMode"))
    await pg.fill('#code','');await pg.evaluate("document.activeElement.blur()")
    await pg.evaluate("HB.Game.enterLevel(0);HB.UI.close();document.querySelectorAll('.lvCard').forEach(e=>e.remove())");await pg.wait_for_timeout(200)
    S0=await pg.evaluate("localStorage.getItem('harburhd_scores')")
    await pg.keyboard.type('SAND',delay=35);await pg.wait_for_timeout(400)
    r=await pg.evaluate("""(()=>{const D=HB.Dig,st=D.st;let earth=0,pad=0,bed=0;for(let y=0;y<96;y++)for(let x=0;x<360;x++){const t=D.tiles[y*360+x];if(t===2||t===3||t===4){if(D.campPad(x,y))pad++;else earth++}if(t===5)bed++}
      const left=st.arts.filter(a=>a.s==='b').length,exp=st.arts.filter(a=>a.s==='e').length;return{earth,pad,bed,left,exp,sand:!!st.sandMode,ch:!!st.cheated,toast:document.querySelector('#toast').innerText}})()""")
    check('typing "sand" removes all diggable earth but keeps bedrock and the camp ground',r['earth']==0 and r['pad']>0 and r['bed']>700,r)
    check('"sand" exposes every artifact that was still buried',r['left']==0 and r['exp']>0 and r['sand'],r)
    await pg.wait_for_timeout(500)
    a=await pg.evaluate("(()=>{const D=HB.Dig,E=D.st.arts.filter(q=>q.s==='e');let a=E[0],bn=-1;for(const c of E){const n=E.filter(o=>Math.abs(o.x-c.x-6)<12&&o.y>=c.y-3&&o.y<c.y+11).length;if(n>bn&&c.x>60){bn=n;a=c}}HB.tp(a.x-4,a.y+1);D.p.y=(a.y+1)*32;D.cam.x=D.p.x;D.cam.y=D.p.y;return{x:a.x,y:a.y,i:a.i}})()")
    await pg.wait_for_timeout(500)
    await pg.screenshot(path=SH+'/hd_sand_cheat.png')
    r=await pg.evaluate(f"(()=>{{const D=HB.Dig,a=D.st.arts.find(q=>q.i==={a['i']});D.p.x={a['x']}*32+16;D.p.y=({a['y']}+1)*32;if(!HB.UI.modalOpen)D.update(1/60);return{{s:D.st.arts.filter(q=>q.s==='f').length?'f':a.s,card:HB.UI.modalOpen&&!!document.querySelector('.artCard')}}}})()")
    check('after "sand", walking up to an artifact collects it (no breaking) and shows its card',r['s']=='f' and r['card'],r)
    await pg.evaluate("HB.UI.close()")
    # cheats never write high scores
    r=await pg.evaluate("""(()=>{const st=HB.Game.levelState(0);HB.Game.initials(0,99999,0,0);const note=!!document.querySelector('.cheatNote');document.querySelector('#iGo').click();return{note,scr:HB.Game.scr}})()""")
    S1=await pg.evaluate("localStorage.getItem('harburhd_scores')")
    check('a dig that used a cheat never writes to the high-score table',r['note'] and S1==S0,(r,S0,S1))
    check('no JS errors during HD tests',not errs,errs[:4])
    await b.close()
  n=sum(ok for _,ok in res);print(f'{n}/{len(res)} passed');sys.exit(0 if n==len(res) else 1)
asyncio.run(main())
