# Testa: anti-repetição, expressões proibidas, perguntar ao narrador, personas salvas e aviso de resposta pronta.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    last_tail = lambda: ev("const t = M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns; return t[t.length-1].content;")
    pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)

    # personas salvas na tela de início
    pg.evaluate("(document.querySelector('#lib .pc[data-id=tau] .cmore').click(), document.querySelector('#cmenu [data-act=play]').click())"); pg.wait_for_timeout(500)
    ok(pg.query_selector('.pchips') is None, 'sem personas salvas, nada de chips')
    pg.fill('#s-name', 'Kelvin'); pg.select_option('#s-pro', 'ele'); pg.fill('#s-look', 'Alto, pele clara, cabelo raspado.'); pg.fill('#s-bio', 'Sobrinho do pescador.'); pg.fill('#s-extra', 'Uma faca.')
    pg.click('#s-savep'); pg.wait_for_timeout(150)
    ok(len(json.loads(pg.evaluate("localStorage.getItem('rp.saved')"))) == 1, 'persona salva')
    pg.fill('#s-look', 'Baixo.'); pg.click('#s-savep'); pg.wait_for_timeout(150)
    l = json.loads(pg.evaluate("localStorage.getItem('rp.saved')"))
    ok(len(l) == 1 and l[0]['look'] == 'Baixo.', 'mesmo nome atualiza em vez de duplicar')
    pg.click('#s-back'); pg.wait_for_timeout(300)
    pg.evaluate("(document.querySelector('#lib .pc[data-id=tau] .cmore').click(), document.querySelector('#cmenu [data-act=play]').click())"); pg.wait_for_timeout(500)
    pg.fill('#s-name', 'Outro'); pg.fill('#s-look', '')
    ok(pg.is_visible('.pchips >> text=Kelvin'), 'persona aparece como chip na tela de início')
    pg.click('.pchips >> text=Kelvin'); pg.wait_for_timeout(100)
    ok(pg.input_value('#s-name') == 'Kelvin' and pg.input_value('#s-look') == 'Baixo.' and pg.input_value('#s-extra') == 'Uma faca.', 'chip preenche a ficha do jogador')
    pg.click('#setup-form button[type=submit]'); pg.wait_for_timeout(1500)
    ok(ev("return M.S.story.setup.name;") == 'Kelvin', 'história começa com a persona')

    # anti-repetição
    ev("""const st = M.S.story; const base = st.messages.length;
      for (let k = 0; k < 4; k++) { st.messages.push({id:'u'+k, role:'user', text:'Oi ' + k}); st.messages.push({id:'a'+k, role:'assistant', text:'*Um sorriso brincou nos lábios dele* enquanto o mar batia, coisa ' + k + '.', alts:['x'], ai:0}); }
      st.messages.push({id:'uz', role:'user', text:'E aí?'}); return base;""")
    t = last_tail()
    ok('Anti-repetição' in t and 'sorriso brincou nos lábios' in t, 'expressão repetida vai para a lista de evitar')
    ok(t.count('«') <= 8, 'lista curta, sem pedaços sobrepostos')
    pg.click('#b-settings'); pg.wait_for_timeout(300)
    pg.click('#seg-antirep >> text=Desligada'); pg.wait_for_timeout(100)
    ok('Anti-repetição' not in last_tail(), 'desligar tira o aviso')
    pg.click('#seg-antirep >> text=Ligada')
    pg.fill('#ban-in', 'um arrepio percorreu\nsoltou o ar'); pg.dispatch_event('#ban-in', 'change'); pg.wait_for_timeout(100)
    t = last_tail()
    ok('«um arrepio percorreu»' in t and '«soltou o ar»' in t, 'expressões proibidas vão para o prompt')
    ok(ev("return M.repeatedPhrases({messages:[{role:'assistant', text:'a b'}]}).length;") == 0, 'pouca conversa, nada de aviso')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # perguntar ao narrador
    n0 = ev("return M.S.story.messages.length;")
    pg.click('#b-ask'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#io') and pg.is_visible('#qa-in'), 'Perguntar abre a caixa')
    pg.fill('#qa-in', 'O Tau sabe que eu sou sobrinho dele?'); pg.click('#io-acts >> text=Perguntar'); pg.wait_for_timeout(700)
    ok('os dois se conheceram' in pg.inner_text('#io-body'), 'resposta aparece na caixa')
    q = pg.evaluate("() => window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('PERGUNTA FORA DO PERSONAGEM')).pop().input")
    ok('sobrinho dele' in q and 'Não revele segredos' in q and 'FICHA DE' in q, 'pergunta vai com o contexto da história e sem spoiler')
    ok(ev("return M.S.story.messages.length;") == n0, 'pergunta não entra na conversa')
    pg.click('#io-body >> text=Fixar como fato'); pg.wait_for_timeout(150)
    ok(any('os dois se conheceram' in x['t'] for x in ev("return M.S.story.pins;")), 'resposta vira fato fixo')
    pg.click('#io-acts >> text=Fechar'); pg.wait_for_timeout(150)
    ok(pg.is_hidden('#io'), 'fecha a caixa')

    # aviso de resposta pronta em segundo plano
    pg.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable:true, get: () => true}); }")
    pg.fill('#in', 'Oi'); pg.click('#b-send'); pg.wait_for_timeout(1800)
    ok(pg.title().startswith('●'), 'título avisa que a resposta ficou pronta')
    pg.evaluate("() => { Object.defineProperty(document, 'hidden', {configurable:true, get: () => false}); document.dispatchEvent(new Event('visibilitychange')); }")
    ok(not pg.title().startswith('●'), 'ao voltar, o título volta ao normal')

    # backup leva as personas
    j = json.loads(ev("return await M.allJSON();"))
    ok('Kelvin' in j.get('saved', ''), 'backup completo leva as personas salvas')
    pg.evaluate("localStorage.removeItem('rp.saved')")
    ev("await M.importAllObj(" + json.dumps({'format': 'mesa-rp-all-v1', 'chars': [], 'stories': [], 'saved': j['saved']}) + ");")
    ok('Kelvin' in (pg.evaluate("localStorage.getItem('rp.saved')") or ''), 'restaurar traz as personas de volta')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
