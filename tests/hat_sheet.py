import asyncio,os
from playwright.async_api import async_playwright
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));URL='file://'+R+'/har-bur-archeology-hd.html'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=await b.new_page(viewport={'width':1920,'height':1080})
    await pg.goto(URL);await pg.wait_for_function('window.__ready===true',timeout=60000);await pg.click('#boot');await pg.wait_for_timeout(300)
    heroes=await pg.evaluate("HB.HEROES?HB.HEROES.map(h=>h.id):null")
    print(heroes)
    tiles=[]
    for li in range(5):
      for k in range(3):
        for hi in range(2):
          h=heroes[(li*3+k+hi*5)%len(heroes)]
          await pg.evaluate(f"HB.newGame(0,'{h}');HB.Game.prof.seenTut=true;for(const l in HB.Game.prof.unlocked)HB.Game.prof.unlocked[l]=true;['meso','egypt','india','china','greece'].forEach(l=>HB.Game.prof.unlocked[l]=true);HB.Game.enterLevel({li});HB.UI.close();document.querySelectorAll('.lvCard,#toast>*').forEach(e=>e.remove());const s=HB.HD.sh();s.own['hat{k}']=true;s.hat={k};HB.Dig.p.x=30*32;HB.Dig.p.y=HB.Dig.groundY(HB.Dig.p.x)")
          await pg.wait_for_timeout(250)
          await pg.screenshot(path='/tmp/h.png');im=Image.open('/tmp/h.png').crop((860,330,1060,700));tiles.append(im)
    W=Image.new('RGB',(200*6,370*5))
    for i,t in enumerate(tiles):W.paste(t,((i%6)*200,(i//6)*370))
    W.save(R+'/shots/hd_hat_sheet.png');await b.close()
asyncio.run(main())
