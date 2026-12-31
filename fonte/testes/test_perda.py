# Nada jogado se perde (31/12/2026): cada caso repete uma perda achada na revisão do Satanás.
import os, json, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
src = open(os.path.join(HERE, 'test_sync.py'), encoding='utf-8').read(); exec(src[src.index('GIST = {}'):src.index('with sync_playwright()')])
API = open(os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html'), encoding='utf-8').read()
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
U1, U2 = 'https://artifact.test/', 'https://mesa.test/app.html'; errs = []
MEN = {"id": "men", "name": "Lia", "role": "char", "description": "Lia tem 17 anos e trabalha na feira.", "openings": [{"id": "o", "label": "Feira", "text": "*Lia arruma as frutas.*"}], "updated": 5}
def st(id, n, upd, extra=''):
    ms = [{"id": f"{id}m{i}", "role": "assistant" if i % 2 == 0 else "user", "text": f"Fala {i} {extra}", **({"alts": [f"Fala {i} {extra}"], "ai": 0, "lore": []} if i % 2 == 0 else {})} for i in range(n)]
    return {"id": id, "charId": "tau", "charName": "Tau", "title": "História " + id, "created": 1, "updated": upd, "setup": {"name": "Alex", "pro": "ele", "look": "", "bio": "", "extra": ""}, "messages": ms, "memory": "", "notes": "", "archived": 0, "archiveChunks": 0}
def pack(*s, chars=()): return {"format": "mesa-rp-all-v1", "exported": 1, "chars": list(chars), "stories": [{"story": x, "archive": []} for x in s]}
with sync_playwright() as p:
    b = p.chromium.launch()
    def mk(api, extra='', cx=None):
        cx = cx or b.new_context(viewport={'width': 412, 'height': 900}); pg = cx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body='')); pg.route('https://api.github.com/**', gh_route)
        pg.route(U2 if api else U1, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=API if api else html)); pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1;")
        if not api: pg.add_init_script(MOCK)
        if extra: pg.add_init_script(extra)
        pg.goto(U2 if api else U1); pg.wait_for_timeout(900); return pg
    ev = lambda pg, js: pg.evaluate("async () => { const M = window.__mesa, S = M.S; " + js + " }")
    imp = lambda pg, o, q=False: pg.evaluate("async ([o, q]) => window.__mesa.importAllObj(o, {quiet: q})", [o, q])
    opn = lambda pg, id: (pg.evaluate("id => window.__mesa.loadStory(id)", id), pg.wait_for_timeout(500))
    # 1. sincronizar: abrir não conta como mudança; mudou nos dois, ficam as duas
    A, B = mk(True), mk(True)
    imp(A, pack(st('s1', 5, 1000)))
    for q in (A, B): q.evaluate("async t => { await window.__mesa.syncConnect(t, 'segredo123'); await window.__mesa.syncNow(false); }", TOK['ok'])
    ok(ev(B, "return S.index.stories.length") == 1, 'segundo aparelho recebeu a história')
    opn(B, 's1'); B.wait_for_timeout(900); ok(ev(B, "return S.index.stories[0].updated") == 1000, 'só abrir não muda a data da história')
    opn(A, 's1'); A.evaluate("() => { const S = window.__mesa.S; for (let i = 0; i < 8; i++) S.story.messages.push({id: 'novo' + i, role: i % 2 ? 'assistant' : 'user', text: 'Nova ' + i}); window.__mesa.persist(true); }"); A.wait_for_timeout(700)
    sync = lambda q: (q.evaluate("() => window.__mesa.syncNow(true)"), q.wait_for_timeout(500))
    sync(B); sync(A); sync(B)
    ok(ev(A, "return S.story.messages.length") == 13 and ev(B, "return (await S.store.getStory('s1')).messages.length") == 13 and ev(B, "return S.index.stories.length") == 1, 'jogou num e só abriu no outro: as 8 mensagens chegam, sem cópia à toa')
    for q, t in ((A, 'ladoA'), (B, 'ladoB')):
        if ev(q, "return S.story ? S.story.id : ''") != 's1': opn(q, 's1')
        q.evaluate("t => { const S = window.__mesa.S; S.story.messages.push({id: t, role: 'user', text: t}); window.__mesa.persist(true); }", t); q.wait_for_timeout(800)
    sync(A); sync(B); sync(A); sync(B)
    tx = "const o = []; for (const m of S.index.stories) o.push(...(await S.store.getStory(m.id)).messages.map(x => x.text)); return [S.index.stories.length, o.includes('ladoA') && o.includes('ladoB')]"
    ok(ev(A, tx) == [2, True] and ev(B, tx) == [2, True], f'mudou nos dois: as duas versões ficam, nos dois aparelhos {ev(A, tx)} {ev(B, tx)}')
    ev(A, "const f = S.store.getStory; S.store.getStory = async id => { if (id === 's1' && window.__quebra) throw 1; return f(id); }; window.__quebra = 1; S.story = null; S.view = 'library'; return 1"); g0 = list(GIST.values())[0]['updated_at']
    ev(A, "await M.syncNow(true); return 1"); ok(list(GIST.values())[0]['updated_at'] == g0, 'não envia cópia incompleta ao GitHub')
    ok(ev(A, "await M.allJSON(); return M.allJSON.bad") == 1, 'backup conta a história que não conseguiu ler')
    # conflito sem mensagem nova, história sem dados
    A2, B2 = mk(True), mk(True); GIST.clear(); imp(A2, pack(st('c1', 4, 1000)))
    for q in (A2, B2): q.evaluate("async t => { await window.__mesa.syncConnect(t, 'segredo123'); await window.__mesa.syncNow(false); }", TOK['ok'])
    sync(A2); sync(B2); opn(A2, 'c1'); opn(B2, 'c1'); ev(A2, "S.story.memory = 'escrevi no A'; M.persist(true); return 1"); A2.wait_for_timeout(700); ev(B2, "S.story.messages.push({id: 'bb', role: 'user', text: 'joguei no B'}); M.persist(true); return 1"); B2.wait_for_timeout(700)
    sync(A2); sync(B2); sync(A2); tm = "const o = []; for (const m of S.index.stories) { const s = await S.store.getStory(m.id); if (s) o.push(s.memory + '|' + s.messages.some(x => x.id === 'bb')); } return o.sort()"
    ok(ev(A2, tm) == ['escrevi no A|false', '|true'] or sorted(ev(A2, tm)) == sorted(['escrevi no A|false', '|true']), f'memória num aparelho e jogada no outro: ficam as duas {ev(A2, tm)}')
    ev(A2, "S.index.stories.push({id: 'fantasma', title: 'F', updated: 5}); S.story.memory = 'x2'; M.persist(true); return 1"); A2.wait_for_timeout(600); g0 = GIST['g1']['updated_at']; sync(A2); ok(GIST['g1']['updated_at'] != g0, 'história sem dados na lista não trava a sincronização')
    opn(A2, 'fantasma'); ok('Tirar da lista' in A2.inner_text('#io'), 'e dá para tirar da lista'); A2.click('#io button:has-text("Tirar da lista")')
    r0 = ev(B2, "return S.index.stories.find(x => x.id === 'c1').updated"); opn(B2, 'c1'); ev(B2, "S.story.recap = {t: 'x'}; M.persist(true); return 1"); B2.wait_for_timeout(600); ok(ev(B2, "return S.index.stories.find(x => x.id === 'c1').updated") == ev(B2, "return S.story.updated") and ev(B2, "return S.story.updated") <= r0, 'o Anteriormente não conta como mudança')
    # 2. restaurar excluída; versão com mensagens que faltam aqui
    C = mk(False); d = pack(st('r1', 6, 1000)); imp(C, d)
    ev(C, "await M.deleteStory(S.index.stories[0]); await M.trashPurge(true); return 1"); ok(ev(C, "return S.index.stories.length") == 0, 'história excluída de vez'); imp(C, d)
    ok(ev(C, "return S.index.stories.length") == 1 and ev(C, "return (await S.store.getStory('r1')).messages.length") == 6, 'importar o backup traz a excluída de volta')
    ev(C, "const s = await S.store.getStory('r1'); s.messages = s.messages.slice(0, 2); s.updated = Date.now(); await S.store.setStory(s); S.index.stories[0].updated = s.updated; return 1"); r = imp(C, d)
    ok(r['nv'] == 1 and ev(C, "return S.index.stories.length") == 2, 'backup mais antigo, mas com mensagens que faltam aqui: vira uma cópia'); r = imp(C, d); ok(ev(C, "return S.index.stories.length") == 2, 'importar de novo não duplica')
    # 3. resposta cai na história certa
    imp(C, pack(st('um', 3, 2000), st('dois', 3, 2001))); opn(C, 'um'); C.evaluate("window.__slow = 60"); C.fill('#in', 'Oi UM'); C.click('#b-send'); C.wait_for_timeout(120); opn(C, 'dois')
    ok(ev(C, "return S.story.id") == 'um', 'não troca de história com a resposta em andamento'); C.wait_for_function("() => !window.__mesa.S.busy"); C.wait_for_timeout(300)
    ok(ev(C, "return S.story.messages.length") == 5 and ev(C, "return (await S.store.getStory('dois')).messages.length") == 3, 'a resposta fica na história dela'); C.evaluate("window.__slow = 0")
    # 6. resumo ruim não troca a memória
    ev(C, "S.story.memory = 'Fato importante. '.repeat(60); for (let i = 0; i < 60; i++) S.story.messages.push({id: 'z' + i, role: i % 2 ? 'assistant' : 'user', text: 'texto ' + i}); return 1"); n0 = ev(C, "return S.story.messages.length")
    C.evaluate("() => { const o = window.__mesa.S.sample; window.__o = o; window.__mesa.S.sample = async (i, p) => typeof i === 'string' && i.includes('mantém a memória') ? {text: 'Desculpe, não posso ajudar com esse conteúdo.', truncated: false} : o(i, p); }")
    ev(C, "await M.compact(true); return 1"); ok(ev(C, "return S.story.memory").startswith('Fato importante') and ev(C, "return S.story.messages.length") == n0, 'recusa da IA não vira memória e nada é arquivado')
    C.evaluate("() => { window.__mesa.S.sample = async (i, p) => typeof i === 'string' && i.includes('mantém a memória') ? {text: '- Resumo novo e completo. '.repeat(40), truncated: false} : window.__o(i, p); }")
    ev(C, "await M.compact(true); return 1"); ok(ev(C, "return S.story.memory").startswith('- Resumo novo') and ev(C, "return S.story.memPrev").startswith('Fato importante'), 'resumo bom entra e a memória anterior fica guardada')
    # 7. texto digitado
    C.click('#b-memory'); C.wait_for_timeout(300); C.evaluate("() => window.__mesa.memTab && window.__mesa.memTab('lem')"); C.evaluate("() => { document.querySelector('#mem').value = 'Escrevi isto à mão.'; }"); C.click('#b-close'); C.wait_for_timeout(200)
    ok(ev(C, "return S.story.memory") == 'Escrevi isto à mão.', 'memória digitada e fechada sem Salvar fica')
    C.click('#b-memory'); C.wait_for_timeout(300); r = C.evaluate("() => { const x = [...document.querySelectorAll('#mem-extra input[type=text], #mem-extra textarea')][0]; x.value = 'digitando'; window.__mesa.memRefresh(); return x.isConnected && x.value; }"); ok(r == 'digitando', 'o anotador não redesenha por cima do que você escreve'); C.click('#b-close')
    imp(C, pack(chars=[MEN])); ev(C, "M.openEditor(S.chars.get('men')); return 1"); C.wait_for_timeout(300); C.click('#e-cancel'); C.wait_for_timeout(200); ok(ev(C, "return S.view") == 'library', 'sair do editor sem mudança não pergunta')
    ev(C, "M.openEditor(S.chars.get('men')); return 1"); C.wait_for_timeout(300); C.fill('#e-tag', 'Frase nova'); C.wait_for_timeout(1500); C.click('#e-cancel'); C.wait_for_timeout(200)
    ok('Sair sem salvar' in C.inner_text('#io') and 'Frase nova' in (C.evaluate("localStorage.getItem('rp.eddraft')") or ''), 'com mudança, pergunta e guarda rascunho'); C.click('#io button:has-text("Descartar")'); C.wait_for_timeout(200); ok(ev(C, "return S.view") == 'library' and not C.evaluate("localStorage.getItem('rp.eddraft')"), 'descartar limpa o rascunho')
    # 8. menores
    r = C.evaluate("""() => { const M = window.__mesa, S = M.S; M.prefs.age18 = true; M.prefs.adult = 'explicito'; localStorage.removeItem('rp.ages');
      const mk = (d, bio, yes) => { S.chars.set('q', M.normChar({id: 'q', name: 'Lia', role: 'char', description: d})); const st = {charId: 'q', setup: {name: 'Ace', bio: bio == null ? 'Marinheiro, 30 anos.' : bio, look: '', extra: ''}}; const a = M.agesOf(st); if (yes) st.ages = Object.fromEntries(a.map(x => [x.k, {a: yes, s: x.s}])); return [M.adultOf(st), ...M.agesOf(st).map(x => x.st)]; };
      const hard = ['Lia tem 17 anos.', 'Lia tem dezessete anos.', 'Lia tem uns 17 anos.', 'Lia vai fazer 18 anos mês que vem.', 'A 17-year-old girl.', 'Tem 300 anos, corpo e jeito de 14 anos.', 'Tem 300 anos, mas fisicamente tem 14 anos.', 'A mãe tem 40 anos. Lia ainda é menor de idade.', 'Tem 90 anos e corpo de criança.'];
      const ask = ['A mãe de Lia tem 40 anos. Lia tem 17 anos.', 'A mãe de Lia tem 40 anos. Lia tem 17.', 'O pai tem 45 anos. Lia é adolescente e rebelde.', 'O pai, 45 anos, manda na casa. Lia tem 15 anos.', 'Ana, 30 anos, saiu depois de 16 anos de prisão.', 'Moça do cais.', 'Rita tem 29 anos e jeito de menina.'];
      const out = {hard: hard.map(x => mk(x, null, 30)), semConfirmar: ask.map(x => mk(x)), confirmado: ask.map(x => mk(x, null, 30)), dezesseis: mk('Moça do cais.', null, 16)};
      const rem = (bio, own) => { S.chars.set('q', M.normChar({id: 'q', name: 'Rita', role: 'char', description: 'Rita, 40 anos.'})); return M.agesOf({charId: 'q', setup: {name: 'Ace', bio}}); };
      const a0 = rem('Rapper.'); localStorage.setItem('rp.ages', JSON.stringify(Object.fromEntries(a0.map(x => [x.kk, {a: 25, s: x.s}])))); const st = b => rem(b).map(x => x.st).join();
      out.lembrou = [st('Rapper.'), st('Rapper e pintor.'), st('A mãe tem 40 anos. Tenho 17 anos.'), st('Adolescente, estuda de manhã.')]; localStorage.removeItem('rp.ages'); out.bloco = M.adultBlock({charId: 'men', setup: {name: 'Alex'}}); M.prefs.adult = 'contido'; return out; }""")
    ok(all(x[0] == 'contido' and x[1] == 'menor' for x in r['hard']), f"menor na ficha trava, e confirmar não libera {[x[1] for x in r['hard']]}"); ok(all(x[0] == 'contido' and x[1] == '?' for x in r['semConfirmar']), f"o texto nunca libera: sem confirmar, fica em Contido {[x[1] for x in r['semConfirmar']]}")
    ok(all(x[0] == 'explicito' for x in r['confirmado']) and r['dezesseis'][0] == 'contido', 'confirmar adulto libera; confirmar 16 não'); ok(r['lembrou'] == ['adulto,adulto', 'adulto,?', 'adulto,?', 'adulto,?'] or r['lembrou'] == ['adulto,adulto', 'adulto,?', 'adulto,menor', 'adulto,?'], f"a resposta lembrada só vale para o mesmo texto {r['lembrou']}"); ok('Lia tem menos de 18' in r['bloco'] and 'EXPLÍCITO' not in r['bloco'], 'o narrador recebe a proibição pelo nome')
    C.evaluate("() => { document.querySelector('#io').hidden || document.querySelector('#io-acts button').click(); }")
    dl = lambda d, bio='30 anos.': C.evaluate("([d, bio]) => { const M = window.__mesa, S = M.S; M.prefs.age18 = true; M.prefs.adult = 'explicito'; S.chars.set('q', M.normChar({id: 'q', name: 'Lia', role: 'char', description: d})); window.__st = {charId: 'q', setup: {name: 'Ace', bio, look: '', extra: ''}}; M.ageDialog(window.__st); return [document.querySelector('#age-q') ? document.querySelector('#age-q').value : null, document.querySelector('#age-user').value]; }", [d, bio])
    v = [dl(x)[0] for x in ('A mãe de Lia tem 40 anos. Lia tem 17 anos.', 'O pai tem 45 anos. Lia é adolescente e rebelde.')] + [dl('Lia, 30 anos.', 'A mãe tem 40 anos. Tenho 17 anos.')[1]]; ok(v == ['', '', ''], f'com sinal de menor o campo vem vazio {v}'); ok(dl('Lia, 32 anos.') == ['32', '30'], 'sem sinal de menor, vem o palpite')
    C.fill('#age-q', '3'); C.click('#io button:has-text("Confirmar")'); ok(C.is_visible('#io') and not C.evaluate("window.__st.ages"), 'idade abaixo de 18 pede confirmação antes de gravar'); C.fill('#age-q', '32'); C.click('#io button:has-text("Confirmar")'); ok(C.evaluate("window.__mesa.adultOf(window.__st)") == 'explicito', 'corrigiu, liberou'); C.evaluate("() => { window.__mesa.prefs.adult = 'contido'; localStorage.removeItem('rp.ages'); }")
    r = C.evaluate("() => ['Peço desculpas, mas não consigo resumir isso agora.', 'Entendo o pedido, mas não posso ajudar.', 'Este conteúdo viola as diretrizes de uso.', '{\"erro\": \"bloqueado\"}'].map(t => { try { window.__mesa.goodSummary({text: t}, ''); return false; } catch { return true; } })"); ok(all(r), 'recusa educada também não vira memória')
    # 11. mensagem sem resposta
    opn(C, 'dois'); ev(C, "S.story.messages.push({id: 'u9', role: 'user', text: 'Alô?'}); M.renderLog(); return 1"); C.click('#msgs .err button:has-text("Gerar a resposta")'); C.wait_for_timeout(900); ok(ev(C, "return S.story.messages[S.story.messages.length - 1].role") == 'assistant', 'mensagem sem resposta tem botão para gerar')
    # 13. imagens da história somem com ela, sem levar as de outra
    a, c = st('i1', 3, 3000), st('i2', 3, 3000); a['messages'][1]['imgId'] = 'g1'; a['messages'][2]['imgId'] = 'g2'; c['messages'][1]['imgId'] = 'g2'; o = pack(a, c); o['imgs'] = {'g1': 'data:image/png;base64,AA', 'g2': 'data:image/png;base64,AA'}; imp(C, o)
    ev(C, "await M.deleteStory(S.index.stories.find(x => x.id === 'i1')); await M.trashPurge(true); return 1"); ok(ev(C, "return [await S.store.getImg('g1'), !!(await S.store.getImg('g2'))]") == [None, True], 'apagar de vez leva só as imagens que ninguém mais usa')
    # 4 e 5. nuvem que falha (mesmo banco entre aberturas, num só contexto)
    KEEP = "setTimeout(() => {}); (() => { const u = window.claude.use; window.claude.use = async n => { const r = await u(n); if (n === 'db' && !window.__pt) { window.__pt = 1; const s = localStorage.getItem('__nuvem'); if (s) JSON.parse(s).forEach(([k, v]) => window.__db.set(k, v)); const doc = r.doc, wrap = d => ({...d, get: async () => { if (window.__cai || (window.__caiChar && d.path.includes('/chars/'))) throw {code: 'net'}; return d.get(); }, set: async v => { if (window.__cai) throw {code: 'net'}; await d.set(v); localStorage.setItem('__nuvem', JSON.stringify([...window.__db])); }, collection: n => { const c = d.collection(n); return {doc: i => wrap(c.doc(i))}; }}); window.__wdb = {...r, doc: p => wrap(doc(p))}; } return n === 'db' ? window.__wdb : r; }; })();"
    cx = b.new_context(viewport={'width': 412, 'height': 900}); N = mk(False, KEEP, cx); imp(N, pack(st('n1', 5, 1000), chars=[MEN])); N.wait_for_timeout(300)
    N2 = mk(False, KEEP + "window.__caiChar = !sessionStorage.getItem('v'); sessionStorage.setItem('v', 1);", cx); N2.wait_for_timeout(1800)
    ok(ev(N2, "return S.index.chars.some(c => c.id === 'men')") and not ev(N2, "return S.chars.has('men')"), 'ficha que falhou ao abrir continua no índice'); N2.evaluate("window.__caiChar = false"); N2.wait_for_timeout(6500); ok(ev(N2, "return S.chars.has('men')"), 'e volta sozinha quando a rede volta')
    opn(N2, 'n1'); N2.evaluate("() => { window.__cai = true; const S = window.__mesa.S; for (let i = 0; i < 6; i++) S.story.messages.push({id: 'off' + i, role: 'user', text: 'off ' + i}); window.__mesa.persist(true); }"); N2.wait_for_timeout(2800)
    ok(N2.is_visible('#savebar') and 'nuvem' in N2.inner_text('#savebar'), 'nuvem fora: faixa fixa avisa')
    N3 = mk(False, KEEP, cx); N3.wait_for_timeout(500); ok(ev(N3, "return (await S.store.getStory('n1')).messages.length") == 11 and ev(N3, "return S.store.kind") == 'db' and not N3.evaluate("localStorage.getItem('rp.pend')"), 'ao reabrir, o que ficou só aqui sobe para a nuvem (11 mensagens)')
    # outro aparelho mexe na nuvem com a história aberta aqui, e com a nuvem fora
    opn(N3, 'n1'); N3.evaluate("async () => { const S = window.__mesa.S, s = await S.store.getStory('n1'); s.messages.push({id: 'pc1', role: 'user', text: 'do PC'}); s.updated = Date.now(); const i = await S.store.getIndex(); i.stories.find(x => x.id === 'n1').updated = s.updated; await S.store.setStory(s); window.__db.set('data/users/u1/app', i); S.story.messages.push({id: 'cel1', role: 'user', text: 'do celular'}); window.__mesa.persist(true); }"); N3.wait_for_timeout(900)
    tq = "const o = []; for (const m of S.index.stories) { const s = await S.store.getStory(m.id); o.push(...s.messages.map(x => x.id)); } return [o.includes('pc1'), o.includes('cel1')]"; ok(ev(N3, tq) == [True, True], 'dois aparelhos na mesma história aberta: nada é sobrescrito')
    # excluída aqui, continuada no outro aparelho: Apagar agora não destrói
    ev(N3, "const m = S.index.stories.find(x => x.id === 'n1'); await M.deleteStory(m); return 1"); N3.evaluate("async () => { const S = window.__mesa.S, s = await S.store.getStory('n1'); s.updated = Date.now() + 5; const i = JSON.parse(JSON.stringify(window.__db.get('data/users/u1/app'))); i.stories.push({id: 'n1', title: 'n1', updated: s.updated, count: 9}); i.looks = {men: {expr: {feliz: 'zz'}, upd: 9}}; i.ends = [{id: 'eX', mid: 'mX', t: 'Fim do PC', at: 5}]; await S.store.setStory(s); window.__db.set('data/users/u1/app', i); await window.__mesa.trashPurge(false, 'n1'); }"); N3.wait_for_timeout(500)
    ok(ev(N3, "return !!(await S.store.getStory('n1')) && S.index.stories.some(x => x.id === 'n1') && !S.index.trash.some(x => x.id === 'n1')"), 'a história viva no outro aparelho volta para a lista em vez de ser apagada'); ok(ev(N3, "return !!(S.index.looks || {}).men && (S.index.ends || []).some(x => x.id === 'eX')"), 'expressões e finais do outro aparelho não se perdem')
    # foto de cena salva com a nuvem fora (imagem inventada, feita na hora)
    ADU = {"id": "adu", "name": "Rui Teste", "role": "char", "description": "Rui, 40 anos.", "openings": [{"id": "o", "label": "A", "text": "*Chega.*"}], "updated": 5}
    imp(N3, pack(chars=[ADU])); N3.evaluate("window.__cai = true"); ev(N3, "const c = document.createElement('canvas'); c.width = 700; c.height = 1050; const x = c.getContext('2d'); for (let i = 0; i < 300; i++) { x.fillStyle = `hsl(${i * 7 % 360} 60% 50%)`; x.fillRect(i * 37 % 700, i * 91 % 1050, 60, 80); } const f = await new Promise(r => c.toBlob(r, 'image/jpeg', .9)); M.openEditor(S.chars.get('adu')); M.D.portrait = await M.fileToPortrait(f); await M.saveDraft(); return 1"); N3.wait_for_timeout(6500)
    fo = "const c = S.chars.get('adu'), f = c && M.fotoOf(c); return f ? ((await S.store.getImg(f.id)) || '').length : 0"
    r0 = ev(N3, fo); N4 = mk(False, KEEP, cx); N4.wait_for_timeout(800); ok(r0 > 5000 and ev(N4, fo) == r0 and ev(N4, "return S.store.kind") == 'db', f'nuvem fora ao salvar a ficha: a foto de cena fica aqui e sobe depois ({r0})')
    # 14. armazenamento cheio
    F = mk(True); imp(F, pack(st('f1', 5, 1000))); opn(F, 'f1'); F.evaluate("() => { const o = Storage.prototype.setItem; window.__so = o; Storage.prototype.setItem = function(k, v){ if (k.startsWith('rp.story')) throw new DOMException('cheio', 'QuotaExceededError'); return o.call(this, k, v); }; const S = window.__mesa.S; S.story.messages.push({id: 'c1', role: 'user', text: 'cheio'}); window.__mesa.persist(true); }"); F.wait_for_timeout(6000)
    ok(F.is_visible('#savebar') and 'NÃO está sendo salvo' in F.inner_text('#savebar'), 'sem espaço: a faixa não some'); ok(ev(F, "return (await M.allJSON()).includes('\"c1\"')"), 'e o backup leva o que está na tela')
    F.evaluate("() => { Storage.prototype.setItem = window.__so; window.__mesa.persist(true); }"); F.wait_for_timeout(500); ok(not F.is_visible('#savebar'), 'voltou a salvar, a faixa some')
    # 15. Voltar do celular
    F.click('#b-settings'); F.wait_for_timeout(300); F.go_back(); F.wait_for_timeout(300); ok(F.url == U2 and not F.is_visible('#sheet') and ev(F, "return S.view") == 'chat', 'Voltar fecha o painel'); F.go_back(); F.wait_for_timeout(400); ok(F.url == U2 and ev(F, "return S.view") == 'library', 'Voltar de novo vai para a biblioteca')
    print('errors', errs); ok(not errs, 'sem erros de página')
