from playwright.sync_api import sync_playwright
from test3d import page
with sync_playwright() as p:
    b,pg,errs=page(p)
    pg.fill('#nm','Imani'); pg.click('[data-a=setName]'); pg.wait_for_timeout(500)
    pg.evaluate("()=>A.go({v:'studio3'})");pg.wait_for_timeout(400);pg.screenshot(path='s2_0.png',full_page=True)
    pg.click('[data-a=chAuto]');pg.wait_for_timeout(300);print('auto',pg.evaluate('()=>choreo().seq'))
    pg.click('[data-a=chPlay]');shots=[]
    for i in range(10):
        pg.wait_for_timeout(700);bb=pg.query_selector('.hero3').bounding_box();pg.screenshot(path=f's2_p{i}.png',clip=bb)
    pg.wait_for_function('()=>!!CH.judge',timeout=60000);pg.wait_for_timeout(400);pg.screenshot(path='s2_judge.png',full_page=True)
    print('quiz',pg.evaluate('()=>CH.quiz&&CH.quiz.items.map(i=>i.q)'))
    pg.evaluate('()=>A.chQuiz({v:CH.quiz.items[0].a})');print('quizok',pg.evaluate('()=>CH.quiz.ok'))
    for t in ['music','place','saved']:
        pg.click(f'[data-a=chTab][data-v={t}]');pg.wait_for_timeout(200);pg.screenshot(path=f's2_{t}.png',full_page=True)
    pg.click('[data-a=chTab][data-v=music]');pg.set_input_files('input[type=file]','test126.wav');pg.wait_for_timeout(2500)
    print('mine',pg.evaluate('()=>choreo().mine'))
    pg.click('[data-a=chApp][data-v=stage]') if pg.query_selector('[data-a=chApp]') else None
    pg.evaluate("()=>A.chTab({v:'place'})");pg.click('[data-a=chApp][data-v=studio]');pg.click('[data-a=chAuto]');pg.click('[data-a=chPlay]');pg.wait_for_timeout(3000)
    bb=pg.query_selector('.hero3').bounding_box();pg.screenshot(path='s2_mine.png',clip=bb)
    pg.click('[data-a=chStop]');pg.evaluate('()=>A.phStView()');pg.wait_for_timeout(600);print('3d',pg.evaluate('()=>!!document.querySelector("#e3slot canvas")'))
    pg.click('[data-a=chPlay]');pg.wait_for_timeout(2500);pg.click('[data-a=chStop]');pg.evaluate('()=>A.phStView()')
    print('errors',[e for e in errs if 'ReadPixels' not in e and 'GPU stall' not in e][:5]);b.close()
