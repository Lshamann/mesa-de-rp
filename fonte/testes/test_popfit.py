# Menus que abrem para cima (Traduzir, Língua, Direção, Reviravolta, Avançar tempo) não podem passar do topo da tela.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    for vh in (640, 820):
        pg = b.new_page(viewport={'width': 360, 'height': vh}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
        pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
        pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1500)
        pg.fill('#in', ('Queria saber o que falar pra ele, queria aprender a língua. ' * 30)); pg.dispatch_event('#in', 'input'); pg.wait_for_timeout(200)
        for btn, menu in [('#b-tr', '#trmenu'), ('#b-lang', '#langmenu'), ('#b-dir', '#dirmenu'), ('#b-twist', '#twistmenu'), ('#b-time', '#timemenu')]:
            pg.evaluate("s => document.querySelector(s).scrollIntoView({inline:'center'})", btn)
            if not pg.is_visible(btn) or pg.is_disabled(btn): ok(False, f'{btn} disponível ({vh}px)'); continue
            pg.click(btn); pg.wait_for_timeout(250)
            r = pg.evaluate("s => { const m = document.querySelector(s); const r = m.getBoundingClientRect(); m.scrollTop = 0; const f = m.querySelector('button, b, a'); const fr = f.getBoundingClientRect(); return {top: r.top, vis: !m.hidden, ftop: fr.top, sh: m.scrollHeight, ch: m.clientHeight}; }", menu)
            ok(r['vis'] and r['top'] >= 0 and r['ftop'] >= 0, f'{menu} cabe na tela com texto longo ({vh}px): topo {round(r["top"])}')
            pg.keyboard.press('Escape'); pg.evaluate("s => { const m = document.querySelector(s); if (!m.hidden) document.body.click(); }", menu); pg.wait_for_timeout(150)
            if not pg.is_hidden(menu): pg.click(btn); pg.wait_for_timeout(150)
        pg.close()
    print('errors', errs)
    ok(not errs, 'sem erros de página')
