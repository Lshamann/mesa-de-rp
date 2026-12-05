# Testa segredos e vazamento de informação: Em segredo, segredos do anotador, regras no prompt,
# lista em Memória, Checar vazamentos (aplicar e desfazer) e Voltar desfazendo segredo descoberto.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    last_main = lambda: pg.evaluate("() => { const c = window.__calls.filter(x => Array.isArray(x.input)); return c[c.length - 1].input; }")
    keeper_prompt = lambda: pg.evaluate("() => window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('anotador de continuidade')).pop().input")
    pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
    pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1500)
    name = ev("return M.S.story.setup.name;")

    # regras de conhecimento no prompt
    hd = ev("return M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns[0].content;")
    ok('Anonymity holds' in hd and 'how would THIS person know' in hd and 'Clean work stays clean' in hd, 'regras de conhecimento e anonimato no prompt')

    # Em segredo
    pg.click('#b-secret'); pg.wait_for_timeout(100)
    ok(pg.get_attribute('#b-secret', 'aria-pressed') == 'true' and pg.is_visible('#secpill'), 'Em segredo liga e mostra o aviso')
    pg.fill('#in', '*Visto a máscara e roubo o carro do Mase.*'); pg.click('#b-send'); pg.wait_for_timeout(1800)
    turns = last_main(); u = [t for t in turns if t['role'] == 'user'][-1]['content']
    ok('[EM SEGREDO: ' + name + ' faz isto escondido' in u and 'Visto a máscara' in u, 'ação vai marcada como segredo para o narrador')
    ok(pg.is_hidden('#secpill') and pg.get_attribute('#b-secret', 'aria-pressed') == 'false', 'vale só para uma mensagem')
    ok('🤫 Em segredo' in pg.inner_text('#msgs'), 'mensagem mostra a marca')
    ok(ev("return M.S.story.messages[M.S.story.messages.length - 2].secret;") is True, 'marca guardada na mensagem')

    # anotador cria o segredo
    pg.evaluate("() => { window.__keep = {estado:{lugar:'Rua'}, lore:[], segredos:[{segredo:'" + name + " é o mascarado que roubou o carro do Mase', sabem:['" + name + "'], suspeitam:[], pistas:'roupa queimada no barril'}]}; }")
    pg.click('#b-memory'); pg.wait_for_timeout(300)
    pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    kp = keeper_prompt()
    ok('"segredos"' in kp and 'testemunhas de algo disfarçado sabem do acontecimento, não de quem foi' in kp, 'anotador recebe as regras de segredo')
    ok('o fato NÃO diz quem foi' in kp and 'Momentos íntimos e conversas a sós não são boatos' in kp, 'regras novas dos boatos')
    ok('E sabe que foi' in kp, 'reputação só muda se o grupo sabe que foi o jogador')
    sec = ev("return M.S.story.secrets;")
    ok(len(sec) == 1 and sec[0]['sabem'] == [name] and 'barril' in sec[0]['pistas'], 'segredo anotado com quem sabe')
    ok('mascarado que roubou' in pg.inner_text('#mem-extra'), 'segredo aparece em Memória')
    hd = ev("return M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns[0].content;")
    ok('SEGREDOS E COISAS PRIVADAS' in hd and 'não insinua' in hd and 'sabem: ' + name in hd, 'segredos entram no prompt')
    sid = sec[0]['id']

    # alguém descobre (com id) e outro suspeita
    pg.evaluate("id => { window.__keep = {estado:{lugar:'Rua'}, lore:[], segredos:[{id, segredo:'x', sabem:['Derek'], suspeitam:[{quem:'Idris', por:'viu o cabelo raspado igual ao da live'}]}]}; }", sid)
    pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    sec = ev("return M.S.story.secrets;")
    ok(len(sec) == 1 and sec[0]['sabem'] == [name, 'Derek'] and sec[0]['susp'][0]['q'] == 'Idris', 'quem descobre entra; quem só suspeita fica com o motivo')
    ok('Derek descobriu' in pg.inner_text('#toast'), 'aviso quando alguém descobre')
    ok('pode estar errada' in ev("return M.secretsBlock(M.S.story);"), 'suspeita vai como dúvida')
    pg.evaluate("() => { window.__keep = null; }")

    # editar à mão
    pg.click('#mem-extra .pdet summary >> text=Editar'); pg.wait_for_timeout(100)
    pg.fill('#sc-s-' + sid, name + ', Derek, Isabel'); pg.click('[data-mx=sec-save]'); pg.wait_for_timeout(150)
    ok(ev("return M.S.story.secrets[0].sabem;") == [name, 'Derek', 'Isabel'], 'editar quem sabe')
    pg.evaluate("document.querySelector('[data-mx=sec-nosusp]').click()"); pg.wait_for_timeout(150)
    ok(ev("return M.S.story.secrets[0].susp.length;") == 0, 'Ninguém suspeita limpa as suspeitas')
    pg.fill('#sec-new', 'Fui eu que quebrei o vaso'); pg.click('[data-mx=sec-add]'); pg.wait_for_timeout(150)
    ok(len(ev("return M.S.story.secrets;")) == 2, 'adicionar segredo à mão')
    pg.evaluate("document.querySelectorAll('[data-mx=sec-del]')[1].click()"); pg.wait_for_timeout(150)
    ok(len(ev("return M.S.story.secrets;")) == 1, 'remover segredo')

    # checar vazamentos
    ev("""const st = M.S.story;
      st.rumors = [{id:'r1', fato:'""" + name + """ roubou o carro de Mase', sabem:['polícia','vizinhos'], pode:[], como:'live', distorcao:''}];
      st.rep = [{id:'g1', grupo:'Polícia', nivel:-2, opiniao:'acha que foi ele', porque:'roubo'}, {id:'g2', grupo:'Aldeia', nivel:1, opiniao:'gostam', porque:'ajudou'}];
      st.npcs = [{id:'p1', name:'Mase', sabe:'sabe que foi """ + name + """', acha:'odeia'}];
      M.persist(); M.renderMemExtra();""")
    pg.evaluate("n => { window.__leak = {mudancas:['A polícia não sabe quem era o mascarado.', 'Mase não sabe que foi ' + n + '.'], segredos:[{segredo: n + ' é o mascarado', sabem:[n, 'Derek'], suspeitam:[], pistas:'barril'}], boatos:[{fato:'Um mascarado roubou o carro de Mase', sabem:['polícia','vizinhos'], pode_chegar:[], como:'live', distorcao:''}], npcs:[{nome:'Mase', sabe:'Não sabe quem é o mascarado.', acha:'odeia o mascarado'}], reputacao_remover:['Polícia'], reputacao:[], quem_sabe_o_que:'Só Derek sabe que foi ' + n + '.', memoria:''}; }", name)
    pg.click('[data-mx=leak]'); pg.wait_for_timeout(900)
    ok(pg.is_visible('#io') and 'A polícia não sabe quem era o mascarado' in pg.inner_text('#io-body'), 'mostra as correções antes de aplicar')
    lp = pg.evaluate("() => window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('Você revisa as anotações')).pop().input")
    ok('roubou o carro de Mase' in lp and 'MENSAGENS RECENTES' in lp, 'checagem lê anotações e mensagens')
    pg.click('#io-acts >> text=Aplicar correções'); pg.wait_for_timeout(300)
    st = ev("const s = M.S.story; return {r: s.rumors.map(x => x.fato), rep: s.rep.map(x => x.grupo), mase: s.npcs[0].sabe, sec: s.secrets.map(x => x.t), saber: (s.state||{}).saber};")
    ok(st['r'] == ['Um mascarado roubou o carro de Mase'], 'boato sem o nome do autor')
    ok(st['rep'] == ['Aldeia'], 'reputação de quem não sabe sai; o resto fica')
    ok(st['mase'] == 'Não sabe quem é o mascarado.', 'ficha corrigida')
    ok(st['saber'].startswith('Só Derek sabe'), 'quem sabe o quê corrigido')
    pg.click('[data-mx=leak-undo]'); pg.wait_for_timeout(300)
    st = ev("const s = M.S.story; return {r: s.rumors.map(x => x.fato), rep: s.rep.map(x => x.grupo)};")
    ok(st['r'] == [name + ' roubou o carro de Mase'] and st['rep'] == ['Polícia', 'Aldeia'], 'Desfazer correções volta tudo')
    pg.evaluate("() => { window.__leak = {mudancas: []}; }")
    pg.click('[data-mx=leak]'); pg.wait_for_timeout(900)
    ok('Nenhum vazamento' in pg.inner_text('#io'), 'sem vazamento, diz que está tudo certo')
    pg.click('#io-acts >> text=Fechar'); pg.wait_for_timeout(150)
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # Voltar desfaz uma descoberta feita pelo anotador
    pg.fill('#in', 'Oi'); pg.click('#b-send'); pg.wait_for_timeout(1800)
    sid2 = ev("return M.S.story.secrets[0].id;")
    pg.evaluate("id => { window.__keep = {estado:{lugar:'Rua'}, lore:[], segredos:[{id, sabem:['Mase']}]}; }", sid2)
    pg.click('#b-memory'); pg.wait_for_timeout(300); pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    ok('Mase' in ev("return M.S.story.secrets[0].sabem;"), 'Mase descobriu')
    pg.evaluate("() => { window.__keep = null; }")
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)
    pg.click('.msg.tau:last-of-type [data-act=undo]'); pg.wait_for_timeout(500)
    ok('Mase' not in ev("return M.S.story.secrets[0].sabem;"), 'Voltar desfaz a descoberta')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
