# Modo jogo (28/12/2026): bloco escondido na resposta, palco, falas em páginas, escolhas, missões, vínculo, calor,
# conquistas, finais, voltar/regerar, backup e o conserto do índice (expressões e lixeira ao reabrir).
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
URL = 'https://artifact.test/'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
vis = lambda pg, s: pg.evaluate("s => { const e = document.querySelector(s); return !!e && e.checkVisibility(); }", s)
SAY = '*Tau para na beira da mata e olha para trás. A luz some depressa entre as árvores, e um pássaro grita longe.*\n\n"Você fica." *Aponta o chão com a lança, sem raiva.* "Aqui. Perto do fogo."\n\n*Ele espera, com o queixo erguido, até você decidir.*'
G = {'lugar': 'Beira da mata', 'tipo': 'mata', 'dia': 2, 'hora': '19:40', 'clima': 'chuva', 'vinculo': {'confianca': 36, 'afeto': 30, 'tensao': 44, 'porque': 'ficou perto do fogo'}, 'calor': 0, 'nova_missao': 'Descobrir o que Tau esconde na mata', 'escolhas': ['*Sento perto do fogo.*', '“E se eu não quiser?”', '*Entro na mata sem dizer nada.*']}
def skip(pg):
    n = 0
    while vis(pg, '#g-next') and n < 40: pg.click('#g-next'); pg.wait_for_timeout(60); n += 1
    if vis(pg, '#g-box .g-text'): pg.click('#g-box .g-text')  # completa o texto que ainda está aparecendo
    return n
def page(b, real=True, **k):
    cx = b.new_context(viewport={'width': 412, 'height': 915}, has_touch=True, is_mobile=True, **k); pg = cx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1;")
    if real: pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900); return pg
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []; pg = page(b); M = 'window.__mesa'; ev = lambda s: pg.evaluate("() => { const M = window.__mesa, S = M.S, st = S.story; " + s + " }")
    # leitura do bloco
    r = pg.evaluate("""() => { const P = window.__mesa.gameParse, s = window.__mesa.stripPlan; return {
      ok: P('*Cena.*\\n\\n<jogo>{"lugar":"Cais","tipo":"agua","hora":"9:05","calor":9,"escolhas":["a","b","c","d"]}</jogo>'),
      cut: P('*Cena.* <jogo>{"lugar":"Cais","escolhas":["*Corro.*","*Fic'), semtag: P('*Cena.*\\n{"lugar":"Cais","escolhas":["x"]}'), nada: P('*Só a cena.*'), lixo: P('<jogo>oi</jogo>'),
      strip: s('*Cena.*\\n\\n<jogo>{"a":1}</jogo>'), live: s('*Cena.*\\n\\n<jog', true), live2: s('*Cena.*\\n<jogo>{"lug', true), html: P('<jogo>{"lugar":"<img src=x onerror=alert(1)>","escolhas":["<b>x</b>"]}</jogo>')}; }""")
    ok(r['ok']['lugar'] == 'Cais' and r['ok']['heat'] == 5 and len(r['ok']['ch']) == 3 and r['ok']['hora'] == '9:05', 'bloco lido, com limites (calor até 5, 3 escolhas)')
    ok(r['cut']['lugar'] == 'Cais' and r['cut']['ch'] == ['*Corro.*'], 'bloco cortado no meio ainda aproveita o que chegou')
    ok(r['semtag']['ch'] == ['x'] and r['nada'] is None and r['lixo'] is None, 'sem etiqueta funciona; sem bloco ou lixo dá nulo')
    ok(r['strip'] == '*Cena.*' and r['live'] == '*Cena.*' and r['live2'] == '*Cena.*', 'o jogador nunca vê o bloco, nem no meio da escrita')
    ok('<' not in r['html']['lugar'] and '<' not in r['html']['ch'][0], 'sem HTML vindo do modelo')
    pages = pg.evaluate("t => window.__mesa.gamePages(t)", '*' + 'Uma frase comprida de narração que segue. ' * 14 + '*\n\n"' + 'Uma fala longa também. ' * 16 + '"')
    ok(len(pages) > 3 and all(x.count('*') % 2 == 0 and x.count('"') % 2 == 0 and len(x) <= 340 for x in pages), f'páginas curtas, com itálico e fala fechados ({len(pages)}, maior {max(map(len, pages))})')
    kinds = pg.evaluate("() => Object.keys(window.__mesa.SCN).flatMap(k => ['noite','manha','dia','tarde'].map(t => { const d = document.createElement('div'); d.innerHTML = window.__mesa.sceneSvg(k, t, 'x', 'tempestade'); return d.querySelectorAll('svg *').length > 8 && !/NaN|undefined/.test(d.innerHTML); }))")
    ok(len(kinds) == 64 and all(kinds), '16 cenários × 4 horários desenhados sem erro')
    # conversa normal: convite, sem bloco no pedido
    pg.click('#lib [data-act=quick][data-id=tau]'); pg.wait_for_timeout(900)
    ok(vis(pg, '#msgs .g-try') and vis(pg, '#b-game') and not vis(pg, '#gstage'), 'conversa normal: convite e botão do Modo jogo no topo')
    pg.fill('#in', 'Oi.'); pg.click('#b-send'); pg.wait_for_timeout(1000)
    ok('MODO JOGO' not in ev("return JSON.stringify(window.__calls.filter(c => typeof c.input !== 'string'))"), 'na conversa normal o pedido não muda')
    # entra no modo jogo
    pg.evaluate("window.__gask = ''"); pg.click('#b-game'); pg.wait_for_timeout(700)
    ok(vis(pg, '#gstage') and vis(pg, '#g-box') and not vis(pg, '#log') and not vis(pg, '.top') and vis(pg, '#in'), 'palco no lugar da conversa; dá para escrever')
    skip(pg); pg.wait_for_timeout(700)
    ok(vis(pg, '.g-opts .go') and 'escolhas' in pg.inner_text('.g-opts').lower(), 'resposta sem bloco: botão para pedir escolhas')
    ok(ev("return st.game.at") in ('', None) and not vis(pg, '.g-time'), 'sem hora certa, não mostra hora inventada')
    pg.evaluate("([s, g]) => { window.__say = s; window.__game = g; window.__calls = []; window.__slow = 12; }", [SAY, G])
    pg.fill('#in', '*Fico parado.*'); pg.click('#b-send'); pg.wait_for_timeout(150)
    ok(not vis(pg, '.g-opts'), 'enquanto o narrador escreve, sem escolhas'); mid = pg.inner_text('#g-box')
    ok('jogo' not in mid and '{' not in mid, 'o bloco não vaza na tela durante a escrita'); pg.wait_for_timeout(1500)
    main = ev("return window.__calls.filter(c => typeof c.input !== 'string').length"); extra = ev("return window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('motor de um jogo')).length")
    ok(main == 1 and extra == 0, f'uma resposta, nenhuma consulta extra para as escolhas ({main}, {extra})')
    ok('MODO JOGO' in ev("return JSON.stringify(window.__calls)") and 'jogo>' not in ev("return st.messages[st.messages.length-1].text"), 'pedido traz as regras do bloco; o texto guardado vem limpo')
    n = skip(pg); pg.wait_for_timeout(500)
    ok(n >= 1 and vis(pg, '.g-offer') and pg.locator('.g-opt').count() == 0, 'missão nova vem sozinha no fim da fala, sem escolhas junto')
    ok(vis(pg, '.g-time') and '19:40' in pg.inner_text('.g-time') and 'dia 2' in pg.inner_text('.g-time'), 'hora e dia da história no HUD')
    ok(pg.query_selector('#g-bgs .g-wx.chuva') is not None and ev("return M.gamePlace(st).k") == 'mata', 'cenário certo, com chuva')
    ok(ev("return st.bond.c") == 36 and not vis(pg, '#g-vin'), 'vínculo atualizado pela resposta, e fechado até você tocar no rosto')
    pg.click('#gport'); pg.wait_for_timeout(200); ok(vis(pg, '#g-bars') and '36' in pg.inner_text('#g-vin') and pg.get_attribute('#gport', 'aria-expanded') == 'true', 'tocar no rosto abre o vínculo')
    pg.click('#g-vin h3'); pg.wait_for_timeout(150); ok(not vis(pg, '#g-vin'), 'tocar de novo fecha')
    ok(ev("return !!(S.index.ach||{}).start"), 'conquista de entrada')
    # missão nova
    ok('Descobrir o que Tau' in pg.inner_text('.g-offer'), 'narrador oferece uma missão'); pg.click('.g-offer button >> nth=0'); pg.wait_for_timeout(300)
    ok(ev("return st.goals.length") == 1 and vis(pg, '.g-goal') and not vis(pg, '.g-offer'), 'Aceitar põe a missão na tela')
    ok(pg.locator('.g-opt').count() == 3 and 'Sento perto do fogo' in pg.inner_text('.g-opts'), 'e aí as 3 escolhas aparecem')
    over = pg.evaluate("() => { const R = s => document.querySelector(s).getBoundingClientRect(); return R('#g-ops').top < R('#g-box').bottom - 1 || R('#g-ops').bottom > R('.composer').top + 1; }")
    ok(not over, 'as escolhas ficam entre a fala e a caixa de escrever, sem cobrir nada')
    gid = ev("return st.goals[0].id"); key = ev("return st.messages.length")
    # escolha envia; missão cumprida; calor; vínculo com freio
    g2 = dict(G, nova_missao='', calor=3, missoes=[{'id': gid, 'status': 'feito'}], vinculo={'confianca': 95, 'afeto': 33, 'tensao': 40, 'porque': 'x'}, lugar='Aldeia', tipo='aldeia', hora='21:10', escolhas=['a', 'b', 'c'])
    pg.evaluate("g => { window.__game = g; window.__slow = 0; }", g2); pg.click('.g-opt .go >> nth=0'); pg.wait_for_timeout(900)
    ok(ev("return st.messages[st.messages.length-2].text") == '*Sento perto do fogo.*', 'tocar numa escolha envia a ação')
    ok(ev("return st.goals[0].s") == 'feito' and not vis(pg, '.g-band'), 'missão cumprida, mas o aviso espera você ler'); skip(pg); pg.wait_for_timeout(600)
    for _ in range(12):
        if vis(pg, '.g-band'): break
        pg.wait_for_timeout(500)
    ok(vis(pg, '.g-band') and 'Missão cumprida' in pg.inner_text('.g-band'), 'faixa de missão cumprida no fim da fala')
    ok(ev("return st.bond.c") == 51 and ev("return st.heat") == 3 and vis(pg, '.g-heat'), 'vínculo anda no máximo 15 por vez; calor na tela')
    ok(ev("return !!S.index.ach.feito1 && !!S.index.ach.missao1"), 'conquistas de missão')
    # regerar volta o estado antes de aplicar de novo
    pg.evaluate("g => { window.__game = g; }", dict(g2, calor=1, missoes=[], vinculo={'confianca': 38, 'afeto': 31, 'tensao': 44, 'porque': 'y'}, lugar='Praia'))
    pg.click('#g-pause'); pg.wait_for_timeout(300); pg.click('.gmenu button:has-text("Refazer")'); pg.wait_for_timeout(1200)
    ok(ev("return st.bond.c") == 38 and ev("return st.heat") == 1 and ev("return st.goals[0].s") == 'ativo', 'Refazer a cena desfaz vínculo, calor e missão da versão anterior')
    ok(ev("return st.messages.length") == key + 2 and ev("return Object.keys(st.messages[st.messages.length-1].gv).length") == 2, 'cada versão guarda o próprio bloco')
    # histórico, ferramentas, escrever
    pg.click('#g-log'); pg.wait_for_timeout(300); ok(vis(pg, '#log') and not vis(pg, '#g-box') and vis(pg, '#msgs .msg.tau .acts .more'), 'histórico mostra a conversa com os botões de sempre')
    pg.locator('#msgs .msg.tau [data-act=swipe]').first.click(); pg.wait_for_timeout(500); ok(ev("return st.bond.c") == 51 and ev("return st.heat") == 3, 'voltar para a outra versão traz o estado dela')
    pg.click('#g-log'); pg.wait_for_timeout(300); ok(vis(pg, '#g-box') and not vis(pg, '#log'), 'e volta para a cena'); skip(pg)
    pg.click('#g-tools'); pg.wait_for_timeout(200); ok(vis(pg, '#b-dir') and vis(pg, '#b-dice'), '＋ mostra as ferramentas'); pg.click('#g-tools')
    pg.wait_for_timeout(300); pg.locator('.g-opt .ed').first.click(); ok(pg.input_value('#in') == 'a', 'lápis põe a escolha na caixa para editar'); pg.fill('#in', '')
    # cenário trocado
    pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('.gmenu button:has-text("Trocar o cenário")'); pg.wait_for_timeout(200)
    pg.set_input_files('#bg-file', os.path.join(HERE, '..', '..', 'icon-512.png')); pg.wait_for_timeout(1200)
    ok(pg.query_selector('#g-bgs img') is not None and ev("return Object.keys(st.game.bg).length") == 1, 'imagem própria vira o cenário deste lugar')
    # final
    pg.evaluate("g => { window.__game = g; window.__calls = []; }", dict(g2, missoes=[], final='O fogo apagado')); pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('.gmenu button:has-text("Dar um final")'); pg.wait_for_timeout(200)
    pg.fill('#fin-in', 'Alex vai embora de canoa'); pg.click('#io-acts button:has-text("Escrever o final")'); pg.wait_for_timeout(1000)
    ok('Alex vai embora de canoa' in ev("return JSON.stringify(window.__calls)") and '\\"final\\"' in ev("return JSON.stringify(window.__calls)"), 'final pedido com o desejo do jogador')
    skip(pg); pg.wait_for_timeout(200)
    ok(ev("return (S.index.ends||[]).map(x => x.t).join()") == 'O fogo apagado' and ev("return !!S.index.ach.final1"), 'final entra na coleção')
    pg.evaluate("g => { window.__game = g; }", dict(g2, final='Não pedido')); pg.fill('#in', 'E agora?'); pg.click('#b-send'); pg.wait_for_timeout(900)
    ok(ev("return S.index.ends.length") == 1, 'final que ninguém pediu não conta')
    # anotador não conta o vínculo duas vezes
    ok('"vinculo"' not in ev("const c = window.__calls.filter(c => typeof c.input === 'string' && c.input.includes('anotador de continuidade')); return c.length ? c.pop().input : ''"), 'o anotador não mexe de novo no vínculo')
    # pausa, conquistas
    pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('.gmenu button:has-text("Conquistas")'); pg.wait_for_timeout(300)
    ok(pg.locator('.achs li').count() >= 24 and 'O fogo apagado' in pg.inner_text('#ach-box'), 'painel de conquistas e finais'); pg.click('#b-close'); pg.wait_for_timeout(200)
    # erro no meio
    pg.evaluate("() => { window.__smp = window.__mesa.S.sample; window.__mesa.S.sample = async () => { throw {code: 'upstream_error'}; }; }"); pg.fill('#in', 'Oi?'); pg.click('#b-send'); pg.wait_for_timeout(500)
    ok('Tentar de novo' in pg.inner_text('#g-box'), 'erro aparece na caixa, com Tentar de novo')
    # achados da revisão independente (28/12): cada um era um defeito de verdade
    pg.evaluate("() => { window.__n0 = window.__mesa.S.story.messages.length; window.__mesa.S.sample = window.__smp; }"); pg.evaluate("g => { window.__game = g; window.__slow = 120; }", dict(G, nova_missao='', hora='23:55', dia=9, calor=2, lugar='Gruta', tipo='montanha', vinculo={'confianca': 60, 'afeto': 40, 'tensao': 40, 'porque': 'x'}))
    ev("st.bond = {c: 50, a: 40, t: 40}; st.heat = 1; st.clock = {day: 5, min: 600}; return 1"); pg.click('#g-box [data-act=retry]'); pg.wait_for_timeout(350)
    ok(ev("return S.busy") and ev("return st.messages.length") == ev("return window.__n0"), 'Tentar de novo funciona dentro do palco')
    pg.click('.g-ib >> nth=0'); pg.wait_for_timeout(200); ok(ev("return S.view") == 'chat', 'não dá para sair da história no meio da resposta'); pg.wait_for_timeout(3500)
    ok('23:55' not in pg.inner_text('#g-hud') and vis(pg, '#g-next'), 'hora e lugar novos só aparecem quando você termina de ler'); skip(pg); pg.wait_for_timeout(300)
    ok('23:55' in pg.inner_text('#g-hud') and vis(pg, '.g-heat'), 'e aparecem no fim da fala')
    b0 = ev("return [st.bond.c, st.heat].join()")
    ev("const m = st.messages[st.messages.length-1]; m.text = m.text.replace('Tau', 'Ele'); m.alts[m.ai] = m.text; M.renderLog(); M.afterEdit(st.messages.length-1); return 1"); pg.wait_for_timeout(600)
    ok(ev("return [st.bond.c, st.heat].join()") == b0 and 'Ele para na beira' in ev("return M.GM.pages.join(' ')"), 'editar o texto mantém vínculo e calor, e o palco mostra o texto novo')
    pg.evaluate("window.__calls = []; window.__fix = '*Ele sorri.* \"Fica.\"'"); pg.evaluate("() => window.__mesa.fixReply('troque o sorriso')"); pg.wait_for_timeout(900)
    ok(ev("return [st.bond.c, st.heat].join()") == b0 and ev("return window.__calls.filter(c => String(c.input).includes('motor de um jogo')).length") == 0, 'corrigir a resposta não conta o vínculo de novo nem gasta consulta'); skip(pg)
    pg.fill('#in', 'texto pela metade'); pg.wait_for_timeout(100); pg.evaluate("window.__slow = 0"); pg.click('.g-opt .go >> nth=0'); pg.wait_for_timeout(900); ok(pg.input_value('#in') == 'texto pela metade', 'tocar numa escolha não apaga o que você estava escrevendo'); pg.fill('#in', '')
    n0 = ev("return st.messages.length"); pg.evaluate("window.__keepsay = window.__say; window.__say = ' '; window.__game = Object.assign({}, window.__game)"); skip(pg); pg.fill('#in', 'Vazio?'); pg.click('#b-send'); pg.wait_for_timeout(900)
    ok(ev("return st.messages.length") == n0 + 1 and ev("return st.messages.every(m => m.text.trim())") and vis(pg, '#g-box [data-act=retry]'), 'resposta só com o bloco vira erro, nunca mensagem vazia')
    pg.evaluate("() => { window.__say = window.__keepsay; window.__mesa.S.sample = (i, o) => new Promise((r, j) => { o && o.signal && o.signal.addEventListener('abort', () => j({code: 'cancelled'})); }); }"); pg.click('#g-box [data-act=retry]'); pg.wait_for_timeout(300); pg.click('#b-stop'); pg.wait_for_timeout(500)
    ok('Vazio?' in pg.inner_text('#g-box') and 'Gerar a resposta' in pg.inner_text('#g-box'), 'parar antes do texto mantém a sua ação na tela, com Gerar a resposta')
    pg.evaluate("() => { window.__mesa.S.sample = window.__smp; }"); pg.evaluate("g => { window.__game = g; }", dict(G, nova_missao='Achar a gruta')); pg.click('#g-box .nx'); pg.wait_for_timeout(900); skip(pg); pg.wait_for_timeout(300); pg.click('.g-offer button >> nth=0'); pg.wait_for_timeout(200)
    ev("const g = st.goals.find(x => x.t === 'Achar a gruta'); M.goalEdit(st, l => l.filter(x => x.id !== g.id)); return 1"); pg.evaluate("g => { window.__game = g; }", G); pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('.gmenu button:has-text("Refazer")'); pg.wait_for_timeout(900); skip(pg)
    ok(not ev("return st.goals.some(x => x.t === 'Achar a gruta')"), 'missão removida não volta ao refazer a cena')
    pg.click('#g-pause'); pg.wait_for_timeout(200); ok(vis(pg, '.gmenu button:has-text("Outra versão")') if False else 'Outra versão (2 de 2)' in pg.inner_text('.gmenu'), 'Pausa troca de versão'); pg.click('#b-close'); pg.wait_for_timeout(200)
    # foto que não muda com a expressão
    pg.evaluate("""async () => { const M = window.__mesa, S = M.S, px = c => { const k = document.createElement('canvas'); k.width = k.height = 8; const x = k.getContext('2d'); x.fillStyle = c; x.fillRect(0, 0, 8, 8); return k.toDataURL(); };
      await S.store.setImg('gx1', px('red')); S.chars.get('tau').portrait = px('blue'); S.index.looks = {tau: {expr: {feliz: 'gx1'}, upd: 1}}; const m = S.story.messages[S.story.messages.length - 1]; m.text = '*Ele sorri, feliz, e ri alto.* "Haha!"'; m.alts[m.ai] = m.text; M.renderLog(); }"""); pg.wait_for_timeout(500)
    bg = lambda s: pg.evaluate("s => document.querySelector(s + ' img').src", s); a1 = bg('#gport .im')
    pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('#game-box .seg button:has-text("Sempre a mesma")'); pg.wait_for_timeout(300); pg.click('#b-close'); pg.wait_for_timeout(300); a2 = bg('#gport .im'); hist = ev("return [...document.querySelectorAll('#msgs .msg.tau .who .mini')].pop().style.backgroundImage")
    ok(a1 != a2 and ev("return S.index.looks.tau.fix") and ev("return S.index.looks.tau.expr.feliz") == 'gx1', 'Sempre a mesma: a foto para de mudar e as expressões continuam guardadas')
    ok(hist == ev("return 'url(\"' + S.chars.get('tau').portrait + '\")'"), 'vale também para a foto na conversa normal')
    pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('#game-box .seg button:has-text("Muda com a expressão")'); pg.wait_for_timeout(300); pg.click('#b-close'); pg.wait_for_timeout(300); ok(bg('#gport .im') == a1, 'e volta a mudar quando você quiser')
    # achados do Satanás (31/12/2026)
    longa = '\n\n'.join('*Tau anda pela mata e aponta a trilha número %d, sem pressa nenhuma, enquanto a chuva cai nas folhas largas.* "Vem comigo, é por aqui, não olha para trás agora."' % i for i in range(9))
    def fala(t, g, txt='Oi.'): pg.evaluate("([t, g]) => { window.__say = t; window.__game = g; window.__slow = 0; }", [t, g]); pg.fill('#in', txt); pg.click('#b-send'); pg.wait_for_timeout(900)
    ev("M.goalEdit(st, l => l.concat({id: 'gz', t: 'Achar o barco', s: 'ativo'})); return 1"); fala(longa, dict(G, nova_missao='', missoes=[{'id': 'gz', 'status': 'feito'}]))
    ok(vis(pg, '#g-next') and vis(pg, '#g-skip') and not vis(pg, '.g-band'), 'fala longa: tem Pular e o aviso espera')
    fala(longa, dict(G, nova_missao=''), 'Respondo antes de ler tudo.'); pg.wait_for_timeout(200)
    ok(vis(pg, '.g-band') and 'Achar o barco' in pg.inner_text('.g-band'), 'responder antes do fim não apaga o aviso de missão cumprida')
    pg.click('#g-skip'); pg.wait_for_timeout(400); ok(vis(pg, '.g-opts') and not vis(pg, '#g-next') and not vis(pg, '#g-skip'), 'Pular vai direto às escolhas')
    np = ev("return M.GM.pages.length"); ev("M.persist(true); return 1"); sid = ev("return st.id"); pg.evaluate("document.querySelector('#b-home').click()"); pg.wait_for_timeout(500); pg.evaluate("id => document.querySelector('[data-act=resume][data-id=\"' + id + '\"]').click()", sid); pg.wait_for_timeout(700)
    ok(np > 2 and ev("return M.GM.page") == np - 1 and vis(pg, '.g-opts'), 'reabrir uma fala já lida mostra o fim e as escolhas')
    ev("st.game.ch = false; return 1"); s1 = pg.evaluate("() => window.__mesa.gameSpec(window.__mesa.S.story)"); s2 = pg.evaluate("() => window.__mesa.gameSpec(window.__mesa.S.story, true)"); ok('escolhas' not in s1 and 'escolhas' in s2, 'Só escrever não pede escolhas ao narrador'); ev("st.game.ch = true; return 1")
    ev("S.chars.set('nina', M.normChar({id: 'nina', name: 'Nina', role: 'char'})); st.cast = ['nina']; return 1"); fala('*Nina entra com a chave na mão.* "Pegaram o carro."', dict(G, nova_missao='')); skip(pg)
    ok(pg.inner_text('.g-name').strip() == 'Nina' and pg.inner_text('#gport .im').strip() == 'N', 'etiqueta e retrato são da mesma pessoa')
    fala('*Tau olha a trilha.* "A Nina ligou."', dict(G, nova_missao='')); skip(pg); ok(pg.inner_text('.g-name').strip() == 'Tau', 'nome citado dentro da fala não troca quem está falando'); ev("st.cast = []; return 1")
    ev("const m = st.messages[st.messages.length - 1]; m.cut = true; m.gv = {}; m.gt = 1; M.renderLog(); return 1"); pg.wait_for_timeout(300); skip(pg)
    ok(vis(pg, '.g-cut button') and pg.evaluate("() => !!document.querySelector('#g-bgs .g-wx.chuva')"), 'resposta cortada avisa no palco, e a chuva continua'); ev("st.messages[st.messages.length - 1].cut = false; return 1")
    n0 = ev("return (S.index.ends || []).length"); pg.evaluate("window.__gask = '<jogo>{\"lugar\":\"Cais\",\"final\":\"A última volta\",\"escolhas\":[\"a\"]}</jogo>'")
    def final():
        pg.evaluate("() => { window.__say = '*O barco some.*'; window.__game = null; }"); pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('.gmenu button:has-text("Dar um final")'); pg.wait_for_timeout(300); pg.click('#io button:has-text("Escrever o final")'); pg.wait_for_timeout(1200); skip(pg); pg.wait_for_timeout(900)
    final(); ok(ev("return (S.index.ends || []).length") == n0 + 1 and ev("return S.index.ends[S.index.ends.length - 1].t") == 'A última volta', 'final sem bloco entra na coleção com o título pedido depois')
    pg.evaluate("window.__gask = ''"); final(); ok(ev("return (S.index.ends || []).length") == n0 + 2 and ev("return S.index.ends[S.index.ends.length - 1].t").startswith('Final em'), 'sem título nenhum, o final entra mesmo assim')
    pg.click('#g-pause'); pg.wait_for_timeout(200); ok(not vis(pg, '.g-radar'), 'sem mapa, sem radar na Pausa'); pg.click('#b-close'); pg.wait_for_timeout(200); ev("st.map = {nodes: [{n: 'Aldeia', x: 20, y: 20}, {n: 'Cais', x: 80, y: 60}], edges: [{a: 'Aldeia', b: 'Cais'}]}; M.renderLog(); return 1"); pg.click('#g-pause'); pg.wait_for_timeout(200); ok(vis(pg, '.g-radar'), 'com mapa, o radar aparece ao lado de Pessoas e lugares'); pg.click('#b-close'); pg.wait_for_timeout(200)
    fs0 = pg.evaluate("() => { const M = window.__mesa, f = M.prefs.fs; M.prefs.fs = 'gg'; M.applyTheme(); return f; }"); fala(longa, dict(G, nova_missao='')); big = []
    for _ in range(40):
        big.append(pg.evaluate("() => { const t = document.querySelector('#g-box .g-text'); return t.scrollHeight - t.clientHeight; }"))
        if not vis(pg, '#g-next'): break
        pg.evaluate("() => { const M = window.__mesa; if (M.GM.typeEnd) M.GM.typeEnd(); document.querySelector('#g-next').click(); }"); pg.wait_for_timeout(80)
    ok(max(big) <= 12, f'letra muito grande: nada escondido ({len(big)} páginas, sobra {max(big)})'); pg.evaluate("f => { const M = window.__mesa; M.prefs.fs = f; M.applyTheme(); }", fs0)
    # som não quebra
    pg.evaluate("() => { const P = window.__mesa.prefs; P.gsnd = false; }"); pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('#game-box .seg button:has-text("Ligado")'); pg.wait_for_timeout(400); ok(ev("return M.prefs.gsnd") is True, 'som liga sem erro, pela Pausa'); pg.click('#game-box .seg button:has-text("Desligado")')
    # ajustar o rosto: o ajuste fica depois de fechar, e volta ao padrão
    pg.click('#game-box button:has-text("Ajustar o rosto")'); pg.wait_for_timeout(300); y0 = ev("return M.cenaFoto(S.char).y"); pg.focus('.facebox')
    for _ in range(4): pg.keyboard.press('ArrowUp')
    pg.click('#io-acts button:has-text("Salvar")'); pg.wait_for_timeout(400); y1 = ev("return M.cenaFoto(S.char).y"); ok(y1 > y0 and vis(pg, '#game-box'), f'ajustar o rosto guarda o novo ponto ({y0} → {y1}) e volta para a Pausa')
    pg.click('#game-box button:has-text("Ajustar o rosto")'); pg.wait_for_timeout(300); pg.click('#io-acts button:has-text("Voltar ao padrão")'); pg.wait_for_timeout(300); ok(ev("return M.cenaFoto(S.char).y") == y0, 'e dá para voltar ao padrão'); 
    pg.click('#game-box button:has-text("Ajustar o rosto")'); pg.wait_for_timeout(300); pg.set_input_files('#face-file', os.path.join(HERE, '..', '..', 'icon-512.png')); pg.wait_for_timeout(900); ok(bool(ev("return M.cenaFoto(S.char).big")), 'trocar a foto da cena guarda a foto grande'); pg.focus('.facebox')
    for _ in range(4): pg.keyboard.press('ArrowUp')
    pg.click('#io-acts button:has-text("Salvar")'); pg.wait_for_timeout(500); ok(ev("return M.fotoOf(S.char).y") > 20, 'e o ajuste vale para ela'); pg.click('#b-close'); pg.wait_for_timeout(200)
    # sair
    pg.click('#g-pause'); pg.wait_for_timeout(200); pg.click('#game-box button:has-text("Sair do Modo jogo")'); pg.wait_for_timeout(400)
    ok(vis(pg, '#log') and vis(pg, '.top') and not vis(pg, '#gstage') and not ev("return st.game.on"), 'sair volta à conversa normal'); ok(pg.evaluate("document.querySelector('#in').placeholder") == 'O que você faz ou diz?', 'caixa volta ao texto normal')
    pg.click('#b-home'); pg.wait_for_timeout(300); ok(not pg.evaluate("document.querySelector('#app').classList.contains('game')"), 'biblioteca sem o visual do jogo')
    # limpeza de dados estranhos
    ok(pg.evaluate("() => { const st = {game: {on: 1, bg: 'x', pl: [{n: 5}, {n: 'Cais', k: 'zzz'}]}, heat: 99}; window.__mesa.cleanExtras(st); return JSON.stringify([st.game.on, st.game.bg, st.game.pl, st.heat]); }") == '[true,{},[{"n":"Cais","k":""}],5]', 'dados estranhos importados são limpos')
    # reabrir (armazenamento do navegador): expressões, lixeira e conquistas sobrevivem
    pg = page(b, real=False)
    pg.evaluate("async () => { const S = window.__mesa.S; S.index.looks = {tau: {expr: {feliz: 'g1'}, upd: 1}}; S.index.trash = [{kind: 'story', id: 'zz', name: 'x', at: Date.now()}]; S.index.ach = {start: {at: 5, c: 'Tau'}}; await S.store.setIndex(S.index); }")
    pg.reload(); pg.wait_for_timeout(900)
    ok(pg.evaluate("() => { const i = window.__mesa.S.index; return !!(i.looks && i.looks.tau && i.trash && i.trash.length === 1 && i.ach && i.ach.start); }"), 'reabrir o app mantém expressões, lixeira e conquistas')
    # voltar do celular, fora do Claude: uma camada por vez
    if not pg.evaluate("() => window.__mesa.IN_CLAUDE"):
        pg.evaluate("() => window.__mesa.showSetup(window.__mesa.S.chars.get('tau'))"); pg.wait_for_timeout(300); pg.click('#setup-form button[type=submit]'); pg.wait_for_timeout(700)
        pg.evaluate("() => { const M = window.__mesa; if (!(M.S.story.game && M.S.story.game.on)) M.gameToggle(M.S.story, true); }"); pg.wait_for_timeout(400)
        pg.click('#gport'); pg.wait_for_timeout(200); pg.evaluate("history.back()"); pg.wait_for_timeout(400); ok(not vis(pg, '#g-vin') and pg.evaluate("window.__mesa.S.view") == 'chat', 'voltar do celular fecha só o vínculo')
        pg.click('#g-log'); pg.wait_for_timeout(200); pg.evaluate("history.back()"); pg.wait_for_timeout(400); ok(vis(pg, '#g-box') and not vis(pg, '#log'), 'depois volta do roteiro para a cena')
        pg.evaluate("history.back()"); pg.wait_for_timeout(500); ok(pg.evaluate("window.__mesa.S.view") == 'library', 'e só então sai para o menu')
    # história nova já vem no Modo jogo; o botão da história não muda o padrão, e a tela de início deixa trocar
    cx = b.new_context(viewport={'width': 412, 'height': 915}, has_touch=True, is_mobile=True); pg = cx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1; window.__MESA_GAME = 1;"); pg.add_init_script(MOCK)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(900)
    on = lambda: pg.evaluate("() => { const st = window.__mesa.S.story; return !!(st.game && st.game.on); }")
    pg.click('#lib [data-act=quick][data-id=tau]'); pg.wait_for_timeout(900); ok(on() and vis(pg, '#gstage'), 'começo rápido abre no Modo jogo')
    pg.evaluate("() => window.__mesa.gameToggle(window.__mesa.S.story, false)"); pg.wait_for_timeout(700); old = pg.evaluate("() => window.__mesa.S.story.id")
    def setup(conv):
        pg.evaluate("() => window.__mesa.showSetup(window.__mesa.S.chars.get('tau'))"); pg.wait_for_timeout(400); sel = pg.evaluate("() => (document.querySelector('#s-game [aria-pressed=true], #s-game [aria-checked=true], #s-game .on') || {}).textContent || ''")
        if conv: pg.click('#s-game button:has-text("Roteiro")')
        pg.click('#setup-form button[type=submit]'); pg.wait_for_timeout(900); return sel
    s1 = setup(False); ok('jogo' in s1 and on(), 'depois de sair do jogo numa história, a próxima ainda vem ligada (%s)' % s1)
    setup(True); ok(not on() and vis(pg, '#log'), 'escolher Conversa no início vale'); s2 = setup(False); ok('jogo' in s2 and on(), 'e só para aquela história')
    pg.evaluate("id => window.__mesa.loadStory(id)", old); pg.wait_for_timeout(700); ok(not on(), 'história antiga em Conversa continua em Conversa')
    print('errors', errs); ok(not errs, 'sem erros de página')
