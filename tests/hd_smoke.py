import asyncio,sys
from playwright.async_api import async_playwright
URL='file:///workspace/har-bur-archeology-hd/har-bur-archeology-hd.html'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--autoplay-policy=no-user-gesture-required'])
    pg=await b.new_page(viewport={'width':1920,'height':1080});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
    await pg.goto(URL);await pg.wait_for_function('window.__ready===true',timeout=60000);await pg.click('#boot');await pg.wait_for_timeout(800)
    await pg.screenshot(path='shots/s_title.png')
    await pg.evaluate("HB.newGame(0,'amara');HB.Game.prof.seenTut=true;HB.Game.enterLevel(0);HB.UI.close()");await pg.wait_for_timeout(4500)
    await pg.evaluate("HB.tp(38,HB.Dig.surf[38]-0);HB.Dig.p.y=HB.Dig.groundY(HB.Dig.p.x)");await pg.wait_for_timeout(1200)
    await pg.screenshot(path='shots/s_camp.png')
    await pg.evaluate("HB.Dig.st.shop.cash=20000;HB.HD.grantAll()");await pg.wait_for_timeout(800)
    await pg.screenshot(path='shots/s_jeep_parked.png')
    print('errors',errs[:5])
    await b.close()
asyncio.run(main())
