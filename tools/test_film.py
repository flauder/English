import sys
from playwright.sync_api import sync_playwright
from test_life import URL, fake_date, DATES

def page(p, day="2026-12-07", w=400):
    b = p.chromium.launch(args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
    ctx = b.new_context(viewport={"width":w,"height":860})
    ctx.add_init_script(fake_date(day))
    pg = ctx.new_page(); errs=[]
    pg.on("pageerror", lambda e: errs.append("PAGEERROR "+str(e)))
    pg.on("console", lambda m: errs.append("CONSOLE "+m.text) if m.type=="error" and "TUNNEL" not in m.text and "Failed to load" not in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(300); pg.fill("#nm","Imani"); pg.click('[data-a="setName"]'); pg.wait_for_timeout(100)
    return b, pg, errs

def play_episode(pg, shots=None, tag=""):
    for step in range(60):
        info = pg.evaluate("""()=>{if(!FM)return null;const sh=FM.shots[FM.i];return {i:FM.i,n:FM.shots.length,s:sh.s,ans:FM.ans,ok:FM.ok,
          opts:FM.opts?FM.opts.map(o=>o.ok):null,a:sh.a,word:sh.word,bank:FM.bank,words:FM.words,spots:sh.spots,seq:sh.seq}}""")
        if info is None: return "nofm"
        s = info["s"]
        if shots is not None and info["i"] in shots: pg.screenshot(path=f"f_{tag}_{info['i']}_{s}.png")
        if s == "end":
            if shots is not None: pg.wait_for_timeout(300); pg.screenshot(path=f"f_{tag}_end.png", full_page=True)
            return "end"
        if s == "choice":
            k = info["opts"].index(False) if False in info["opts"] else 0
            pg.click(f'[data-a="filmPick"][data-v="{k}"]')
            k = info["opts"].index(True); pg.click(f'[data-a="filmPick"][data-v="{k}"]')
        elif s == "listen":
            k = info["opts"].index(True); pg.click(f'[data-a="filmAns"][data-v="{k}"]')
        elif s in ("tf","read"):
            pg.click(f'[data-a="filmTF"][data-v="{1 if info["a"] else 0}"]')
        elif s == "decode":
            for ch in info["word"]:
                t = next(x for x in info["bank"] if x["t"]==ch and not x.get("u")); t["u"]=1
                pg.click(f'[data-a="filmTile"][data-id="{t["id"]}"]')
            pg.click('[data-a="filmCheck"]')
        elif s == "order":
            for w in info["words"]:
                t = next(x for x in info["bank"] if x["t"]==w and not x.get("u")); t["u"]=1
                pg.click(f'[data-a="filmTile"][data-id="{t["id"]}"]')
            pg.click('[data-a="filmCheck"]')
        elif s == "find":
            pg.wait_for_timeout(50)
            k = [j for j,sp in enumerate(info["spots"]) if sp[2]][0]
            other = [j for j,sp in enumerate(info["spots"]) if not sp[2]][0]
            pg.click('[data-a="filmNext"]') if pg.query_selector('[data-a="filmNext"]') else None
            pg.click(f'[data-a="filmSpot"][data-v="{other}"]')
            pg.click(f'[data-a="filmSpot"][data-v="{k}"]')
        elif s == "routine":
            for m in info["seq"]: pg.click(f'[data-a="filmMove"][data-v="{m}"]')
            pg.click('[data-a="filmDance"]'); pg.wait_for_timeout(100)
        if shots is not None and info["i"] in shots and s not in ("say","narr","title","recap"): pg.screenshot(path=f"f_{tag}_{info['i']}_{s}_fb.png")
        pg.click('[data-a="filmNext"]')
        if pg.evaluate("()=>FM&&!FM.typed&&![\"end\",\"find\",\"routine\"].includes(FM.shots[FM.i].s)"): pg.click('[data-a="filmNext"]')
    return "loop"

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv)>1 else "all"
    with sync_playwright() as p:
        if mode in ("all","eps"):
            b, pg, errs = page(p)
            pg.screenshot(path="f_home.png", full_page=True)
            pg.click('nav.tabs [data-v="adv"]'); pg.wait_for_timeout(150); pg.screenshot(path="f_adv.png", full_page=True)
            res=[]
            for i in range(12):
                pg.evaluate(f"()=>{{const F=filmState();if({i}>1)F.doneOn[{i-1}]='2000-01-01';save()}}")
                pg.evaluate(f"()=>A.filmPlay({{v:'{i}'}})")
                r = play_episode(pg, shots=set(range(0,14)) if i in (0,3,9) else None, tag=f"e{i}")
                res.append(r)
            print("episodes:", res, pg.evaluate("()=>[Object.keys(S.film.done).length,S.film.clues.length,S.coins,S.lifetime,arcade().tok]"))
            print("errors:", errs[:6]); b.close()
        if mode in ("all","games"):
            b, pg, errs = page(p)
            pg.click('nav.tabs [data-v="games"]'); pg.wait_for_timeout(100); pg.screenshot(path="f_games.png", full_page=True)
            pg.click('[data-a="mlPlay"]'); pg.wait_for_timeout(200); pg.screenshot(path="f_ml.png", full_page=True)
            for q in range(12):
                st = pg.evaluate("()=>ML.state")
                if st!="ask": break
                if q==2: pg.click('[data-a="mlFifty"]'); pg.click('[data-a="mlAud"]'); pg.click('[data-a="mlPhone"]'); pg.screenshot(path="f_ml_jokers.png", full_page=True)
                k = pg.evaluate("()=>ML.qs[ML.i].ans")
                if q==6: k=(k+1)%4 if not pg.evaluate(f"()=>ML.hidden.includes({(k+1)%4})") else (k+2)%4
                pg.click(f'[data-a="mlPick"][data-v="{k}"]'); pg.wait_for_timeout(1900)
                st = pg.evaluate("()=>ML.state")
                if st=="reveal": pg.wait_for_timeout(1700); st=pg.evaluate("()=>ML.state")
                if st=="right": pg.click('[data-a="mlNext"]')
            pg.screenshot(path="f_ml_end.png", full_page=True); print("ML end", pg.evaluate("()=>[ML.state,ML.i,S.coins]"))
            pg.click('[data-a="mlQuit"]'); pg.click('[data-a="cgPlay"]'); pg.wait_for_timeout(2500)
            pg.mouse.move(200,600); pg.wait_for_timeout(1500); pg.screenshot(path="f_catch.png", full_page=True)
            pg.evaluate("()=>{CG.left=0.01}"); pg.wait_for_timeout(300); pg.screenshot(path="f_catch_end.png", full_page=True)
            print("catch", pg.evaluate("()=>[CG&&CG.score,CG&&CG.coins,arcade().tok]"))
            pg.click('[data-a="cgQuit"]'); pg.click('nav.tabs [data-v="home"]'); pg.click('[data-a="chestOpen"]'); pg.wait_for_timeout(1000); pg.screenshot(path="f_chest.png", full_page=True)
            pg.evaluate("()=>{S.lifetime=(S.lifetime||0)+5000;save()}"); pg.click('[data-a="go"][data-v="home"]'); pg.wait_for_timeout(200); pg.screenshot(path="f_grand.png", full_page=True)
            print("view", pg.evaluate("()=>V.name"))
            pg.click('[data-a="grandSeen"]'); pg.click('[data-a="gate"]'); pg.fill("#pin1","1234"); pg.fill("#pin2","1234"); pg.click('[data-a="pinSet"]'); pg.wait_for_timeout(100); pg.screenshot(path="f_parent.png", full_page=True)
            pg.click('[data-a="grandReset"]'); print("after reset", pg.evaluate("()=>[grandProg(),grand().won,grand().hist.length]"))
            pg.click('nav.tabs [data-v="life"]'); pg.click('[data-a="lifeSetRole"][data-v="student"]'); pg.click('[data-a="lifeStart"]'); pg.wait_for_timeout(200)
            for _ in range(3):
                if pg.query_selector('[data-a="lifeTF"]'): pg.click('[data-a="lifeTF"][data-v="1"]')
                elif pg.query_selector('[data-a="lifePick"]'): pg.click('[data-a="lifePick"][data-v="0"]')
                pg.screenshot(path=f"f_life_{_}.png", full_page=True)
                if pg.query_selector('[data-a="lifeNext"]'): pg.click('[data-a="lifeNext"]')
            print("errors:", errs[:6]); b.close()
