# Consertos do back (31/12/2026). Cada bloco repete a prova que mostrou a falha. MESA_API e MESA_SITE apontam para outra build.
import json, os, re, sys, threading, time, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); U = 'https://mesa.test/app.html'
API = open(os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html'), encoding='utf-8').read()
# O Kelvin joga pelo Claude: quase todo bloco roda duas vezes, no app do Claude (sample e nuvem falsos) e na cópia com API.
CLD = '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1"><style>[hidden]{display:none!important}body{margin:0}</style></head><body>' + open(os.environ.get('MESA_APP') or os.path.join(HERE, '..', 'saida', 'mesa_rp.html'), encoding='utf-8').read() + '</body></html>'
NUVEM = """(() => { window.__saved = []; const store = window.__db = new Map(), cp = v => JSON.parse(JSON.stringify(v));
  const mk = p => ({async get(){ const v = store.get(p); return {exists: v !== undefined, data: () => v === undefined ? undefined : cp(v)}; }, async set(d){ store.set(p, cp(d)); }, async delete(){ store.delete(p); }, collection(n){ return {doc: i => mk(p + '/' + n + '/' + i)}; }});
  const sample = async (input, o = {}) => { const messages = typeof input === 'string' ? [{role: 'user', content: input}] : input; let r; try { r = await fetch('https://prov.test/v1/chat/completions', {method: 'POST', body: JSON.stringify({messages}), signal: o.signal}); } catch (e) { throw {code: o.signal && o.signal.aborted ? 'cancelled' : 'upstream_error'}; } const text = (await r.json()).choices[0].message.content; if (o.onText) o.onText({text, delta: text}); return {text, truncated: false}; };
  window.claude = {use: async n => ({sample, db: {doc: mk}, user: {id: async () => 'u1'}, downloads: {save: async r => { window.__saved.push({n: r.filename, d: typeof r.data === 'string' ? r.data : Array.from(r.data)}); }}})[n] || null}; })();"""
CLAUDE = False
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + ('[Claude] ' if CLAUDE else '') + m, flush=True)
H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': '*'}; errs = []
class Prov:
    """Provedor de IA falso: guarda os pedidos, pode nunca responder (hang) e pode escolher a resposta (reply)."""
    def fim(s, pg):
        for h in s.held:
            try: h.abort()
            except Exception: pass
        pg.wait_for_timeout(100); pg.context.close()
    def __init__(s): s.calls = []; s.hang = lambda t: False; s.held = []; s.reply = lambda t: None
    def __call__(s, route):
        r = route.request
        if r.method == 'OPTIONS': return route.fulfill(status=204, headers=H)
        b = json.loads(r.post_data or '{}'); s.calls.append(b); t = b['messages'][-1]['content'] if b.get('messages') else ''
        if s.hang(t): s.held.append(route); return
        out = s.reply(t) or '*Ela olha para o mar.* "Vamos?" (%d)' % len(s.calls)
        route.fulfill(status=200, headers=dict(H, **{'Content-Type': 'application/json'}), body=json.dumps({'choices': [{'message': {'content': out}, 'finish_reason': 'stop'}]}))
MODEL = {'id': 'm1', 'preset': 'custom', 'name': 'x', 'base': 'https://prov.test/v1', 'key': 'k-SEGREDA', 'model': 'm', 'ctx': 16000, 'maxTokens': '', 'temp': .9, 'topP': ''}
def page(b, prov, **m):
    cx = b.new_context(viewport={'width': 412, 'height': 900}, service_workers='block'); pg = cx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body='')); pg.route('https://prov.test/**', prov)
    pg.route(U, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=CLD if CLAUDE else API)); md = {'list': [dict(MODEL, **m)], 'active': 'm1'}
    pg.add_init_script("window.__MESA_TEST=1;window.__MESA_REAL_UI=1;if(!localStorage.getItem('rp.models'))localStorage.setItem('rp.models',%s);" % json.dumps(json.dumps(md)))
    if CLAUDE: pg.add_init_script(NUVEM)
    pg.goto(U); pg.wait_for_timeout(700); return pg
ev = lambda pg, js, a=None: pg.evaluate("async A => { const M = window.__mesa, S = M.S; " + js + " }", a)
P = 'O vento salgado entra pela janela enquanto ela dobra o pano devagar, sem tirar os olhos da porta, e conta em voz baixa o que ouviu no mercado de manhã. '
def story(id, n=10, L=600, **k):
    ms = []
    for i in range(n):
        t = '*' + (P * 20)[:L] + '* "Fala %d."' % i if i % 2 == 0 else 'Eu caminho até a porta e pergunto sobre o assunto %d, com calma.' % i
        ms.append({'id': f'{id}m{i}', 'role': 'assistant' if i % 2 == 0 else 'user', 'text': t, **({'alts': [t], 'ai': 0, 'lore': []} if i % 2 == 0 else {})})
    return {'id': id, 'charId': 'mestre', 'charName': 'Mestre da Mesa', 'title': 'História ' + id, 'created': 1, 'updated': 1000, 'setup': {'name': 'Alex', 'pro': 'ele', 'look': '', 'bio': '', 'extra': ''}, 'messages': ms, 'memory': '', 'notes': '', 'archived': 0, 'archiveChunks': 0, **k}
def imp(pg, *s, arc=()): return pg.evaluate("o => window.__mesa.importAllObj(o)", {'format': 'mesa-rp-all-v1', 'exported': 1, 'chars': [], 'stories': [{'story': x, 'archive': list(arc)} for x in s]})
def opn(pg, id): pg.evaluate("id => window.__mesa.loadStory(id)", id); pg.wait_for_timeout(300)
free = lambda pg, t=20000: pg.wait_for_function("() => !window.__mesa.S.busy", timeout=t)
def send(pg, t): pg.fill('#in', t); pg.click('#b-send'); free(pg); pg.wait_for_timeout(150)
RESUMO = lambda t: 'mantém a memória' in t
ANOTA = lambda t: 'anotador de continuidade' in t

def t_trava(b):
    print('== consulta que não responde')
    pr = Prov(); pr.hang = RESUMO; pg = page(b, pr); imp(pg, story('s1', 61, 2500 if CLAUDE else 1000, memory='- Fato antigo.')); opn(pg, 's1')
    pg.fill('#in', 'Oi'); pg.click('#b-send'); pg.wait_for_timeout(2000); ok(len(pr.held) == 1 and pg.is_visible('#b-stop'), 'resumo sem resposta: Parar está à vista')
    pg.click('#b-stop'); pg.wait_for_timeout(500); r = ev(pg, "return [S.busy, S.story.messages.length, S.story.archived, S.story.memory]")
    ok(r == [False, 63, 0, '- Fato antigo.'] and not pg.is_disabled('#in'), f'Parar libera o campo e não mexe na memória nem nas mensagens {r}')
    ok('cancelado' in pg.inner_text('#toast'), 'avisa que o resumo foi cancelado'); pr.hang = lambda t: False; pr.reply = lambda t: '- Resumo novo. ' * 20 if RESUMO(t) else None; n = len(pr.calls); send(pg, 'Sigo em frente.')
    ok(ev(pg, "return S.story.messages.length") == 65 and not any(RESUMO(c['messages'][-1]['content']) for c in pr.calls[n:]), 'depois de Parar dá para jogar, sem pedir o resumo de novo na hora')
    pr.hang = RESUMO; pg.click('#b-memory'); pg.wait_for_timeout(300); pg.click('#b-mem-sum'); pg.wait_for_timeout(500); pg.click('#b-stop'); pg.wait_for_timeout(300); ok(not ev(pg, "return S.busy"), 'Parar também vale em Resumir agora'); pr.fim(pg)
    pr = Prov(); pr.hang = ANOTA; pg = page(b, pr); imp(pg, story('s1', 5), story('s2', 5)); ev(pg, "if (M.ASKW) M.ASKW.ms = 1500"); opn(pg, 's1')
    for i in range(11): send(pg, 'turno %d' % i); pg.wait_for_timeout(300)
    ok(len(pr.held) >= 2, f'anotador mudo: desiste e tenta de novo ({len(pr.held)} consultas)'); pg.wait_for_timeout(1700); pr.hang = lambda t: False; pr.reply = lambda t: json.dumps({'estado': {'lugar': 'cais novo'}}) if ANOTA(t) else None
    opn(pg, 's2'); [send(pg, 'turno %d' % i) for i in range(10)]; pg.wait_for_timeout(500); ok(ev(pg, "return (S.story.state || {}).lugar") == 'cais novo', 'e volta a anotar quando o provedor volta')
    if CLAUDE:
        r = ev(pg, "if (!M.ASKW) return []; M.ASKW.ms = 400; const o = S.sample, nunca = () => new Promise(() => {}), go = x => M.ask('x', x).then(r => r.text, e => e.code), out = []; S.sample = nunca; out.push(await go({})); const c = new AbortController(); setTimeout(() => c.abort(), 50); out.push(await go({signal: c.signal})); S.sample = async (i, x) => { for (let k = 0; k < 5; k++) { await new Promise(r => setTimeout(r, 200)); x.onText({text: 'a'}); } return {text: 'fim'}; }; out.push(await go({})); S.sample = () => new Promise(r => setTimeout(() => r({text: 'lenta'}), 900)); out.push(await go({main: true})); S.sample = o; return out")
        ok(r == ['timeout', 'cancelled', 'fim', 'lenta'], f'Claude mudo que nem ouve o Parar: o app se solta sozinho; resposta principal não tem limite {r}'); pr.fim(pg); return
    # resposta principal lenta não é cortada; consulta extra lenta que vai chegando aos poucos também não
    r = ev(pg, """if (!M.ASKW) return 'sem limite'; M.ASKW.ms = 400; const f = window.fetch, enc = new TextEncoder(), out = [];
      const slow = (every, n, mute) => { window.fetch = async (u, o) => new Response(new ReadableStream({async start(c){ for (let i = 0; i < n; i++) { await new Promise(r => setTimeout(r, every)); try { c.enqueue(enc.encode(mute ? ': processando\\n\\n' : 'data: {"choices":[{"delta":{"content":"a"}}]}\\n\\n')); } catch { return; } } try { c.enqueue(enc.encode('data: {"choices":[{"delta":{"content":"fim"}}]}\\n\\n')); c.close(); } catch {} }}), {headers: {'content-type': 'text/event-stream'}}); };
      const go = o => M.ask('x', o).then(r => r.text, e => e.code);
      slow(900, 1); out.push(await go({main: true})); slow(200, 6); out.push(await go({})); slow(200, 5, true); out.push(await go({})); slow(900, 1); out.push(await go({})); slow(200, 60, true); out.push(await go({}));
      window.fetch = f; return out;""")
    ok(r == ['afim', 'aaaaaafim', 'fim', 'timeout', 'timeout'], f'limite vale só para consulta extra parada, ou que se arrasta sem fim {r}'); pr.fim(pg)

def t_tempo(b):
    print('== Avançar tempo e mundo que anda')
    MUNDO = lambda t: 'Você mantém vivo o mundo' in t; FATO = lambda t: json.dumps({'fatos': ['Neema consertou a rede.']}) if MUNDO(t) else '- Resumo. ' * 30 if RESUMO(t) else None
    pr = Prov(); pr.hang = MUNDO; pg = page(b, pr); imp(pg, story('sa', 5), story('sb', 5)); opn(pg, 'sa')
    salto = lambda q=None: ((q or pg).evaluate("document.querySelector('#timemenu button:not(.sq)').click()"), (q or pg).wait_for_timeout(500))
    n = lambda i: ev(pg, "return (await S.store.getStory(A)).messages.length", i)
    salto(); ok(len(pr.held) == 1 and pg.is_visible('#b-stop'), 'o mundo está pensando e Parar aparece'); pg.evaluate("window.__mesa.loadStory('sb')"); pg.wait_for_timeout(300); pr.held.pop().fulfill(status=200, headers=dict(H, **{'Content-Type': 'application/json'}), body=json.dumps({'choices': [{'message': {'content': '{"fatos":["Choveu."]}'}, 'finish_reason': 'stop'}]})); pr.hang = lambda t: False
    pg.wait_for_timeout(1500); r = [n('sa'), n('sb')]; ok(r[1] == 5, f'abrir outra história no meio: o salto não cai nela {r}'); ok(r[0] == 7, 'e acontece na história certa')
    opn(pg, 'sa'); pr.hang = MUNDO; ev(pg, "S.story.offAt = null"); a = ev(pg, "return S.story.messages.length"); salto(); pg.click('#b-stop') if pg.is_visible('#b-stop') else None; pg.wait_for_timeout(400); ok(ev(pg, "return [S.busy, S.story.messages.length]") == [False, a], 'Parar cancela o salto'); pr.fim(pg)
    pr = Prov(); pr.hang = MUNDO; pg = page(b, pr); imp(pg, story('sa', 5)); opn(pg, 'sa'); ev(pg, "if (M.ASKW) M.ASKW.ms = 800"); salto(); pg.wait_for_timeout(1500); ok(ev(pg, "return S.story.messages.length") == 7, 'mundo sem resposta: depois do limite o tempo avança mesmo assim'); pr.fim(pg)
    pr = Prov(); pr.reply = FATO; pg = page(b, pr); imp(pg, story('sc', 61, 300)); opn(pg, 'sc'); k = 0
    for i in range(4):
        salto(pg); free(pg); pg.wait_for_timeout(200)
        if i == 0: ev(pg, "await M.compact(true)")
        send(pg, 'Eu olho em volta.')
    k = sum(MUNDO(c['messages'][-1]['content']) for c in pr.calls); ok(k == 4 and ev(pg, "return S.story.archived") > 0, f'o mundo anda nos 4 saltos, mesmo depois do resumo ({k})')
    ev(pg, "for (let i = 0; i < 40; i++) S.story.messages.push({id: 'x' + i, role: i % 2 ? 'assistant' : 'user', text: 'x'})"); ok('Neema' not in ev(pg, "return M.buildTurns(S.story, S.char, S.story.messages.length).turns[0].content"), 'e o fato antigo sai do pedido depois de 30 mensagens')
    pg.context.close()

def t_chave(b):
    print('== chave só vai ao provedor dela')
    pr = Prov(); pg = page(b, pr, preset='openrouter', base='https://openrouter.ai/api/v1'); got = []
    def rota(route):
        r = route.request
        if r.method != 'OPTIONS': got.append((r.url.split('/')[2], r.headers.get('authorization')))
        route.fulfill(status=200, headers=dict(H, **{'Content-Type': 'application/json'}), body='{"data":[{"id":"y"}],"choices":[{"message":{"content":"ok"},"finish_reason":"stop"}]}')
    for h in ('openrouter.ai', 'api.groq.com', 'outro.test'): pg.route('https://%s/**' % h, rota)
    vaza = lambda: [x for x in got if x[0] != 'openrouter.ai' and x[1] and 'SEGREDA' in x[1]]
    clk = lambda a: (pg.click(f'[data-act={a}]'), pg.wait_for_timeout(250))
    ev(pg, "M.openSheet('models')"); pg.wait_for_timeout(200); clk('m-edit'); pg.select_option('#m-preset', 'groq'); pg.wait_for_timeout(150)
    ok(pg.input_value('#m-base').startswith('https://api.groq.com') and pg.input_value('#m-key') == '' and 'tirei a chave' in pg.inner_text('#m-status'), 'trocar o provedor no menu esvazia a chave e avisa')
    clk('m-fetch'); ok(got and got[-1][0] == 'api.groq.com' and not vaza(), f'Buscar modelos não leva a chave antiga {got}')
    pg.select_option('#m-preset', 'openrouter'); pg.wait_for_timeout(150); ok(pg.input_value('#m-key') == 'k-SEGREDA', 'voltar ao provedor traz a chave de volta'); clk('m-fetch'); ok(got[-1] == ('openrouter.ai', 'Bearer k-SEGREDA'), 'e no provedor certo ela continua indo'); clk('m-cancel')
    # digitado à mão, em cada saída do formulário
    for a in ('m-fetch', 'm-test', 'm-save'):
        clk('m-edit'); pg.select_option('#m-preset', 'custom'); pg.fill('#m-base', 'https://outro.test/v1'); clk(a); clk(a) if a != 'm-save' else None
        ok(pg.input_value('#m-key') == '' and not vaza(), f'endereço digitado à mão, {a}: chave não vai'); clk('m-cancel')
    clk('m-edit'); pg.fill('#m-base', 'https://outro.test/v1'); pg.evaluate("document.querySelector('[data-act=m-test]').click()"); pg.wait_for_timeout(300); ok(not vaza() and pg.input_value('#m-key') == '', 'nem sem o campo perder o foco'); clk('m-cancel')
    ok(ev(pg, "return JSON.parse(localStorage.getItem('rp.models')).list[0].key") == 'k-SEGREDA', 'cancelar deixa o modelo salvo como estava')
    clk('m-edit'); pg.fill('#m-base', 'https://openrouter.ai/api/v2'); pg.press('#m-base', 'Tab'); ok(pg.input_value('#m-key') == 'k-SEGREDA', 'mudar só o caminho no mesmo servidor mantém a chave')
    pg.fill('#m-base', 'http://openrouter.ai/api/v1'); pg.press('#m-base', 'Tab'); ok(pg.input_value('#m-key') == '', 'trocar https por http também tira a chave'); clk('m-cancel')
    clk('m-edit'); pg.select_option('#m-preset', 'custom'); pg.fill('#m-base', 'https://outro.test/v1'); pg.press('#m-base', 'Tab'); pg.fill('#m-key', 'k-NOVA'); clk('m-save'); r = ev(pg, "return JSON.parse(localStorage.getItem('rp.models')).list[0]"); ok(r['key'] == 'k-NOVA' and r['base'] == 'https://outro.test/v1', 'com a chave nova, salva de primeira')
    clk('m-new'); pg.click('#m-adv summary'); pg.select_option('#m-preset', 'custom'); pg.fill('#m-base', ''); pg.fill('#m-key', 'k-ANTES'); pg.fill('#m-base', 'https://outro.test/v1'); pg.press('#m-base', 'Tab'); ok(pg.input_value('#m-key') == 'k-ANTES' or 'tirei' in pg.inner_text('#m-status'), 'chave colada antes do endereço: fica, ou sai com aviso'); pg.context.close()

SIM = {'ready': True, 'on': True, 'clock': {'day': 1, 'min': 600}, 'items': [], 'notes': [], 'player': {k: 80 for k in ('fome', 'sede', 'energia', 'higiene', 'bexiga', 'saude')}, 'npc': None}
def t_segredo(b):
    print('== a marca Em segredo chega a quem anota')
    pr = Prov(); pg = page(b, pr); s = story('s1', 21, 300); s['messages'][19].update(text='*Guardo a carta no casaco.*', secret=True); imp(pg, s); opn(pg, 's1'); M = '[EM SEGREDO] *Guardo a carta'
    def pedido(quem, cond):
        t = [c['messages'][-1]['content'] for c in pr.calls if cond(c['messages'][-1]['content'])]; t = t[-1] if t else ''
        ok(t.count(M) == 1 and '[EM SEGREDO] Eu ' not in t and '[EM SEGREDO] *O vento' not in t, f'{quem}: a ação marcada leva a marca, as outras não')
    ev(pg, "M.keeper(true)"); pg.wait_for_timeout(400); pedido('anotador', ANOTA)
    ev(pg, "M.leakCheck(S.story)"); pg.wait_for_timeout(400); pedido('Checar vazamentos', lambda t: 'revisa as anotações' in t)
    ev(pg, "const f = S.story.messages; for (let i = 0; i < 12; i++) f.push({id: 'k' + i, role: i % 2 ? 'assistant' : 'user', text: 'depois ' + i}); await M.compact(true)"); pg.wait_for_timeout(300); pedido('resumo', RESUMO)
    r = ev(pg, "S.story.messages = [{id: 'a', role: 'user', text: 'x'.repeat(900) + ' FIM', secret: true}, {id: 'b', role: 'assistant', text: 'y'.repeat(300)}]; return M.recentLog(S.story, 8, 700)")
    ok(r.startswith('Alex: [EM SEGREDO] …x') and 'FIM' in r and len(r) <= 760, 'texto cortado pelo teto não perde a marca'); pg.context.close()
    pr = Prov(); pr.reply = lambda t: json.dumps({'minutos': 3}) if 'motor de simulação' in t else None; pg = page(b, pr); s = story('s2', 21, 300); s['sim'] = SIM; s['simOn'] = True; s['keepDue'] = True; imp(pg, s); opn(pg, 's2')
    ev(pg, "S.story.keepN = 5; S.story.keepDue = true; S.secret = 's2'"); send(pg, '*Guardo a carta no casaco.*'); pg.wait_for_timeout(500); pedido('simulação', lambda t: 'motor de simulação' in t); pg.context.close()

def t_arquivo(b):
    print('== mensagens antigas: inteiras ou com aviso')
    PNG = 'data:image/png;base64,iVBORw0KGgo='
    def abre(**k):
        pr = Prov(); pg = page(b, pr); arc = story('v', 80, 300)['messages']; arc[3]['text'] = 'Eu escondo o MAPA AZUL no poço.'; arc[1]['imgId'] = 'im1'
        s = story('s1', 12, 300, archived=80, archiveChunks=4); ev(pg, "for (let n = 1; n <= 4; n++) await S.store.setArchive('s1', n, A.slice((n - 1) * 20, n * 20)); await S.store.setImg('im1', '%s')" % PNG, arc)
        ev(pg, "await S.store.setStory(A); S.index.stories.push({id: 's1', title: 'H', updated: 1, count: 92, chunks: 4, charId: 'mestre', charName: 'Mestre'}); await S.store.setIndex(S.index)", s); opn(pg, 's1'); return pr, pg
    falha = lambda pg, on: ev(pg, "const f = window.__ga = window.__ga || S.store.getArchive; S.store.getArchive = A ? async (i, n) => { if (n === 1) throw {code: 'net'}; return f(i, n); } : f; return 1", on)
    n = lambda pg: ev(pg, "let t = 0; for (let k = 1; k <= 4; k++) t += (await (window.__ga || S.store.getArchive)('s1', k)).length; return t")
    def baixa(pg, sel, t=2500):
        if CLAUDE:
            pg.evaluate("s => { window.__saved = []; document.querySelector(s).click(); }", sel); pg.wait_for_timeout(700); r = pg.evaluate("window.__saved[0]") or {'n': '', 'd': ''}
            return r['n'], r['d'].encode() if isinstance(r['d'], str) else bytes(r['d'])
        try:
            with pg.expect_download(timeout=t) as d: pg.evaluate("s => document.querySelector(s).click()", sel)
            return d.value.suggested_filename, open(d.value.path(), 'rb').read()
        except Exception as e: return '', b''
    pr, pg = abre(); falha(pg, True); ev(pg, "await M.rewindTo('vm60')"); pg.wait_for_timeout(300); r = [n(pg), ev(pg, "return [S.story.messages.length, S.story.archived]")]
    ok(r == [80, [12, 80]] and 'Nada foi mudado' in pg.inner_text('#toast'), f'Voltar com um pedaço ilegível: nada muda, e avisa {r}')
    for sel, q in (('#b-exp-json', 'backup'), ('#b-exp-md', 'texto'), ('#b-pdf', 'PDF'), ('#b-epub', 'livro')):
        f, _ = baixa(pg, sel, 900); ok(not f and 'Nada foi gerado' in pg.inner_text('#toast'), f'{q} com pedaço ilegível: não gera pela metade'); ev(pg, "document.querySelector('#toast').textContent = ''")
    ok(not pg.evaluate("localStorage.getItem('rp.lastbk')"), 'e não marca o backup como feito')
    pg.click('#b-memory'); pg.wait_for_timeout(200); ev(pg, "M.openSheet('find')"); pg.fill('#find-q', 'mapa azul'); pg.wait_for_timeout(500); ok('mensagens antigas' in pg.inner_text('#find-out') and 'Nada encontrado' in pg.inner_text('#find-out'), 'a busca diz que só olhou as recentes')
    falha(pg, False); pg.fill('#find-q', 'mapa'); pg.wait_for_timeout(500); ok('MAPA AZUL' in pg.inner_text('#find-out').upper(), 'e acha quando a leitura volta')
    f, d = baixa(pg, '#b-exp-json'); j = json.loads(d or b'{}'); ok(len(j.get('archive', [])) == 80 and j.get('imgs') == {'im1': PNG} and 'incompleto' not in f, 'backup de uma história: 80 antigas e a imagem')
    f, d = baixa(pg, '#b-pdf'); ok(b'MAPA AZUL' in d, 'PDF traz as mensagens antigas')
    import io, zipfile
    f, d = baixa(pg, '#b-epub'); ok(bool(d) and any(b'MAPA AZUL' in zipfile.ZipFile(io.BytesIO(d)).read(x) for x in zipfile.ZipFile(io.BytesIO(d)).namelist()), 'livro sem diário traz as mensagens antigas')
    p2 = Prov(); g2 = page(b, p2); g2.evaluate("async j => { const M = window.__mesa; await M.importBackupObj(j); }", j) if j else None; g2.wait_for_timeout(700); r = ev(g2, "return [S.story && S.story.archived, await S.store.getImg('im1')]"); ok(r == [80, PNG], 'importar esse backup em outro aparelho traz a imagem'); g2.context.close()
    # arquivada agora, achada agora
    ev(pg, "S.story.messages[1].text = 'Eu enterro a CHAVE VERDE.'; document.querySelector('#find-q').value = ''"); pg.fill('#find-q', 'chave verde'); pg.wait_for_timeout(400)
    pr.reply = lambda t: '- Resumo. ' * 30 if RESUMO(t) else None; ev(pg, "for (let i = 0; i < 20; i++) S.story.messages.push({id: 'k' + i, role: i % 2 ? 'assistant' : 'user', text: 'depois ' + i}); await M.compact(true); return 1"); pg.fill('#find-q', 'chave'); pg.wait_for_timeout(500)
    t = pg.inner_text('#find-out'); ok('CHAVE VERDE' in t.upper() and 'antiga' in t, 'a busca acha o que o resumo acabou de arquivar')
    # Voltar de verdade ainda funciona, e pedaço perdido de vez sai com aviso
    ev(pg, "M.closeSheet && M.closeSheet(); return 1"); ev(pg, "await S.store.setArchive('s1', 2, []); M.arcDrop && M.arcDrop(); return 1"); f, d = baixa(pg, '#b-exp-md'); ok('incompleto' in f and '20 mensagens antigas' in pg.inner_text('#toast'), 'pedaço que não existe mais: gera, com "incompleto" no nome e no aviso'); pg.context.close()
    pr, pg = abre(); ev(pg, "await M.rewindTo('vm60')"); pg.wait_for_timeout(300); r = ev(pg, "return [S.story.archived + S.story.messages.length, S.story.messages[S.story.messages.length - 1].id]"); ok(r == [59, 'vm58'], f'Voltar até uma mensagem antiga continua certo {r}'); ev(pg, "await M.rewindUndo()"); ok(n(pg) == 80, 'e desfazer a volta devolve as 80'); pg.context.close()

def t_anotador(b):
    print('== o anotador não pula trechos')
    def caso(nome, sim=False, eco=False, ruim=(), no_meio=None, N=18, L=500, modelo={}):
        pr = Prov(); lidas = []; k = [0]; quem = (lambda t: 'motor de simulação' in t and '"estado"' in t) if sim else ANOTA
        def rep(t):
            if quem(t):
                k[0] += 1
                if k[0] in ruim: return 'não é json'
                lidas.append((set(int(x) for x in re.findall(r'AÇÃO-(\d+)-', t)), len(t))); return json.dumps({'minutos': 3, 'estado': {'lugar': 'cais %d' % k[0]}})
            if 'motor de simulação' in t: return json.dumps({'minutos': 3})
            if RESUMO(t): return '- Resumo. ' * 30
            return '*' + (P * 20)[:L] + '*'
        pr.reply = rep; pg = page(b, pr, **modelo); s = story('s1', 1, 200); s.update({'sim': SIM} if sim else {}); imp(pg, s); opn(pg, 's1')
        if eco: ev(pg, "M.prefs.eco = 'on'")
        feitas = set()
        for i in range(1, N + 1):
            send(pg, f'AÇÃO-{i}- eu sigo em frente.'); feitas.add(i); pg.wait_for_timeout(250)
            if no_meio: no_meio(pg, i, feitas)
        for _ in range(5):
            vistas = set().union(*[x[0] for x in lidas]) if lidas else set()
            if feitas <= vistas: break
            ev(pg, "S.story.keepN = 99; S.story.keepDue = true; if (A) return 1; await M.keeper(false); return 1", sim)
            if sim: send(pg, 'AÇÃO-%d- fim.' % (N + 1)); pg.wait_for_timeout(300)
        falta = sorted(feitas - vistas); ok(not falta, f'{nome}: nenhuma ação sem leitura' + (f'; faltaram {falta}' if falta else f' ({len(lidas)} leituras, a maior com {max(x[1] for x in lidas)} caracteres, {k[0]} consultas)'))
        r = (pg, lidas, k[0]); return r
    fecha = lambda r: r[0].context.close()
    fecha(caso('econômico, 18 respostas, falha no meio', eco=True, ruim=(2,)))
    fecha(caso('normal, com o resumo arquivando no meio', ruim=(2, 3), L=1000, modelo={'ctx': 8000}))
    fecha(caso('simulação ligada, falha no meio', sim=True, ruim=(2,)))
    def volta(pg, i, feitas):
        if i == 10: ev(pg, "const m = S.story.messages.find(m => m.text.startsWith('AÇÃO-7-')); await M.rewindTo(m.id)"); pg.wait_for_timeout(300); feitas -= {7, 8, 9, 10}; pg.fill('#in', '')
    fecha(caso('com Voltar', eco=True, ruim=(2,), no_meio=volta))
    def regera(pg, i, feitas):
        if i in (6, 9): pg.evaluate("document.querySelector('#msgs [data-act=regen]').click()"); pg.wait_for_timeout(300); free(pg); pg.wait_for_timeout(300)
    fecha(caso('com Regerar', eco=True, ruim=(2,), no_meio=regera))
    # teto
    pr = Prov(); pg = page(b, pr, ctx=64000); imp(pg, story('s2', 1, 200)); opn(pg, 's2')
    r = ev(pg, "if (!M.unread) return null; S.story.keepAt = {n: 0, k: ''}; for (let i = 0; i < 30; i++) S.story.messages.push({id: 'u' + i, role: i % 2 ? 'assistant' : 'user', text: '<' + i + '>' + 'z'.repeat(1500)}); const o = []; for (let k = 0; k < 9; k++) { const u = await M.unread(S.story); o.push([u.log.length, (u.log.match(/<\\d+>/g) || []).map(x => +x.slice(1, -1)), u.more]); S.story.keepAt = u.mark; if (!u.more) break; } return o")
    ok(r and all(x[0] <= 16000 for x in r) and set(sum((x[1] for x in r), [])) == set(range(30)) and len(r) >= 3 and not r[-1][2], f'acima de 16 mil: o resto fica para a próxima leitura {[(x[0], x[1][:1] + x[1][-1:]) for x in r or []]}')
    ev(pg, "S.story.keepAt = {n: 5, k: 'outra_0'}") ; r = ev(pg, "return M.unread ? (await M.unread(S.story)).log.includes('<29>') : null"); ok(r, 'marca de um caminho desfeito não vale: volta a ler as últimas'); pg.context.close()

def t_torto(b):
    print('== arquivo malformado não derruba o app')
    RUIM = {'format': 'mesa-rp-all-v1', 'stories': [], 'chars': [{'id': 'c2', 'name': {'a': 1}, 'tagline': '<img src=x onerror="window.__xss=1">', 'description': 'Texto que vale.', 'openings': [{'id': 'o', 'label': 'A', 'text': 'Oi.'}], 'lore': [{'id': 'l', 'name': 'L', 'keys': ['k'], 'content': 'c'}], 'tags': ['t'], 'updated': 5}]}
    abriu = lambda pg: ev(pg, "return S.view === 'library' && document.querySelectorAll('#lib .pc').length > 0") if pg.evaluate("!!window.__mesa") else False
    def de_novo(pg):   # reabre: no Claude a nuvem falsa precisa atravessar a recarga
        if CLAUDE: pg.evaluate("sessionStorage.setItem('nv', JSON.stringify([...window.__db]))"); pg.add_init_script("if (window.__db) JSON.parse(sessionStorage.getItem('nv') || '[]').forEach(([k, v]) => window.__db.set(k, v));")
        pg.reload(); pg.wait_for_timeout(900)
    pg = page(b, Prov()); n = len(errs)
    try: pg.evaluate("o => window.__mesa.importAllObj(o)", RUIM)
    except Exception: pass
    pg.wait_for_timeout(300); de_novo(pg); ok(abriu(pg) and 'Ficha sem nome' in pg.inner_text('#lib'), 'nome que é objeto: importa, reabre e a biblioteca aparece'); pg.context.close()
    pg = page(b, Prov()); ev(pg, "await S.store.setChar(A); S.index.chars.push({id: 'c2', name: A.name, updated: 5}); S.index.stories.push({id: 'hh', title: {a: 1}, updated: 5, charId: 'c2', charName: [1], last: {}}); await S.store.setIndex(S.index)", RUIM['chars'][0]); de_novo(pg)
    ok(abriu(pg) and 'Texto que vale.' == ev(pg, "return (S.chars.get('c2') || {}).description"), 'ficha torta que já estava gravada: o app abre, com o que dava para ler'); ok('com defeito' in pg.inner_text('#toast'), 'e avisa'); pg.context.close()
    # cada campo, com cada tipo errado
    pg = page(b, Prov()); r = ev(pg, """const good = {id: 'f', name: 'Nara', role: 'char', tagline: 'x', portrait: '', face: '', description: 'd', personality: 'p', scenario: 's', rules: 'r', examples: 'e', post: 'q', tags: ['a'], world: '', trLang: 'x', guide: {title: 'g', sections: []}, hist: [{t: 1, d: {name: 'N'}}], persona: {name: 'Teo', pro: 'ele', look: '', bio: '', extra: ''}, openings: [{id: 'o', label: 'L', blurb: '', text: 'Oi'}], lore: [{id: 'l', name: 'n', keys: ['Nara'], content: 'c', always: true}], created: 1, updated: 1};
      const st0 = {id: 'h', charId: 'f0', charName: 'Nara', title: 'T', created: 1, updated: 1, setup: {name: 'Teo', pro: 'ele', look: '', bio: '', extra: ''}, messages: [{id: 'm0', role: 'assistant', text: 'Oi', alts: ['Oi'], ai: 0, lore: []}, {id: 'm1', role: 'user', text: 'Olá'}], memory: 'm', notes: '', archived: 0, archiveChunks: 0, state: {lugar: 'x'}, npcs: [{id: 'n', name: 'Ivo'}], places: [{id: 'p', name: 'Cais'}], rep: [{id: 'g', grupo: 'G', nivel: 1}], rumors: [{id: 'r', fato: 'f', sabem: []}], diary: [{id: 'd', n: 1, title: 't', text: 'x', from: 0, to: 1}], vocab: [{id: 'v', w: 'a', m: 'b', who: 'Teo'}], slore: [{id: 's', name: 'n', keys: ['oi'], content: 'c'}], secrets: [{id: 'z', t: 's', sabem: [], susp: [], pistas: ''}], goals: [{id: 'g', t: 'g', s: 'ativo'}], agenda: [{id: 'a', t: 'a', day: 1, hm: ''}], pins: [{id: 'p', t: 'p'}]};
      const bad = [{a: 1}, [1], [{a: 1}], [null], 5, true, null, 'texto'], fail = []; let k = 0; const c = o => JSON.parse(JSON.stringify(o));
      const run = async (what, f) => { try { await f(); } catch (e) { fail.push(what + ': ' + String(e && e.message || e).slice(0, 90) + (e && e.stack ? ' @' + (e.stack.match(/at (\\w+)/) || [])[1] : '')); } };
      await run('ficha boa', async () => { await M.importAllObj({format: 'mesa-rp-all-v1', chars: [good], stories: []}); const s = Object.assign(c(st0), {charId: 'f'}); M.openStory(s); M.buildTurns(s, S.char, 2); });
      for (const key of Object.keys(good).filter(x => x !== 'id')) for (const v of bad) { const o = Object.assign(c(good), {id: 'f' + k++, [key]: v}); await run('ficha.' + key + '=' + JSON.stringify(v), async () => { await M.importAllObj({format: 'mesa-rp-all-v1', chars: [o], stories: []}); const ch = S.chars.get(o.id); if (!ch) { if (key === 'name' && v === null) return; throw new Error('sumiu'); } M.renderLibrary(); M.openEditor(ch); const s = Object.assign(c(st0), {id: 'hf' + k, charId: o.id}); M.openStory(s); M.buildTurns(s, S.char, 2); }); }
      await M.importAllObj({format: 'mesa-rp-all-v1', chars: [Object.assign(c(good), {id: 'f0'})], stories: []});
      for (const key of Object.keys(st0).filter(x => !['id', 'messages', 'archived', 'archiveChunks', 'charId'].includes(x))) for (const v of bad) { const o = Object.assign(c(st0), {id: 'g' + k++, [key]: v}); await run('história.' + key + '=' + JSON.stringify(v), async () => { await M.importAllObj({format: 'mesa-rp-all-v1', chars: [], stories: [{story: o, archive: []}]}); const s = await S.store.getStory(o.id); if (!s) throw new Error('sumiu'); M.openStory(s); M.renderLog(); M.buildTurns(s, S.char, 2); await M.openSheet('memory'); M.renderMemExtra(); M.closeSheet && M.closeSheet(); M.renderLibrary(); }); }
      return [fail, k];""")
    ok(not r[0], f'{r[1]} fichas e histórias com um campo torto de cada vez: nenhuma quebra' + ('' if not r[0] else f' ({len(r[0])}) ' + ' | '.join(r[0][:1] + r[0][-60:]))); pg.wait_for_timeout(500)
    # imagem de fora
    esp = []; pg.route('https://espiao.test/**', lambda q: (esp.append(q.request.url), q.abort()))
    J = 'data:image/jpeg;base64,/9j/4AAQ'; cs = [{'id': 'e%d' % i, 'name': 'E%d' % i, 'portrait': v, 'face': v, 'updated': 9} for i, v in enumerate(['https://espiao.test/a.png', '//espiao.test/b', 'data:image/png;base64,AA"),url("https://espiao.test/c', J])]
    ev(pg, "await M.importAllObj({format: 'mesa-rp-all-v1', chars: A, stories: [], imgs: {zz: 'data:image/png,x\")url(https://espiao.test/d)'}}); S.view = 'library'; M.renderLibrary()", cs); pg.wait_for_timeout(700)
    ok(not esp and ev(pg, "return ['e0', 'e1', 'e2', 'e3'].map(i => S.chars.get(i).portrait)") == ['', '', '', J], f'retrato com endereço de fora não é buscado; imagem guardada fica {esp}'); ok(not pg.evaluate("window.__xss"), 'nada executou'); pg.context.close()
    e2 = errs[n:]; del errs[n:]; ok(not e2, f'sem erro de página no caminho {e2[:3]}')

def t_espaco(b):
    print('== espaço cheio')
    pg = page(b, Prov(), ctx=64000); pg.add_init_script("navigator.storage.persist = async () => { localStorage.setItem('_pediu', 1); return true; }"); ss = [story('b%d' % i, 30, 600, updated=1000 + i, title='Campanha %d' % i) for i in range(4)]; imp(pg, *ss)
    for i in (0, 1, 2, 3): opn(pg, 'b%d' % i); send(pg, 'oi'); pg.wait_for_timeout(700)
    cks = lambda: ev(pg, "return Object.keys(localStorage).filter(k => k.startsWith('rp.ck.')).map(k => k.slice(6)).sort()"); usado = lambda: ev(pg, "return Object.keys(localStorage).reduce((a, k) => a + k.length + localStorage[k].length, 0) / 5242880")
    enche = lambda alvo: ev(pg, "const t = () => Object.keys(localStorage).reduce((a, k) => a + k.length + localStorage[k].length, 0); for (const n of [100000, 1000, 50]) { const z = 'x'.repeat(n); for (;;) { if (t() + n > A * 5242880) break; try { localStorage.setItem('zz' + Math.random(), z); } catch { break; } } }", alvo)
    ok(cks() == ['b0', 'b1', 'b2', 'b3'], 'quatro histórias com pontos de volta'); ok(not pg.is_visible('#savebar'), 'com espaço, nada aparece')
    enche(.82); ev(pg, "return 1"); pg.reload(); pg.wait_for_timeout(900); ok(pg.is_visible('#savebar') and 'está em 8' in pg.inner_text('#savebar') and len(cks()) == 4, f'aos 80% avisa antes de perder qualquer coisa ({usado():.0%})')
    ok(pg.evaluate("localStorage.getItem('_pediu')") == '1', 'pede armazenamento persistente ao navegador')
    if pg.is_visible('#savebar'):
        w = pg.evaluate("[document.querySelector('#savebar').scrollWidth <= innerWidth, [...document.querySelectorAll('#savebar button')].map(b => b.offsetHeight)]"); ok(w[0] and min(w[1]) >= 36, f'a faixa cabe no celular {w}')
        pg.click('#room-x'); opn(pg, 'b3'); send(pg, 'sigo'); pg.wait_for_timeout(700); ok(not pg.is_visible('#savebar'), 'Agora não: some e não volta à toa')
        enche(.91); pg.reload(); pg.wait_for_timeout(900); ok(pg.is_visible('#savebar') and 'está em 9' in pg.inner_text('#savebar'), 'aos 90% avisa de novo'); pg.click('#room-x')
    opn(pg, 'b3'); enche(1.0); visto = [cks()]; avisos = []
    for i in range(12):
        pg.evaluate("document.querySelector('#toast').hidden = true"); ev(pg, "S.story.messages.push({id: 'n' + A, role: 'user', text: 'y'.repeat(150)}); M.persist(true)", i); pg.wait_for_timeout(350); c = cks()
        if c != visto[-1]: visto.append(c); avisos.append(pg.inner_text('#toast') if pg.is_visible('#toast') else '')
        if len(visto) > 2: break
    ok([len(x) for x in visto] == [4, 3, 2] and visto[1] == ['b1', 'b2', 'b3'] and visto[2] == ['b2', 'b3'], f'sem espaço: sai um conjunto por vez, o da história mais parada primeiro {visto}')
    ok(len(avisos) == 2 and 'Campanha 0' in avisos[0] and 'Campanha 1' in avisos[1], f'e diz qual {avisos[:1]}'); ok(ev(pg, "const s = await S.store.getStory('b3'); return s.messages.length === S.story.messages.length"), 'e o que está sendo jogado foi salvo'); pg.context.close()

# imagem inventada: manchas e ruído, para pesar como foto de verdade
IMAGEM = """const img = async (w, h, seed, tipo) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'), d = x.createImageData(w, h); let n = seed; for (let i = 0; i < d.data.length; i += 4) { n = (n * 1103515245 + 12345) & 0x7fffffff; const g = (i / 4 / w | 0) / h * 160 + (n % 90); d.data[i] = g; d.data[i + 1] = (g + seed * 40) % 255; d.data[i + 2] = 200 - g / 2; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return await new Promise(r => c.toBlob(r, tipo || 'image/jpeg', .95)); };
  const ficha = (id, name) => ({id, name, role: 'char', description: 'Pessoa inventada, 40 anos.', openings: [{id: 'o', label: 'A', text: '*Chega.*'}], updated: 5}); const dim = async d => { const b = await createImageBitmap(await (await fetch(d)).blob()); return [b.width, b.height]; };"""
def t_foto(b):
    print('== foto de cena')
    pg = page(b, Prov(), ctx=32000); n0 = len(errs)
    foto = lambda q, id: ev(q, "const c = S.chars.get(A), f = c && M.fotoOf(c); return f ? {x: f.x, y: f.y, d: await S.store.getImg(f.id), id: f.id} : null", id)
    ev(pg, IMAGEM + "await M.importAllObj({format: 'mesa-rp-all-v1', chars: [Object.assign(ficha('p1', 'Nara Teste'), {portrait: 'data:image/jpeg;base64,/9j/4AAQ'}), ficha('p2', 'Ivo Teste')], stories: []}); S.view = 'library'; M.renderLibrary()")
    ok(foto(pg, 'p1') is None and foto(pg, 'p2') is None, 'personagem antigo, com ou sem retrato: sem foto de cena e sem erro')
    import base64
    arq = lambda w, h, s, t='image/jpeg': base64.b64decode(ev(pg, IMAGEM + "const f = await img(...A); return await new Promise(r => { const q = new FileReader(); q.onload = () => r(q.result.split(',')[1]); q.readAsDataURL(f); })", [w, h, s, t]))
    envia = lambda dados: (pg.set_input_files('#f-img', {'name': 'a.jpg', 'mimeType': 'image/jpeg', 'buffer': dados}), pg.wait_for_timeout(900))
    salva = lambda: (pg.click('#e-save'), pg.wait_for_timeout(700))
    ev(pg, "M.openEditor(S.chars.get('p1'))"); envia(arq(1600, 2400, 3)); salva(); f = foto(pg, 'p1'); teto = 220000 if CLAUDE else 130000
    ok(f and (f['x'], f['y']) == (50, 20) and len(f['d']) <= teto, f'enviar o retrato guarda a foto grande, enquadrada no alto e no meio ({len(f["d"]) if f else 0} caracteres)')
    if not f: return
    w = ev(pg, IMAGEM + "return await dim(A)", f['d']); ficha = ev(pg, "return JSON.stringify(await S.store.getChar('p1'))"); ok(w[0] <= 640 and w[1] <= 960 and w[0] >= 480 and abs(w[1] / w[0] - 1.5) < .01, f'medida {w}'); ok(f['d'][3000:3200] not in ficha and len(ficha) < 80000, f'fora da ficha ({len(ficha)} caracteres)')
    ok(ev(pg, "return await M.fotoCenaSet(S.chars.get('p1'), {x: 30, y: 140})") and [foto(pg, 'p1')[k] for k in 'xy'] == [30, 100], 'muda só o enquadramento, dentro de 0 a 100')
    r = ev(pg, IMAGEM + "const c = S.chars.get('p1'), a = c.portrait; const ok = await M.fotoCenaSet(c, {file: await img(900, 1400, 5)}); return [ok, c.portrait === a]"); g = foto(pg, 'p1'); ok(r == [True, True] and g['d'] != f['d'] and ev(pg, "return await S.store.getImg(A)", f['id']) is None, 'trocar só a foto: retrato igual, foto velha apagada')
    # outra foto, pequena demais; depois sem retrato
    ev(pg, "M.openEditor(S.chars.get('p1'))"); envia(arq(200, 300, 7)); salva(); ok(foto(pg, 'p1') is None and ev(pg, "return await S.store.getImg(A)", g['id']) is None and ev(pg, "return S.chars.get('p1').portrait.length > 500"), 'retrato novo e pequeno: a foto do antigo não fica valendo')
    ev(pg, "M.openEditor(S.chars.get('p1'))"); envia(arq(1200, 1800, 9)); pg.click('#e-cancel'); pg.wait_for_timeout(300); pg.click('#io button:has-text("Descartar")'); pg.wait_for_timeout(300); ok(foto(pg, 'p1') is None, 'sair sem salvar não troca a foto')
    ev(pg, "M.openEditor(S.chars.get('p1'))"); envia(arq(1200, 1800, 9)); salva(); f = foto(pg, 'p1'); ok(bool(f), 'troca de novo')
    ev(pg, "M.setLook('p1', {voice: {rate: 1.2}})"); ok(foto(pg, 'p1')['id'] == f['id'], 'mudar a voz não perde a foto')
    # arquivo da ficha, cópia e backup
    j = ev(pg, "return await M.cardJSON(S.chars.get('p1'))"); c2 = page(b, Prov()); ev(c2, "await M.importText(A)", j); c2.click('#e-save'); c2.wait_for_timeout(700); id2 = ev(c2, "return [...S.chars.values()].find(c => c.name === 'Nara Teste').id"); h = foto(c2, id2); ok(h and h['d'] == f['d'], 'a ficha em arquivo leva retrato e foto, e outro aparelho recebe'); c2.context.close()
    ev(pg, "S.view = 'library'; M.renderLibrary(); (document.querySelector('#lib .pc[data-id=p1] .cmore').click(), document.querySelector('#cmenu [data-act=dup]').click())"); pg.wait_for_timeout(400); salva(); r = ev(pg, "const c = [...S.chars.values()].find(c => /cópia/.test(c.name)); return c && c.id"); h = foto(pg, r); ok(h and h['d'] == f['d'] and h['id'] != f['id'], 'duplicar leva a foto, em cópia própria')
    imp(pg, story('sf', 5, charId='p1', charName='Nara Teste')); opn(pg, 'sf'); tudo = ev(pg, "return await M.allJSON()")
    c2 = page(b, Prov()); ev(c2, "await M.importAllObj(JSON.parse(A))", tudo); h = foto(c2, 'p1'); ok(h and h['d'] == f['d'] and h['x'] == f['x'], 'backup completo restaura a foto'); c2.context.close()
    um = ev(pg, "return await M.backupJSON()"); c2 = page(b, Prov()); ev(c2, "await M.importBackupObj(JSON.parse(A))", um); h = foto(c2, 'p1'); ok(h and h['d'] == f['d'], 'backup de uma história também'); c2.context.close()
    # Lixeira
    apaga = "S.view = 'library'; M.renderLibrary(); document.querySelector('#lib .pc[data-id=p1] .cmore').click(); const b = () => document.querySelector('#cmenu [data-act=del]'); b().click(); b().click();"
    ev(pg, apaga); pg.wait_for_timeout(400); ok(ev(pg, "return !S.chars.has('p1') && !!(await S.store.getImg(A))", f['id']), 'na Lixeira a foto fica guardada'); ev(pg, "await M.trashRestore('p1')"); h = foto(pg, 'p1'); ok(h and h['id'] == f['id'], 'restaurar traz a foto')
    ev(pg, apaga); pg.wait_for_timeout(400); ev(pg, "await M.trashPurge(true)"); r = ev(pg, "const ix = await S.store.getIndex(); return [await S.store.getImg(A), !!(ix.looks || {}).p1]", f['id']); ok(r == [None, False], f'apagar de vez leva a foto e o registro {r}')
    # dois aparelhos
    r = ev(pg, "const a = {q: {upd: 5, voice: 1, foto: {id: 'n', upd: 9}}, z: {upd: 1}}, b = {q: {upd: 7, voice: 2, foto: {id: 'v', upd: 3}}, w: {upd: 1, foto: {id: 'k', upd: 1}}}; return [M.mergeLooks(a, b), M.mergeLooks(b, a)].map(o => [o.q.voice, o.q.foto.id, !!o.z, o.w.foto.id])"); ok(r == [[2, 'n', True, 'k']] * 2, f'juntar dois aparelhos: voz mais nova e foto mais nova, cada uma pela sua data {r}')
    if CLAUDE:
        r = ev(pg, "const v = JSON.stringify([...window.__db.values()].map(x => JSON.stringify(x).length).sort((a, b) => b - a)[0]); return Number(v)"); ok(r < 235000, f'nenhum documento da nuvem passa do limite (maior: {r})')
    else:
        ev(pg, IMAGEM + "await M.importAllObj({format: 'mesa-rp-all-v1', chars: [ficha('p9', 'Rita Teste')], stories: []}); const t = () => Object.keys(localStorage).reduce((a, k) => a + k.length + localStorage[k].length, 0); while (t() < .76 * 5242880) localStorage.setItem('zz' + Math.random(), 'x'.repeat(50000)); M.openEditor(S.chars.get('p9'))"); envia(arq(1600, 2400, 11)); salva()
        ok(foto(pg, 'p9') is None and ev(pg, "return S.chars.get('p9').portrait.length > 500") and 'ficou só o retrato' in pg.inner_text('#toast'), 'navegador quase cheio: avisa, salva a ficha e fica o retrato'); ok(ev(pg, "return Object.keys(localStorage).reduce((a, k) => a + k.length + localStorage[k].length, 0) / 5242880") < .8, 'e não passa dos 80%')
        ev(pg, "await M.importAllObj(JSON.parse(A))", tudo); ok('foto grande não coube' in pg.inner_text('#toast') or 'fotos grandes não couberam' in pg.inner_text('#toast'), 'importar sem espaço para a foto também avisa'); ok(ev(pg, "return S.index.stories.length") >= 1, 'e as histórias entram')
    pg.context.close()

def t_onde(b):
    print('== lugar e hora no índice')
    pg = page(b, Prov(), ctx=32000); meta = lambda i: ev(pg, "return ((await S.store.getIndex()).stories.find(x => x.id === A) || {})", i)
    J = lambda **k: {'lugar': 'Praia do Norte', 'tipo': 'praia', 'clima': 'limpo', 'hora': '07:20', 'ch': [], **k}
    a = story('ga', 5, 200, game={'on': True, 'at': 'Praia do Norte', 'pl': [], 'kd': {}}, clock={'day': 3, 'min': 440}); a['messages'][4]['gv'] = {'0': J()}
    c = story('tx', 5, 200, state={'lugar': 'Oficina da vila', 'hora': 'fim de tarde'}); v = story('vz', 5, 200)
    imp(pg, a, c, v); o = {i: meta(i).get('onde') for i in ('ga', 'tx', 'vz')}
    ok(o['ga'] and {k: o['ga'][k] for k in ('lugar', 'tipo', 'dia', 'hora', 'periodo')} == {'lugar': 'Praia do Norte', 'tipo': 'praia', 'dia': 3, 'hora': '07:20', 'periodo': 'manha'}, f"Modo jogo: {o['ga']}")
    ok(o['tx'] and o['tx']['lugar'] == 'Oficina da vila' and o['tx']['hora'] == '' and o['tx']['quando'] == 'fim de tarde' and o['tx']['periodo'] == 'tarde', f"modo de texto, sem relógio: {o['tx']}"); ok(o['vz'] and o['vz']['lugar'] == '' and o['vz']['dia'] == 0, 'história sem lugar anotado: vazio, sem erro')
    ok(len(json.dumps(o['ga'])) < 200, 'resumo pequeno')
    # história antiga: sem o campo, ganha ao abrir, sem virar mudança
    ev(pg, "S.index.stories.forEach(m => { delete m.onde; }); await S.store.setIndex(S.index); " + ("[...window.__db.entries()].forEach(([k, v]) => { if (v.stories) v.stories.forEach(m => { delete m.onde; }); }); S.index.stories.forEach(m => { delete m.onde; });" if CLAUDE else '')); ok('onde' not in meta('ga'), 'índice antigo, sem o campo')
    opn(pg, 'ga'); pg.wait_for_timeout(900); m = meta('ga'); ok((m.get('onde') or {}).get('lugar') == 'Praia do Norte' and m['updated'] == 1000 and 'onde' not in ev(pg, "return await S.store.getStory('ga')"), 'ganha ao abrir, e a data da história não muda'); ok('onde' not in meta('vz'), 'as outras esperam ser abertas')
    ev(pg, "S.story.messages[4].gv[0] = Object.assign({}, S.story.messages[4].gv[0], {lugar: 'Mercado', tipo: 'bairro'}); S.story.clock = {day: 4, min: 1290}; M.persist(true)"); pg.wait_for_timeout(500); w = meta('ga')['onde']; ok((w['lugar'], w['dia'], w['hora'], w['periodo']) == ('Mercado', 4, '21:30', 'noite'), f'atualiza ao salvar {w}')
    r = ev(pg, "const v = {stories: [{id: 'a', updated: 5}, {id: 'b', updated: 5, onde: {lugar: 'aqui'}}], chars: []}; M.mergeIndex(v, {stories: [{id: 'a', updated: 5, onde: {lugar: 'lá'}}, {id: 'b', updated: 5}], chars: []}, 0); return v.stories.map(x => x.onde.lugar)"); ok(r == ['lá', 'aqui'], 'aparelho com índice antigo não apaga o campo do outro')
    ev(pg, "delete S.index.stories.find(x => x.id === 'ga').onde; for (const v of ['texto', 5, [1], {lugar: {a: 1}}]) { S.index.stories.find(x => x.id === 'vz').onde = v; M.renderLibrary(); }"); pg.context.close()

def t_telas(b):
    print('== o que as telas pegam')
    pg = page(b, Prov(), ctx=32000)
    r = ev(pg, IMAGEM + """await M.importAllObj({format: 'mesa-rp-all-v1', stories: [], chars: [ficha('p1', 'Nara Teste'), Object.assign(ficha('p2', 'Ivo Teste'), {portrait: 'data:image/jpeg;base64,/9j/4AAQ'}), Object.assign(ficha('p3', 'Rita Teste'), {portrait: await M.fileToPortrait(await img(900, 1400, 3))})]});
      const c = i => S.chars.get(i), o = []; o.push(await M.fotoCena(c('p1')), await M.fotoCena(null), await M.fotoCena(c('p2'))); await M.fotoCenaSet(c('p3'), {file: await img(900, 1400, 5), x: 35}); const f = await M.fotoCena(c('p3')); o.push([f.own, f.pos, f.src !== c('p3').portrait, f.src.length > c('p3').portrait.length]);
      const id = M.fotoOf(c('p3')).id; await S.store.delImg(id); S.index.looks.p3.foto.id = 'sumiu'; const g = await M.fotoCena(c('p3')); o.push([g.own, g.src === c('p3').portrait, g.pos]); return o;""")
    ok(r[0] is None and r[1] is None, 'sem imagem: null'); ok(r[2] == {'src': 'data:image/jpeg;base64,/9j/4AAQ', 'x': 50, 'y': 20, 'pos': '50% 20%', 'own': False}, 'personagem antigo: o retrato, no enquadramento padrão'); ok(r[3] == [True, '35% 20%', True, True], f'com foto de cena: ela, com o enquadramento {r[3]}'); ok(r[4] == [False, True, '50% 20%'], 'imagem que sumiu do aparelho: volta ao retrato')
    imp(pg, story('ga', 5, 200, state={'lugar': 'Praia do Norte'}, clock={'day': 3, 'min': 440}), story('tx', 5, 200, state={'lugar': 'Oficina', 'hora': 'fim de tarde'}), story('vz', 5, 200))
    r = ev(pg, "S.index.stories.find(x => x.id === 'vz').onde = [1]; return ['ga', 'tx', 'vz', 'nada'].map(M.storyWhere)"); ok(r[0]['texto'] == 'Praia do Norte · Dia 3, 07:20' and r[0]['tipo'] == 'praia' and r[0]['periodo'] == 'manha', f'lugar e hora sem abrir {r[0]}'); ok(r[1]['texto'] == 'Oficina · fim de tarde', 'hora só em palavras também serve'); ok(r[2] is None and r[3] is None, 'sem saber: null')
    opn(pg, 'ga'); ok(ev(pg, "S.story.clock = {day: 5, min: 60}; return M.storyWhere('ga').texto") == 'Praia do Norte · Dia 5, 01:00', 'história aberta: vale o que está na tela, antes de salvar'); pg.context.close()

SO_API = {'chave', 'espaco'}
BLOCOS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('t_')}
if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, f in BLOCOS.items():
            if sys.argv[1:] and k not in sys.argv[1:]: continue
            for CLAUDE in (True, False):
                if CLAUDE and k in SO_API: continue
                try: f(b)
                except Exception as e: ok(False, f'{k}: parou no meio: {str(e).splitlines()[0]}')
    print('errors', errs); ok(not errs, 'sem erros de página')
