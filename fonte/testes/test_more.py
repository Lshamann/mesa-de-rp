# Testa: linha do tempo, humor do dia, mapa, recado ao voltar, fixar e trocar trecho, comparar versões, novo personagem no mesmo mundo e PDF.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    head = lambda: ev("return M.buildTurns(M.S.story, M.S.char, M.S.story.messages.length).turns[0].content;")
    pg.add_init_script("window.__MESA_TEST = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
    pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1500)
    pg.fill('#in', '*Ajudo a puxar a rede.*'); pg.click('#b-send'); pg.wait_for_timeout(1800)

    # linha do tempo e humor
    pg.evaluate("() => { window.__keep = {estado:{lugar:'Praia'}, lore:[], relogio:{dia:3, hora:'09:00'}, marco:'Tau me ensinou a puxar a rede', humor_do_dia:{humor:'animado', porque:'a pesca foi boa'}}; }")
    pg.click('#b-memory'); pg.wait_for_timeout(300); pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    kp = pg.evaluate("() => window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('anotador de continuidade')).pop().input")
    ok('"marco"' in kp and '"humor_do_dia"' in kp, 'anotador pede marco e humor do dia')
    tl = ev("return M.S.story.timeline;")
    ok(len(tl) == 1 and tl[0]['day'] == 3 and tl[0]['mid'], 'marco anotado com dia e mensagem')
    ok('Dia 3' in pg.inner_text('#mem-extra') and 'Tau me ensinou' in pg.inner_text('#mem-extra'), 'linha do tempo em Memória')
    ok('Humor de Tau hoje' in pg.inner_text('#mem-extra'), 'humor do dia em Memória')
    ok('HUMOR DE TAU HOJE: animado' in head(), 'humor entra no prompt')
    pg.click('.tlday button'); pg.wait_for_timeout(500)
    ok(pg.is_hidden('#sheet') or not pg.is_visible('#mem-extra'), 'tocar no marco vai até a mensagem')
    pg.evaluate("() => { window.__keep = {estado:{lugar:'Praia'}, lore:[], marco:'Tau me ensinou a puxar a rede'}; }")
    pg.click('#b-memory'); pg.wait_for_timeout(300); pg.click('[data-mx=st-up]'); pg.wait_for_timeout(900)
    ok(len(ev("return M.S.story.timeline;")) == 1, 'marco repetido não duplica')
    pg.evaluate("() => { window.__keep = null; }")
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # mapa
    ev("M.S.story.places = [{id:'l1', name:'Praia', tipo:'praia', vis:true}, {id:'l2', name:'Aldeia', tipo:'aldeia', vis:true}, {id:'l3', name:'Mata', tipo:'floresta', vis:false}]; M.persist();")
    ev("M.openSheet('memory');"); pg.wait_for_timeout(300)
    pg.click('#mem-extra button:has-text(\"Desenhar mapa\")'); pg.wait_for_timeout(900)
    m = ev("return M.S.story.map;")
    ok(m and len(m['nodes']) == 3 and len(m['edges']) == 2, 'mapa desenhado com lugares e ligações')
    ok(pg.query_selector('.mapsvg') is not None and len(pg.query_selector_all('.mapsvg .mnode')) == 3, 'mapa aparece em Memória')
    ok(len(pg.query_selector_all('.mapsvg .mnode.on')) == 1, 'onde a cena está fica marcado')
    ok('DISTÂNCIAS ENTRE LUGARES' in head() and 'Praia ↔ Aldeia: 15 min' in head(), 'distâncias entram no prompt')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)

    # recado ao voltar
    ev("M.S.story.note = {t:'*Na porta da cabana, um peixe embrulhado em folha.* \"Para você.\"', at: Date.now()}; M.renderLog();")
    ok(pg.is_visible('.recap.rnote') and 'deixou algo pra você' in pg.inner_text('.recap.rnote'), 'recado aparece como cartão')
    n0 = ev("return M.S.story.messages.length;")
    pg.click('.recap.rnote >> text=Colocar na história'); pg.wait_for_timeout(300)
    ok(ev("return M.S.story.messages.length;") == n0 + 1 and ev("return M.S.story.messages[M.S.story.messages.length-1].note;") is True, 'Colocar na história vira mensagem do narrador')

    # fixar e trocar trecho
    def select_in_last(word):
        pg.evaluate("""w => { const ms = [...document.querySelectorAll('#msgs .msg.tau .body')]; const b = ms[ms.length-1];
          const walker = document.createTreeWalker(b, NodeFilter.SHOW_TEXT); let n; while ((n = walker.nextNode())) { const i = n.textContent.indexOf(w); if (i >= 0) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + w.length); const s = getSelection(); s.removeAllRanges(); s.addRange(r); return; } } }""", word)
        pg.evaluate("document.dispatchEvent(new Event('selectionchange'))"); pg.wait_for_timeout(350)
    p0 = len(ev("return M.S.story.pins || [];"))
    select_in_last('Para você')
    ok(pg.is_visible('#selbar'), 'selecionar texto mostra a barra de trecho')
    pg.click('#sel-pin'); pg.wait_for_timeout(200)
    ok(len(ev("return M.S.story.pins;")) == p0 + 1 and ev("return M.S.story.pins[M.S.story.pins.length-1].t;") == 'Para você', 'trecho vira fato fixo')
    select_in_last('peixe embrulhado')
    pg.click('#sel-edit'); pg.wait_for_timeout(200)
    pg.fill('#io-body textarea', 'cesto de frutas'); pg.click('#io-acts >> text=Trocar'); pg.wait_for_timeout(300)
    last = ev("const m = M.S.story.messages[M.S.story.messages.length-1]; return {t: m.text, n: m.alts.length};")
    ok('cesto de frutas' in last['t'] and 'peixe embrulhado' not in last['t'] and last['n'] == 2, 'trocar trecho muda só o pedaço e guarda a versão anterior')

    # comparar versões
    pg.click('.msg.tau:last-of-type [data-act=cmp]'); pg.wait_for_timeout(200)
    ok(pg.is_visible('#io') and len(pg.query_selector_all('#io-body .cmpv')) == 2, 'comparar mostra as versões')
    pg.click('#io-body .cmpv >> text=Usar esta'); pg.wait_for_timeout(300)
    ok('peixe embrulhado' in ev("return M.S.story.messages[M.S.story.messages.length-1].text;"), 'Usar esta troca a versão na história')

    # PDF
    pdf = ev("const b = M.buildPdf(M.S.story); return b ? Array.from(b.slice(0, 8)).map(c => String.fromCharCode(c)).join('') + '|' + b.length + '|' + new TextDecoder('latin1').decode(b).includes('xref') : '';")
    ok(pdf.startswith('%PDF-1.4') and pdf.endswith('|true') and int(pdf.split('|')[1]) > 1000, 'PDF montado (cabeçalho, xref)')
    ok(pg.is_visible('#b-pdf') or pg.query_selector('#b-pdf') is not None, 'botão Baixar em PDF em Histórias')

    # novo personagem no mesmo mundo
    ev("M.openEditor(M.S.chars.get('tau'));"); pg.wait_for_timeout(400)
    nl = ev("return M.D.lore.length;")
    pg.click('[data-act=char-base]'); pg.wait_for_timeout(400)
    d = ev("return {name: M.D.name, lore: M.D.lore.length, isNew: M.D.isNew, scen: M.D.scenario.length, desc: M.D.description};")
    ok(d['name'] == '' and d['lore'] == nl and d['isNew'] and d['scen'] > 0 and not d['desc'], 'Novo neste mundo leva cenário e lore, sem a pessoa')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
