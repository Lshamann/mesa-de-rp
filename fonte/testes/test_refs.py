# Testa o lote "referências": direção, regerar com pedido, corrigir, escrever por mim, reviravolta,
# pensamentos, objetivos, plano escondido, atalhos de texto e estatísticas.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    last_main = lambda: pg.evaluate("() => { const c = window.__calls.filter(x => Array.isArray(x.input)); const t = c[c.length - 1].input; return t[t.length - 1].content; }")
    pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
    pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1500)
    n0 = ev("return M.S.story.messages.length;")

    # direção para a próxima resposta
    pg.click('#b-dir'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#dirmenu') and pg.is_visible('#dir-in'), 'Direção abre o menu')
    pg.click('#dirmenu [data-dp="Mais curta"]'); pg.fill('#dir-in', pg.input_value('#dir-in') + '; ele fica com ciúme')
    pg.click('#dirmenu [data-dgo=next]'); pg.wait_for_timeout(150)
    ok(pg.is_hidden('#dirmenu') and pg.is_visible('#dirpill') and 'ciúme' in pg.inner_text('#dirpill'), 'direção fica marcada acima da caixa')
    pg.fill('#in', '*Olho para ele.* "Oi."'); pg.click('#b-send'); pg.wait_for_timeout(1800)
    t = last_main()
    ok('Direção do jogador para ESTA resposta' in t and 'Resposta mais curta e direta.' in t and 'ele fica com ciúme.' in t, 'direção vai escondida no prompt, com o atalho expandido')
    ok(pg.is_hidden('#dirpill'), 'direção vale só uma vez')
    ok('Direção: Mais curta; ele fica com ciúme' in pg.inner_text('#msgs'), 'mensagem mostra a direção usada')
    ok(ev("return M.S.story.messages[M.S.story.messages.length - 2].dir;") == 'Mais curta; ele fica com ciúme', 'direção guardada na mensagem')

    # regerar com pedido
    pg.click('.msg.tau:last-of-type [data-act=regen-dir]'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#dirmenu') and 'Refazer' in pg.inner_text('#dirmenu'), 'Regerar com pedido abre o menu de refazer')
    pg.fill('#dir-in', 'ela desconfia mais'); pg.click('#dirmenu [data-dgo=regen]'); pg.wait_for_timeout(1800)
    t = last_main()
    ok('ela desconfia mais.' in t and 'ele fica com ciúme' in t, 'regerar com pedido leva o pedido e a direção original')
    ok(ev("const m = M.S.story.messages[M.S.story.messages.length - 1]; return m.alts.length;") == 2, 'regerar com pedido cria versão nova')

    # corrigir o texto
    pg.click('.msg.tau:last-of-type [data-act=regen-dir]'); pg.wait_for_timeout(150)
    pg.fill('#dir-in', 'o nome dela é Ana'); pg.click('#dirmenu [data-dgo=fix]'); pg.wait_for_timeout(1200)
    m = ev("const m = M.S.story.messages[M.S.story.messages.length - 1]; return {n: m.alts.length, t: m.text, ai: m.ai};")
    ok(m['n'] == 3 and '(corrigida)' in m['t'] and m['ai'] == 2, 'Corrigir vira versão nova com o texto corrigido')
    ok(pg.evaluate("() => window.__calls.some(c => typeof c.input === 'string' && c.input.includes('o nome dela é Ana') && c.input.includes('RESPOSTA ORIGINAL'))"), 'pedido de correção vai junto da resposta original')
    pg.click('.msg.tau:last-of-type [data-act=swipe][data-d="-1"]'); pg.wait_for_timeout(300)
    ok('(corrigida)' not in ev("return M.S.story.messages[M.S.story.messages.length - 1].text;"), 'versão anterior continua acessível')
    pg.click('.msg.tau:last-of-type [data-act=swipe][data-d="1"]'); pg.wait_for_timeout(300)

    # escrever por mim
    pg.fill('#in', 'cumprimento ele')
    pg.click('#b-imp'); pg.wait_for_timeout(800)
    ok('Prazer, eu sou o Alex' in pg.input_value('#in') and pg.inner_text('#b-imp').strip().startswith('↶'), 'Por mim escreve a ação na caixa')
    ok(pg.evaluate("() => window.__calls.some(c => typeof c.input === 'string' && c.input.includes('RASCUNHO DO JOGADOR') && c.input.includes('cumprimento ele'))"), 'Por mim usa o rascunho')
    pg.click('#b-imp'); pg.wait_for_timeout(200)
    ok(pg.input_value('#in') == 'cumprimento ele', 'Desfazer devolve o rascunho')
    pg.fill('#in', '')

    # reviravolta
    n1 = ev("return M.S.story.messages.length;")
    pg.click('#b-twist'); pg.wait_for_timeout(150)
    ok(pg.is_visible('#twistmenu') and 'Revelação' in pg.inner_text('#twistmenu'), 'Reviravolta abre o menu')
    pg.click('#twistmenu [data-tw="Revelação"]'); pg.wait_for_timeout(1800)
    t = last_main()
    ok('REVIRAVOLTA' in t and 'segredo' in t, 'reviravolta manda a instrução')
    ok(ev("return M.S.story.messages.length;") == n1 + 2 and 'Revelação' in pg.inner_text('#msgs'), 'reviravolta aparece como comando')

    # pensamentos
    pg.click('.msg.tau:last-of-type [data-act=thoughts]'); pg.wait_for_timeout(900)
    box = pg.inner_text('.msg.tau:last-of-type .thbox') if pg.query_selector('.msg.tau:last-of-type .thbox') else ''
    ok('Ele não sabe que eu vi tudo' in box and 'Alex' not in box, 'pensamentos aparecem, sem o jogador')
    ok(all('NA CABEÇA' not in (x['content'] if isinstance(x, dict) else '') for x in pg.evaluate("() => { const c = window.__calls.filter(x => Array.isArray(x.input)); return c[c.length-1].input; }")), 'pensamentos não entram na conversa')
    pg.click('.msg.tau:last-of-type [data-act=thoughts]'); pg.wait_for_timeout(200)
    ok(pg.query_selector('.msg.tau:last-of-type .thbox') is None, 'segundo toque esconde os pensamentos')

    # objetivos
    pg.click('#b-memory'); pg.wait_for_timeout(300)
    pg.fill('#goal-new', 'Sair da ilha antes das chuvas'); pg.click('[data-mx=goal-add]'); pg.wait_for_timeout(200)
    pg.fill('#goal-new', 'Aprender a pescar'); pg.click('[data-mx=goal-add]'); pg.wait_for_timeout(200)
    g = ev("return M.S.story.goals;")
    ok(len(g) == 2 and g[0]['main'] and not g[1]['main'], 'objetivos anotados; o primeiro vira principal')
    t = ev("return M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns[0].content;")
    ok('OBJETIVOS DE' in t and '[principal] Sair da ilha' in t and 'nunca cumpra' in t, 'objetivos entram no prompt')
    ok('Sair da ilha' in pg.inner_text('#scene'), 'objetivo principal aparece na barra da cena')
    gid = g[1]['id']
    pg.evaluate("id => { window.__keep = {estado:{lugar:'Praia'}, lore:[], objetivos:[{id, status:'feito'}]}; }", gid)
    pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    kp = pg.evaluate("() => window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('anotador de continuidade')).pop().input")
    ok('Objetivos de' in kp and gid in kp, 'anotador recebe os objetivos em aberto')
    ok(ev("return M.S.story.goals.find(x => x.id === '" + gid + "').s;") == 'feito', 'anotador marca objetivo cumprido')
    ok('✓' in pg.inner_text('#mem-extra') and 'marcado pelo anotador' in pg.inner_text('#mem-extra'), 'lista mostra o cumprido')
    pg.evaluate("() => { window.__keep = null; }")
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)
    pg.click('.msg.tau:last-of-type [data-act=undo]'); pg.wait_for_timeout(400)
    ok(ev("return M.S.story.goals.find(x => x.id === '" + gid + "').s;") == 'ativo', 'Voltar desfaz a marca automática do objetivo')
    pg.fill('#in', '')
    pg.click('#b-memory'); pg.wait_for_timeout(300)
    pg.click('[data-mx=goal-st][data-v=falhou]'); pg.wait_for_timeout(150)
    ok(ev("return M.S.story.goals[0].s;") == 'falhou', 'marcar à mão como falhou')
    pg.click('[data-mx=goal-st][data-v=ativo] >> nth=0'); pg.wait_for_timeout(150)
    pg.click('[data-mx=goal-del] >> nth=1'); pg.wait_for_timeout(150)
    ok(len(ev("return M.S.story.goals;")) == 1, 'remover objetivo')
    ok(ev("const ids = M.S.story.goals.map(x => x.id); return new Set(ids).size === ids.length;"), 'sem objetivos duplicados')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # plano escondido
    ok(ev("return M.stripPlan('<plan>who: Tau</plan>\\n*Ele ri.*');") == '*Ele ri.*', 'plano some da resposta')
    ok(ev("return M.stripPlan('<plan>who: Tau, wants', true);") is None, 'plano em andamento não aparece ao vivo')
    ok(ev("return M.stripPlan('<pl', true);") is None, 'começo da tag não pisca na tela')
    ok(ev("return M.stripPlan('*Ele ri.*', true);") == '*Ele ri.*', 'resposta sem plano passa igual')
    pg.click('#b-settings'); pg.wait_for_timeout(300)
    pg.click('#seg-plan >> text=Ligado'); pg.wait_for_timeout(100)
    ok('<plan>' in ev("const t = M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns; return t[t.length-1].content;"), 'Pensar antes de escrever pede o plano')
    pg.click('#seg-plan >> text=Desligado')

    # atalhos
    pg.fill('#quick-in', '*acende um cigarro*\n"Tá bom, vamos."'); pg.dispatch_event('#quick-in', 'change'); pg.wait_for_timeout(150)
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)
    ok(pg.query_selector_all('#quick button').__len__() == 2 and pg.is_visible('#quick button >> nth=0'), 'atalhos viram botões na barra')
    pg.fill('#in', 'Eu')
    pg.evaluate("() => { const t = document.querySelector('#in'); t.setSelectionRange(2, 2); }")
    pg.click('#quick button >> nth=0'); pg.wait_for_timeout(100)
    ok(pg.input_value('#in') == 'Eu *acende um cigarro*', 'atalho entra na caixa no lugar do cursor')
    pg.fill('#in', '')

    # estatísticas
    pg.evaluate("document.querySelector('#b-stories').click()"); pg.wait_for_timeout(300)
    s = pg.inner_text('#st-stats')
    ok('mensagens' in s and 'palavras' in s and 'missões' in s, 'estatísticas da história')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    pg.reload(); pg.wait_for_timeout(900)
    ok(json.loads(pg.evaluate("localStorage.getItem('rp.prefs')"))['quick'] == ['*acende um cigarro*', '"Tá bom, vamos."'], 'atalhos ficam guardados')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
