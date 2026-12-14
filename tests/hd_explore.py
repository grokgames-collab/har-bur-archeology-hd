import asyncio,sys,json
from playwright.async_api import async_playwright
URL='file:///workspace/har-bur-archeology-hd/har-bur-archeology-hd.html'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=await b.new_page(viewport={'width':1920,'height':1080});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.goto(URL);await pg.wait_for_function('window.__ready===true',timeout=60000);await pg.click('#boot');await pg.wait_for_timeout(500)
    await pg.evaluate("HB.newGame(0,'liam');HB.Game.prof.seenTut=true;HB.Game.enterLevel(4);HB.UI.close()");await pg.wait_for_timeout(4300)
    # a hole east of camp
    await pg.evaluate("""(()=>{const D=HB.Dig;for(let x=62;x<=67;x++)for(let y=D.surf[x];y<D.surf[x]+7;y++)D.tiles[y*360+x]=1;D.st.shop.cash=3000;HB.HD.buy('jeep');HB.tp(46,D.surf[46]);D.p.y=D.groundY(D.p.x)})()""")
    await pg.wait_for_timeout(500)
    await pg.keyboard.press('f');await pg.wait_for_timeout(300)
    print(await pg.evaluate("({on:HB.HD.J.on,x:HB.HD.J.x/32})"))
    await pg.keyboard.down('d')
    log=[]
    for i in range(40):
      await pg.wait_for_timeout(100)
      s=await pg.evaluate("(()=>{const J=HB.HD.J;return{x:+(J.x/32).toFixed(2),y:+(J.y/32).toFixed(2),m:J.mode,wf:+J.wf.toFixed(2),th:+J.thrust.toFixed(2),air:J.air}})()")
      log.append(s)
      if s['m']=='hover' and s['wf']>0.9 and s['th']>.3 and not any(l.get('shot') for l in log):
        await pg.keyboard.up('d');await pg.screenshot(path='shots/x_hover.png');log[-1]['shot']=1;await pg.keyboard.down('d')
    await pg.keyboard.up('d')
    for l in log: print(l)
    await pg.wait_for_timeout(1500)
    print(await pg.evaluate("(()=>{const J=HB.HD.J;return{x:J.x/32,y:J.y/32,m:J.mode}})()"))
    await pg.screenshot(path='shots/x_after.png')
    print('errors',errs[:5])
    await b.close()
asyncio.run(main())
