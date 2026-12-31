# Testa a língua das falas: botão na conversa, Memória, tela de início, prompt, tradução e guia.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    head = lambda: ev("return M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns[0].content;")
    tail = lambda: ev("const t = M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns; return t[t.length-1].content;")
    pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
    pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1500)

    ok(pg.is_visible('#b-lang'), 'botão de língua aparece no Tau')
    ok('LÍNGUA DAS FALAS' not in head(), 'sem escolha, nada muda no prompt')
    pg.evaluate("document.querySelector('#b-lang').scrollIntoView()"); pg.click('#b-lang'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#langmenu') and 'Como na ficha' in pg.inner_text('#langmenu'), 'menu de línguas abre')
    pg.click('#langmenu [data-lg="inglês"]'); pg.wait_for_timeout(200)
    ok(ev("return M.S.story.lang;") == 'inglês', 'língua guardada na história')
    h = head()
    ok('LÍNGUA DAS FALAS' in h and 'têm inglês como língua nativa' in h and 'troque por inglês' in h, 'prompt troca a língua nativa')
    ok('Língua das falas: inglês' in tail(), 'lembrete no fim do prompt')
    ok('inglês' in pg.inner_text('#h-sub'), 'cabeçalho mostra a língua')
    ok(ev("return M.trLang();") == 'inglês', 'Traduzir passa a usar a língua escolhida')
    pg.click('#b-lang'); pg.wait_for_timeout(150); pg.click('#langmenu [data-lg="português"]'); pg.wait_for_timeout(200)
    h = head()
    ok('português do Brasil natural' in h and 'Não há barreira de idioma' in h, 'em português, sem barreira de idioma')
    pg.click('#b-lang'); pg.wait_for_timeout(150); pg.click('#langmenu [data-lg=""]'); pg.wait_for_timeout(200)
    ok(not ev("return M.S.story.lang;") and 'LÍNGUA DAS FALAS' not in head(), 'Como na ficha volta ao normal')

    # Memória: outra língua
    pg.click('#b-memory'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#lang-st'), 'seletor de língua em Memória')
    pg.select_option('#lang-st', '__outra'); pg.fill('#lang-other', 'russo'); pg.click('[data-mx=lang-other]'); pg.wait_for_timeout(200)
    ok(ev("return M.S.story.lang;") == 'russo' and 'têm russo como língua nativa' in head(), 'outra língua escrita à mão')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # só no Tau por enquanto
    ev("M.S.char.langSwitch = false; M.S.story.lang = undefined;")
    pg.fill('#in', 'x'); pg.fill('#in', '')
    pg.evaluate("() => { document.querySelector('#b-memory').click(); }"); pg.wait_for_timeout(300)
    ok(pg.query_selector('#lang-st') is None, 'personagem sem a opção não mostra o seletor')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)
    ev("M.S.char.langSwitch = undefined;")

    # tela de início: começa já em inglês e a abertura é passada para a língua
    pg.click('#b-back') if pg.query_selector('#b-back') and pg.is_visible('#b-back') else None
    pg.wait_for_timeout(300)
    pg.evaluate("(document.querySelector('#lib .pc[data-id=tau] .cmore').click(), document.querySelector('#cmenu [data-act=play]').click())"); pg.wait_for_timeout(500)
    ok(pg.is_visible('#s-lang'), 'tela de início tem a língua das falas')
    pg.select_option('#s-lang', 'inglês'); pg.fill('#s-name', 'Kelvin')
    pg.click('#setup-form button[type=submit]'); pg.wait_for_timeout(1500)
    st = ev("const s = M.S.story; return {l: s.lang, t: s.messages[0].text, n: (s.messages[0].alts||[]).length};")
    ok(st['l'] == 'inglês' and 'Hello, friend' in st['t'] and st['n'] == 2, 'história começa em inglês, com a abertura passada para a língua')
    ok(pg.evaluate("() => window.__calls.some(c => typeof c.input === 'string' && c.input.includes('Reescreva esta abertura') && c.input.includes('para inglês'))"), 'pedido de reescrever a abertura')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
