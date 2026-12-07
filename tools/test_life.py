import sys, json, asyncio, random
from playwright.sync_api import sync_playwright

import os, pathlib
URL = (pathlib.Path(__file__).resolve().parent.parent / "dist" / "english-champion.html").as_uri()
DATES = {1:"2026-12-07",2:"2026-12-08",3:"2026-12-09",4:"2026-12-10",5:"2026-12-11",6:"2026-12-12",0:"2026-12-13"}
SHOTS = "--shots" in sys.argv

def fake_date(day):
    return """(()=>{const R=Date,start=R.now(),fixed=new R('%sT10:00:00').getTime();
    class F extends R{constructor(...a){if(a.length===0)super(fixed+(R.now()-start));else super(...a)}static now(){return fixed+(R.now()-start)}}
    window.Date=F;})();""" % day

def run_day(p, role, dow, mistakes=0.15, shots=False, seed=1):
    random.seed(seed)
    b = p.chromium.launch(args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width":400,"height":860}, device_scale_factor=1)
    ctx.add_init_script(fake_date(DATES[dow]))
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.on("console", lambda m: errs.append("CONSOLE " + m.text) if m.type == "error" else None)
    pg.goto(URL)
    pg.wait_for_timeout(400)
    pg.fill("#nm", "Imani")
    pg.click('[data-a="setName"]')
    pg.wait_for_timeout(150)
    if shots: pg.screenshot(path=f"shot_home_{role}_{dow}.png", full_page=True)
    pg.click('nav.tabs [data-v="life"]')
    pg.wait_for_timeout(150)
    if shots and role=="student": pg.screenshot(path=f"shot_chooser.png", full_page=True)
    pg.click(f'[data-a="lifeSetRole"][data-v="{role}"]')
    pg.wait_for_timeout(150)
    if shots: pg.screenshot(path=f"shot_hub_{role}_{dow}.png", full_page=True)
    pg.click('[data-a="lifeStart"]')
    pg.wait_for_timeout(200)
    kinds = []
    for step in range(20):
        info = pg.evaluate("""()=>{const p=lifePlan();if(!p)return null;const sc=p.scenes[p.i];return {i:p.i,n:p.scenes.length,done:p.done,kind:sc.kind,key:sc.key,ans:sc.ans,opts:sc.opts,truth:sc.truth,seq:sc.seq,
           cmds:sc.cmds,items:sc.items,target:sc.target,slot:sc.slot,sents:sc.sents,qs:LR&&LR.qs?LR.qs:null,view:V.name}}""")
        if info is None or info["done"]: break
        k = info["kind"]; kinds.append(info["key"])
        wrong = random.random() < mistakes
        if shots: pg.screenshot(path=f"shot_{role}_{dow}_{info['i']}_{k}.png", full_page=True)
        if k in ("mc","chat"):
            idx = info["opts"].index(info["ans"])
            if wrong: idx = (idx+1) % len(info["opts"])
            pg.click(f'[data-a="lifePick"][data-v="{idx}"]')
        elif k == "story":
            v = info["truth"] != wrong
            pg.click(f'[data-a="lifeTF"][data-v="{1 if v else 0}"]')
        elif k == "routine":
            seq = list(info["seq"])
            if wrong and len(seq) > 1: seq[0], seq[1] = seq[1], seq[0]
            for m in seq:
                pg.click(f'[data-a="lifeMove"][data-v="{m}"]')
            pg.click('[data-a="lifePerform"]')
            pg.wait_for_timeout(300)
            if shots: pg.screenshot(path=f"shot_{role}_{dow}_{info['i']}_routine_after.png", full_page=True)
        elif k == "simon":
            for c in info["cmds"]:
                pg.click(f'[data-a="lifeSimon"][data-v="{1 if c["s"] else 0}"]')
                pg.click('[data-a="lifeSimonNext"]')
        elif k == "find":
            idx = info["items"].index(info["target"])
            pg.click(f'[data-a="lifeFind"][data-v="{(idx+1)%len(info["items"]) if wrong else idx}"]')
        elif k == "shop":
            pg.click('[data-a="lifeSel"] >> nth=0')
            if pg.is_enabled('[data-a="lifeBuy"]') if pg.query_selector('[data-a="lifeBuy"]') else False:
                pg.click('[data-a="lifeBuy"]')
            pg.click('[data-a="lifeShopTab"][data-v="glitter"]')
            pg.click('[data-a="lifePage"][data-v="1"]')
            pg.click('[data-a="lifeSel"] >> nth=2')
            if shots: pg.screenshot(path=f"shot_{role}_{dow}_{info['i']}_shop_glitter.png", full_page=True)
            pg.click('[data-a="lifeDone"]')
        elif k == "place":
            slot = info["slot"]
            if wrong:
                others = pg.eval_on_selector_all('[data-a="lifePlaceTap"]', "els=>els.map(e=>e.dataset.v)")
                others = [o for o in others if o != slot]
                if others: slot = others[0]
            pg.click(f'[data-a="lifePlaceTap"][data-v="{slot}"]')
        elif k == "decorate":
            pg.click('[data-a="lifeSlot"][data-v="wallpaper"]')
            pg.click('[data-a="lifeDecor"] >> nth=0')
            pg.click('[data-a="lifeSlot"][data-v="corner"]')
            if shots: pg.screenshot(path=f"shot_{role}_{dow}_{info['i']}_decorate_sheet.png", full_page=True)
            pg.click('[data-a="lifeDone"]')
        elif k == "tour":
            for q in info["qs"]:
                idx = q["opts"].index(q["ans"])
                pg.click(f'[data-a="lifeTour"][data-v="{idx}"]')
                pg.click('[data-a="lifeTourNext"]')
        elif k == "mark":
            for i, sct in enumerate(info["sents"]):
                pg.click(f'[data-a="lifeMark"][data-v="{i}:{1 if sct["ok"] else 0}"]')
            pg.click('[data-a="lifeMarkCheck"]')
        elif k == "outfit":
            for _ in range(3):
                if not pg.query_selector('[data-a="lifeOutfitCheck"]'): break
                pg.click('[data-a="lifeOutfitCheck"]')
        elif k == "diary":
            if shots: pg.screenshot(path=f"shot_{role}_{dow}_diary.png", full_page=True)
            pg.click('[data-a="lifeFinishDay"]')
            pg.wait_for_timeout(150)
            if shots: pg.screenshot(path=f"shot_{role}_{dow}_end.png", full_page=True)
            break
        pg.wait_for_timeout(60)
        if shots and k not in ("shop","decorate"): pg.screenshot(path=f"shot_{role}_{dow}_{info['i']}_{k}_fb.png", full_page=True)
        nb = pg.query_selector('[data-a="lifeNext"]')
        if nb: nb.click()
        pg.wait_for_timeout(60)
    st = pg.evaluate("()=>({done:(lifePlan()||{}).done,lines:(lifePlan()||{}).lines,coins:S.coins,diary:S.life.diary.length,right:(lifePlan()||{}).right,total:(lifePlan()||{}).total,view:V.name})")
    b.close()
    return kinds, st, errs

if __name__ == "__main__":
    with sync_playwright() as p:
        allerr = []
        roles = ["student","teacher"]
        for role in roles:
            for dow in [1,2,3,4,5,6,0]:
                kinds, st, errs = run_day(p, role, dow, shots=SHOTS and dow in (1,3,6,0), seed=dow+len(role))
                print(role, dow, "done=",st["done"], "right=%s/%s"%(st["right"],st["total"]), "coins=",st["coins"], "view=",st["view"], "keys=",",".join(kinds))
                if not st["done"]: print("   NOT DONE", st)
                for e in errs: print("   ", e)
                allerr += errs
        print("TOTAL ERRORS:", len(allerr))
