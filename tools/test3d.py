import sys
from playwright.sync_api import sync_playwright
from test_life import URL, fake_date
import os
# chemin vers three.min.js r128 (npm i three@0.128.0)
THREE = open(os.environ.get("THREE_JS","node_modules/three/build/three.min.js")).read()
def page(p, day="2026-12-07"):
    b = p.chromium.launch(args=["--no-sandbox","--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist","--enable-unsafe-swiftshader"])
    ctx = b.new_context(viewport={"width":400,"height":860})
    ctx.add_init_script(fake_date(day))
    ctx.route("**/three.min.js", lambda r: r.fulfill(status=200, content_type="application/javascript", body=THREE))
    pg = ctx.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("PAGEERROR "+str(e)))
    pg.on("console", lambda m: errs.append(m.type.upper()+" "+m.text) if m.type in("error","warning") and "Failed to load" not in m.text and "TUNNEL" not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    return b, pg, errs
if __name__=="__main__":
    with sync_playwright() as p:
        b,pg,errs=page(p)
        print("THREE", pg.evaluate("()=>typeof THREE!=='undefined'"), "init", pg.evaluate("()=>e3Init()"))
        pg.fill("#nm","Imani"); pg.click('[data-a="setName"]'); pg.wait_for_timeout(1500)
        pg.screenshot(path="t3_home.png"); pg.screenshot(path="t3_home_full.png", full_page=True)
        pg.evaluate("()=>A.go({v:'studio3'})"); pg.wait_for_timeout(800)
        for m in ["salute","cartwheel","roll","backflip","splitleap","final"]:
            pg.click(f'[data-a="chAdd"][data-v="{m}"]'); pg.wait_for_timeout(60)
        pg.wait_for_timeout(500); pg.screenshot(path="t3_studio.png", full_page=True)
        pg.click('[data-a="chPlay"]')
        for k,ms in enumerate([2500,1200,1500,1500,1500,1800]):
            pg.wait_for_timeout(ms); pg.screenshot(path=f"t3_play_{k}.png")
        pg.wait_for_timeout(9000); pg.screenshot(path="t3_judge.png", full_page=True)
        print("judge", pg.evaluate("()=>CH.judge&&CH.judge.tot"))
        for app,mv in [("beam",["beamwalk","beamturn","handstand","dismount"]),("bars",["swing","giant","barhand","barsout"]),("stage",["plie","pirouette","jete","curtsy"])]:
            pg.click(f'[data-a="chApp"][data-v="{app}"]'); pg.wait_for_timeout(300)
            pg.click('[data-a="chClear"]') if pg.query_selector('[data-a="chClear"]') else None
            for m in mv: pg.click(f'[data-a="chAdd"][data-v="{m}"]')
            pg.click('[data-a="chPlay"]'); pg.wait_for_timeout(5200); pg.screenshot(path=f"t3_{app}.png")
            pg.click('[data-a="chStop"]')
        pg.evaluate("()=>A.go({v:'lifeWardrobe'})"); pg.wait_for_timeout(600); pg.screenshot(path="t3_ward.png")
        pg.evaluate("()=>A.go({v:'coach'})"); pg.wait_for_timeout(600); pg.screenshot(path="t3_coach.png")
        pg.evaluate("()=>A.filmPlay({v:'0'})"); pg.click('[data-a="filmNext"]'); pg.click('[data-a="filmNext"]'); pg.click('[data-a="filmNext"]'); pg.wait_for_timeout(900); pg.screenshot(path="t3_film.png")
        print("cache", pg.evaluate("()=>E3.cache.size"))
        print("\n".join(errs[:12])); b.close()
