# Consertos de tela da Diabete do Front, medidos com a interface de verdade nas duas versões (Claude e API),
# em 412 e 320 px, com letra enorme e com a janela baixa (como fica quando o teclado empurra o app).
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
API = open(os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html'), encoding='utf-8').read()
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
MODEL = {"list": [{"id": "m1", "preset": "openrouter", "name": "Teste", "base": "https://fake.api/v1", "key": "k", "model": "tester/modelo", "ctx": 32000, "maxTokens": "", "temp": 0.9, "topP": ""}], "active": "m1"}
CH = {"id": "nara", "name": "Nara Quintela", "role": "char", "tagline": "Faroleira.", "description": "Cuida do farol.", "personality": "Direta.", "scenario": "Ilha sem barco.", "rules": "", "examples": "", "post": "", "lore": [], "openings": [{"id": "o0", "label": "No cais, com chuva", "text": "*A chuva bate de lado no cais.* \"A lancha só volta sexta.\""}], "persona": {"name": "Davi", "pro": "ele", "look": "", "bio": "", "extra": ""}}
FALA = '*Ela sobe mais um lance e para no patamar, com a mão no corrimão gelado, escutando o mar bater na pedra.* "Cento e doze degraus."'
errs = []
def open_app(b, ver, w, h, fs='m'):
    cx = b.new_context(viewport={'width': w, 'height': h}, has_touch=True, is_mobile=True); pg = cx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1;")
    pg.route('**/*', lambda r: r.abort())
    if ver == 'claude': pg.add_init_script(MOCK); pg.add_init_script("window.__say = " + json.dumps(FALA))
    else:
        pg.add_init_script("try { if (!localStorage.getItem('rp.models')) localStorage.setItem('rp.models', " + json.dumps(json.dumps(MODEL)) + "); } catch {}")
        def api(r):
            t = r.request.post_data or ''
            r.fulfill(status=200, content_type='application/json', body=json.dumps({"choices": [{"message": {"content": '{}' if 'anotador' in t else FALA}, "finish_reason": "stop"}]}))
        pg.route('https://fake.api/**', api)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html if ver == 'claude' else API))
    pg.goto(URL); pg.wait_for_timeout(900)
    pg.evaluate("async ([c, fs]) => { const M = window.__mesa; M.prefs.fs = fs; M.applyTheme(); await M.importAllObj({chars: [c]}, {quiet: true}); M.renderLibrary(); }", [CH, fs]); pg.wait_for_timeout(200)
    pg.click('#lib [data-act=quick][data-id=nara]'); pg.wait_for_timeout(700)
    return pg
def say(pg, n=1):
    for _ in range(n):
        pg.fill('#in', 'Subo.'); pg.click('#b-send'); pg.wait_for_function("() => !window.__mesa.S.busy", timeout=15000); pg.wait_for_timeout(150)
# distância entre o fim da última mensagem e a caixa de escrever (negativo = escondida), e botões do ⋯ que dá para ver
GEO = """() => { const c = document.querySelector('.composer').getBoundingClientRect().top, t = document.querySelector('#log').getBoundingClientRect().top, m = [...document.querySelectorAll('#msgs .msg')].pop();
  const x = [...m.querySelectorAll('.xrow button')].filter(b => b.checkVisibility()), seen = b => { const r = b.getBoundingClientRect(); return r.bottom <= c + 1 && r.top >= t - 1; };
  return {folga: Math.round(c - m.querySelector('.body').getBoundingClientRect().bottom), n: x.length, vistos: x.filter(seen).length, top: document.querySelector('#log').scrollTop}; }"""
HEAD = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), h = r('#h-title'), t = r('.top .tools'); return {folga: Math.round(t.left - h.right), nome: Math.round(h.width), passa: document.documentElement.scrollWidth > innerWidth}; }"""
def item2(b):
    for ver in ['claude', 'api']:
        for w, h, fs in [(412, 915, 'm'), (320, 640, 'm'), (412, 915, 'gg'), (320, 640, 'gg')]:
            tag = f'{ver} {w}px letra {fs}: '; pg = open_app(b, ver, w, h, fs)
            g = pg.query_selector('.g-try button:has-text("Agora")'); g and g.click()
            say(pg, 5)
            pg.locator('#msgs .msg .more').last.click(); pg.wait_for_timeout(250); m = pg.evaluate(GEO)
            ok(m['n'] >= 8 and m['vistos'] == m['n'], tag + f"⋯ da última mensagem mostra os botões ({m['vistos']} de {m['n']})")
            pg.locator('#msgs .msg .more').last.click(); pg.evaluate("() => { const l = document.querySelector('#log'); l.scrollTop = l.scrollHeight; }"); pg.wait_for_timeout(100)
            pg.click('#b-tools'); pg.wait_for_timeout(250); m = pg.evaluate(GEO); ok(m['folga'] >= 0, tag + f"＋ aberto não cobre a última fala (folga {m['folga']})"); pg.click('#b-tools'); pg.wait_for_timeout(150)
            pg.set_viewport_size({'width': w, 'height': int(h * .55)}); pg.wait_for_timeout(300); m = pg.evaluate(GEO); ok(m['folga'] >= 0, tag + f"janela baixa não cobre a última fala (folga {m['folga']})")
            pg.fill('#in', 'linha\n' * 5); pg.wait_for_timeout(250); m = pg.evaluate(GEO); ok(m['folga'] >= 0, tag + f"texto de várias linhas não cobre a última fala (folga {m['folga']})")
            pg.fill('#in', ''); pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(250)
            # quem está lendo lá em cima não é arrastado
            pg.evaluate("document.querySelector('#log').scrollTop = 40"); pg.wait_for_timeout(100); a = pg.evaluate(GEO)['top']
            pg.click('#b-tools'); pg.wait_for_timeout(250); z = pg.evaluate(GEO)['top']; ok(a == 40 and z == 40, tag + f'quem lê no alto fica onde estava ({a} → {z})'); pg.click('#b-tools')
            r = pg.evaluate(HEAD); ok(r['folga'] >= 0 and r['nome'] >= 60 and not r['passa'], tag + f"nome no topo não entra embaixo dos botões (folga {r['folga']}, nome com {r['nome']} px)")
            pg.context.close()
    # a pior fileira do topo: Ficha ligada, com um botão a mais
    for w in [320, 360, 412]:
        pg = open_app(b, 'claude', w, 740); pg.evaluate("document.querySelector('#b-sim').hidden = false"); pg.wait_for_timeout(100); r = pg.evaluate(HEAD)
        ok(r['folga'] >= 0 and r['nome'] >= 50 and not r['passa'], f"topo com a Ficha ligada em {w}px (folga {r['folga']}, nome com {r['nome']} px)"); pg.context.close()
def erros(b):
    """Textos 1: erro de chave, modelo ou saldo leva para Modelo; sem inglês na tela, com o detalhe no Diagnóstico (sem a chave)."""
    box = "() => [...document.querySelectorAll('#msgs .err .btn, #g-box .err .btn')].filter(x => x.checkVisibility()).map(x => x.textContent)"
    for w, jogo in [(412, False), (320, False), (412, True), (320, True)]:
        pg = open_app(b, 'api', w, 740); st = {'code': 200}
        def api(r): r.fulfill(status=st['code'], content_type='application/json', body=json.dumps({"error": {"message": "Bad thing with key sk-or-v1-abcdef1234567890"}}))
        pg.unroute('https://fake.api/**'); pg.route('https://fake.api/**', api)
        if jogo: st['code'] = 500; pg.click('#b-game'); pg.wait_for_timeout(600)
        for code, txt, go in [(401, 'A chave não foi aceita', True), (402, 'Acabou o saldo', True), (404, 'não existe mais ou mudou de nome', True), (400, 'não aceitou os ajustes', True), (429, 'Chegou no limite', False)]:
            tag = f"{code} em {w}px{' no Modo jogo' if jogo else ''}: "; st['code'] = code
            if pg.is_visible('#msgs [data-act=retry]') or pg.is_visible('#g-box [data-act=retry]'): pg.click('#g-box [data-act=retry]' if jogo else '#msgs [data-act=retry]')
            else: pg.fill('#in', 'Oi.'); pg.click('#b-send')
            pg.wait_for_function("t => [...document.querySelectorAll('.err')].some(e => e.textContent.includes(t))", arg=txt, timeout=9000)
            pg.wait_for_timeout(250); bt = pg.evaluate(box); er = pg.inner_text('#g-box .err' if jogo else '#msgs .err')
            ok(bt == (['Abrir Modelo', 'Tentar de novo'] if go else ['Tentar de novo']), tag + f'botões {bt}')
            ok('Bad thing' not in er and 'Detalhe' not in er, tag + 'sem o detalhe em inglês')
            if go:
                pg.click('#g-box [data-act=go-models]' if jogo else '#msgs [data-act=go-models]'); pg.wait_for_timeout(250)
                ok(pg.is_visible('#sh-models'), tag + 'o botão abre Modelo'); pg.click('#b-close'); pg.wait_for_timeout(200)
        pg.evaluate("() => window.__mesa.openSheet('settings')"); pg.wait_for_timeout(300); d = pg.evaluate("() => document.querySelector('#diag-box').textContent")
        ok('Bad thing' in d and 'abcdef' not in d, f"Diagnóstico guarda o detalhe, sem a chave ({w}px{' jogo' if jogo else ''})"); pg.context.close()
def avisos(b):
    """Textos 5: o aviso fica o tempo de ler, some com um toque; o de história que não é guardada fica fixo."""
    pg = open_app(b, 'claude', 412, 915); say(pg, 1)
    vis = "() => !document.querySelector('#toast').hidden"
    def dur(n):
        pg.evaluate("n => { const M = window.__mesa; M.toast('a'.repeat(n)); }", n); pg.wait_for_timeout(100); t = 100
        while pg.evaluate(vis) and t < 12000: pg.wait_for_timeout(200); t += 200
        return t
    try:
        a, z = dur(30), dur(160); ok(3700 <= a <= 4700, f'aviso de 30 letras: {a} ms'); ok(9400 <= z <= 10800, f'aviso de 160 letras: {z} ms')
        pg.evaluate("() => window.__mesa.toast('a'.repeat(160))"); pg.click('#toast', timeout=2000); ok(not pg.evaluate(vis), 'tocar no aviso fecha')
    except Exception as e: ok(False, 'tempo do aviso: ' + str(e)[:120])
    pg.context.close()
    cx = b.new_context(viewport={'width': 320, 'height': 640}); pg = cx.new_page(); pg.route('**/*', lambda r: r.abort()); pg.add_init_script("Storage.prototype.setItem = () => { throw new Error('bloqueado'); };")
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=API)); pg.goto(URL); pg.wait_for_timeout(11500)
    ok(pg.is_visible('#savebar') and 'não está guardando' in pg.inner_text('#savebar') and not pg.is_visible('#toast'), 'navegador que não guarda: faixa fixa, não aviso que some')
    ok(pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), 'a faixa cabe em 320px'); cx.close()
def escuro(b):
    """O app é sempre escuro: quem tinha claro ou automático salvo abre no escuro, com as cinco cores de destaque legíveis."""
    lum = "c => { const f = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; }"
    for tema in ['light', 'auto', 'dark']:
        cx = b.new_context(viewport={'width': 412, 'height': 915}, color_scheme='light'); pg = cx.new_page(); e0 = len(errs); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1; if (!localStorage.getItem('rp.prefs')) localStorage.setItem('rp.prefs', JSON.stringify({theme: '" + tema + "', v: 4, fs: 'g', ac: 'verde'}));")
        pg.route('**/*', lambda r: r.abort()); pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=API)); pg.goto(URL); pg.wait_for_timeout(800)
        l = pg.evaluate("() => (" + lum + ")(getComputedStyle(document.body).backgroundColor.match(/\\d+/g).map(Number))")
        r = pg.evaluate("() => { const M = window.__mesa; return [M.prefs.theme === undefined, M.prefs.fs, M.prefs.ac, !document.querySelector('#seg-theme')]; }")
        ok(l < .01 and r == [True, 'g', 'verde', True] and len(errs) == e0, f'tema {tema} salvo abre escuro, sem erro, e guarda letra e cor'); cx.close()
    pg = open_app(b, 'claude', 412, 915); pg.click('#b-settings'); pg.wait_for_timeout(200); pg.click('#sh-settings summary:has-text("Leitura e cor")')
    for ac in ['teal', 'verde', 'ambar', 'rosa', 'azul']:
        c = pg.evaluate("ac => { const M = window.__mesa; M.prefs.ac = ac; M.applyTheme(); const L = " + lum + ", rgb = v => { const d = document.createElement('i'); d.style.color = 'var(' + v + ')'; document.body.append(d); const c = getComputedStyle(d).color.match(/\\d+/g).map(Number); d.remove(); return L(c); }, k = (a, b) => (Math.max(a, b) + .05) / (Math.min(a, b) + .05); return [k(rgb('--accent'), rgb('--bg')), k(rgb('--accent'), rgb('--surface-2')), k(rgb('--accent-ink'), rgb('--accent'))]; }", ac)
        ok(min(c) >= 4.5, f'destaque {ac}: contraste {[round(x, 1) for x in c]}')
    pg.context.close()
with sync_playwright() as p:
    b = p.chromium.launch()
    item2(b)
    erros(b)
    escuro(b)
    avisos(b)
    ok(not errs, 'sem erros de página ' + str(errs[:3]))
    b.close()
