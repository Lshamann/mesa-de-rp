# Conectar um modelo colando a chave: caminho simples, modos do OpenRouter, reservas, quem respondeu, erros e a cena sem modelo.
# Tudo pela interface de verdade, com um OpenRouter falso que segue o campo "models" como o de verdade.
import os, sys, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html')
html = open(APP, encoding='utf-8').read()
FOTOS = sys.argv[1] if len(sys.argv) > 1 else ''
URL = 'https://mesa.test/app.html'
KEY = 'sk-or-v1-CHAVEDETESTE1234'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
CORS = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'}
H = {'down': set(), 'gone': set(), 'mode': '', 'chat': [], 'outros': []}
CTX = {}

def api(route):
    q = route.request; u = q.url
    if q.method == 'OPTIONS': return route.fulfill(status=204, headers=CORS)
    js = lambda st, o: route.fulfill(status=st, content_type='application/json', headers=CORS, body=json.dumps(o))
    if H['mode'] == 'rede': return route.abort()
    if u.endswith('/models'): return js(200, {"data": [{"id": i, "context_length": c} for i, c in CTX.items() if i not in H['gone']]})
    b = json.loads(q.post_data); H['chat'].append(b); H['auth'] = q.headers.get('authorization')
    if H['mode'] == 'chave': return js(401, {"error": {"message": "User not found. " + KEY, "code": 401}})
    if H['mode'] == 'cota': return js(429, {"error": {"message": "Rate limit exceeded: free-models-per-day. Add 10 credits to unlock", "code": 429}})
    if H['mode'] == 'credito': return js(402, {"error": {"message": "Insufficient credits", "code": 402}})
    line = b.get('models') or [b['model']]
    if len(line) > 3: return js(400, {"error": {"message": "'models' array must have 3 items or fewer.", "code": 400}})
    bad = [x for x in line if x not in CTX or x in H['gone']]
    if bad: return js(400, {"error": {"message": bad[0] + " is not a valid model ID", "code": 400}})
    up = [x for x in line if x not in H['down']]
    if not up: return js(429, {"error": {"message": "Provider returned error", "code": 429}})
    txt = json.dumps(b['messages'], ensure_ascii=False)
    out = '*O Mestre sorri.* "Entre."' if len(b['messages']) > 1 else 'ok'
    ev = lambda o: 'data: ' + json.dumps(o) + '\n\n'
    route.fulfill(status=200, content_type='text/event-stream', headers=CORS, body=ev({"model": up[0].replace(':free', '') + '-20261201' + (':free' if ':free' in up[0] else ''), "choices": [{"delta": {"content": out}}]}) + ev({"choices": [{"delta": {}, "finish_reason": "stop"}]}) + 'data: [DONE]\n\n')

def page(b, saved=None, w=412):
    cx = b.new_context(viewport={'width': w, 'height': 915}, has_touch=True, is_mobile=True); pg = cx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)))
    pg.route('**/*', lambda r: (H['outros'].append(r.request.url), r.abort()))
    pg.route('https://openrouter.ai/**', api); pg.route('https://api.groq.com/**', api); pg.route('https://generativelanguage.googleapis.com/**', api)
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
    pg.add_init_script("window.__MESA_TEST=1;window.__MESA_REAL_UI=1;" + ("if(!localStorage.getItem('rp.models'))localStorage.setItem('rp.models',%s);" % json.dumps(json.dumps(saved)) if saved else ''))
    pg.goto(URL); pg.wait_for_timeout(1000); return pg
ev = lambda pg, js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
foto = lambda pg, n: FOTOS and pg.screenshot(path=os.path.join(FOTOS, n + '.png'))
saved = lambda pg: ev(pg, "return JSON.parse(localStorage.getItem('rp.models') || 'null');")
CABE = """() => [...document.querySelectorAll('#models-box *, .composer *, .g-hd *')].filter(e => e.offsetParent && !e.closest('.tray')).filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 1 || (e.matches('button, a[href], summary, select') && r.height < 36); }).map(e => e.id || e.textContent.slice(0, 30))"""
def cabe(pg, onde): x = pg.evaluate(CABE); ok(not x, 'cabe na tela e no dedo: ' + onde + ' ' + str(x))
def fim(pg):
    if pg.is_visible('#b-game'): pg.click('#b-game'); pg.wait_for_timeout(500)
    k = 0
    while pg.is_visible('#g-next') and k < 40: pg.click('#g-next'); pg.wait_for_timeout(60); k += 1
    pg.wait_for_timeout(500)
def manda(pg, t):
    pg.fill('#in', t); pg.click('#b-send'); pg.wait_for_timeout(900); fim(pg)

with sync_playwright() as p:
    b = p.chromium.launch()
    # ---- usuário novo, sem modelo: nenhum beco
    pg = page(b); MODES = ev(pg, "return M.OR_MODES;"); ids = {k: [x[0] for x in v['list']] for k, v in MODES.items()}
    CTX.update({i: 64000 for l in ids.values() for i in l}); CTX.update({'gemini-flash-latest': 100000, 'openai/gpt-oss-120b': 131072})
    G = ids['gratis']; CTX[G[1]] = 9000
    ok(all(1 < len(l) <= 3 for l in ids.values()), 'cada modo tem um principal e reservas, no máximo 3')
    ok(all(i.endswith(':free') for i in G) and not any(i.endswith(':free') for k in ('barato', 'qualidade') for i in ids[k]), 'lista do modo Grátis só tem modelos :free')
    ok(not any('openrouter/' in i for l in ids.values() for i in l), 'nada de openrouter/auto ou openrouter/free')
    ok(pg.is_visible('[data-bact=hide]'), 'aviso aparece na primeira vez'); foto(pg, '1_aviso')
    pg.click('[data-bact=hide]'); pg.wait_for_timeout(200); ok(pg.is_hidden('#banner') and pg.is_visible('[data-act=lib-models]'), 'Agora não esconde o aviso e deixa o caminho no menu'); foto(pg, '2_menu')
    pg.reload(); pg.wait_for_timeout(1000); ok(pg.is_hidden('#banner'), 'Agora não é lembrado depois de recarregar')
    pg.click('#lib .mhero [data-act=quick]'); pg.wait_for_timeout(1200); fim(pg); foto(pg, '3_cena_sem_modelo'); cabe(pg, 'cena sem modelo')
    ok(pg.is_visible('#b-setai') and pg.is_hidden('#in') and pg.is_hidden('#b-send'), 'na cena sem modelo há um botão no lugar do campo apagado')
    ok(pg.is_hidden('#banner'), 'aviso não cobre a cena')
    pg.click('#b-setai'); pg.wait_for_timeout(400); foto(pg, '4_conectar'); cabe(pg, 'conectar, 412 px')
    ok(pg.is_visible('#qk-key') and pg.evaluate("!document.querySelector('#m-adv').open") and pg.is_hidden('#m-base') and pg.is_hidden('#m-temp'), 'botão leva ao caminho simples, com Avançado fechado')
    ok(pg.query_selector('input[name=qk-mode]') is None and 'Modo Grátis' in pg.inner_text('.qk') and not any(x in pg.inner_text('.qk') for x in ('Bom e barato', 'Qualidade')), 'modos pagos escondidos enquanto não forem testados')
    LIGA = "M.OR_MODES.barato.off = M.OR_MODES.qualidade.off = false;"; ev(pg, LIGA); pg.check('input[name=qk-prov][value=groq]'); pg.check('input[name=qk-prov][value=openrouter]')
    ok('gasta crédito' not in pg.inner_text('.qk'), 'Grátis não fala em gasto'); pg.check('input[name=qk-mode][value=barato]'); ok('gasta crédito' in pg.inner_text('.qk'), 'modo pago avisa antes de conectar'); pg.check('input[name=qk-mode][value=gratis]')
    ev(pg, "M.OR_MODES.barato.off = M.OR_MODES.qualidade.off = true;"); pg.check('input[name=qk-prov][value=groq]'); pg.check('input[name=qk-prov][value=openrouter]')
    st = lambda: pg.inner_text('#qk-status')
    # ---- erros claros, sem apagar a chave
    pg.click('[data-act=qk-go]'); ok('Falta colar a chave' in st(), 'sem chave: diz o que falta')
    pg.fill('#qk-key', 'gsk_abcdef123456'); pg.click('[data-act=qk-go]'); pg.wait_for_timeout(200); ok('Groq' in st() and not H['chat'], 'chave de outro provedor não é enviada')
    pg.fill('#qk-key', KEY)
    for md, tx in (('chave', 'não aceitou esta chave'), ('cota', 'cota grátis de hoje acabou'), ('credito', 'sem crédito'), ('rede', 'Confira a internet')):
        H['mode'] = md; pg.click('[data-act=qk-go]'); pg.wait_for_timeout(500)
        ok(tx in st() and KEY not in st() and pg.input_value('#qk-key') == KEY and not saved(pg), 'erro ' + md + ': mensagem clara, sem a chave no texto, e nada apagado')
        if md == 'cota': foto(pg, '5_cota'); ok('outro modo' not in st(), 'não sugere um modo que não existe')
    ok(KEY not in ev(pg, "return M.S && document.body.innerText;"), 'a chave não aparece na tela')
    # ---- conectar com um modelo da lista fora do catálogo
    H['mode'] = ''; H['gone'] = {G[2]}; pg.click('[data-act=qk-go]'); pg.wait_for_timeout(1500); m = saved(pg)['list'][0]
    ok(m['model'] == G[0] and m['alts'] == [G[1]], 'conecta com o principal e as reservas que existem no catálogo')
    ok(m['ctx'] == 9000 and ev(pg, "return M.maxBytes();") < 9000 * 3, 'vale o menor contexto da fila')
    ok(pg.is_visible('#in') and pg.is_hidden('#b-setai') and pg.is_hidden('#sheet'), 'conectou e voltou para a cena, pronta para jogar')
    # ---- reservas
    n = len(H['chat']); manda(pg, 'Entro na taverna.'); c = H['chat'][n]
    ok(c['model'] == G[0] and c['models'] == G[:2] and H['auth'] == 'Bearer ' + KEY, 'pedido leva a fila no campo models')
    ok(pg.query_selector('.g-by') and '(reserva)' not in pg.inner_text('.g-by'), 'palco mostra quem respondeu'); foto(pg, '6_principal')
    H['down'] = {G[0]}; n = len(H['chat']); manda(pg, 'Peço uma sopa.')
    ok(sum('Peço uma sopa' in json.dumps(x['messages'][-1], ensure_ascii=False) for x in H['chat'][n:n + 1]) == 1 and '(reserva)' in pg.inner_text('.g-by'), 'principal com 429: a reserva responde no mesmo envio e a tela avisa'); foto(pg, '7_reserva'); cabe(pg, 'palco com reserva')
    pg.click('#g-log'); pg.wait_for_timeout(300); tags = [x.inner_text() for x in pg.query_selector_all('#msgs .by')]; foto(pg, '8_roteiro')
    ok(len(tags) == 2 and '(reserva)' not in tags[0] and tags[1].startswith('respondeu: ') and tags[1].endswith('(reserva)'), 'Roteiro mostra quem respondeu cada mensagem'); pg.click('#g-log')
    H['down'] = set(); H['gone'] = {G[1]}; manda(pg, 'Olho a porta.')
    ok(saved(pg)['list'][0]['alts'] == [G[2]] and ev(pg, "return !M.S.error;"), 'reserva que saiu do catálogo é trocada sozinha e a cena segue')
    H['gone'] = set()
    ok(all(x.endswith(':free') for q in H['chat'] for x in (q.get('models') or [q['model']])), 'modo Grátis nunca pediu modelo pago')
    ok(ev(pg, "return M.routeOf({preset:'openrouter', mode:'gratis', model:'pago/a', alts:['x/b:free','pago/c']}).join();") == 'x/b:free', 'mesmo com a lista mexida, pago não entra no Grátis')
    H['mode'] = 'cota'; manda(pg, 'Espero.'); t = pg.inner_text('#g-box'); foto(pg, '9_cota_na_cena')
    ok('Acabou a cota grátis de hoje' in t and 'não resolve' in t, 'cota do dia acabou no meio do jogo: mensagem clara'); H['mode'] = ''
    # ---- trocar de modo com a chave salva; backup sem chave
    pg.click('#g-box [data-act=go-models]'); pg.wait_for_timeout(300); foto(pg, '10_lista'); cabe(pg, 'seus modelos'); ev(pg, LIGA); pg.click('[data-act=m-new]'); pg.check('input[name=qk-mode][value=barato]'); pg.click('[data-act=qk-go]'); pg.wait_for_timeout(1200); s = saved(pg)
    ok(len(s['list']) == 2 and s['active'] == s['list'][1]['id'] and s['list'][1]['mode'] == 'barato' and s['list'][1]['key'] == KEY, 'troca de modo aproveita a chave já salva')
    ok(ev(pg, 'return !M.S.error;'), 'trocar de modelo tira o erro velho da tela')
    ok(KEY not in ev(pg, "return await M.allJSON();") and KEY not in ev(pg, "return localStorage.getItem('rp.nomodel') + (localStorage.getItem('rp.log') || '');"), 'a chave não entra no backup')
    ok(not pg.errs, 'sem erros de página ' + str(pg.errs)); pg.context.close()
    # ---- do menu, "Conectar e jogar" já joga; Gemini e Groq sem fila
    pg = page(b, w=320); H['chat'].clear(); pg.click('[data-bact=models]'); pg.wait_for_timeout(300); pg.check('input[name=qk-prov][value=gemini]'); foto(pg, '11_gemini_320'); cabe(pg, 'conectar, 320 px')
    ok(pg.query_selector('input[name=qk-mode]') is None and 'sem reserva' in pg.inner_text('.qk'), 'Gemini: cartão simples, sem prometer reserva')
    pg.fill('#qk-key', 'AIzaTESTE'); pg.check('input[name=qk-prov][value=groq]'); ok(pg.input_value('#qk-key') == '', 'trocar de provedor não leva a chave junto')
    pg.fill('#qk-key', 'gsk_TESTE'); pg.click('[data-act=qk-go]'); pg.wait_for_timeout(1500)
    ok('models' not in H['chat'][0] and H['auth'] == 'Bearer gsk_TESTE', 'Groq: um modelo só'); ok(ev(pg, "return M.S.view;") == 'chat', 'Conectar e jogar abre o jogo'); ok(not pg.errs, 'sem erros de página ' + str(pg.errs)); pg.context.close()
    # ---- perfil antigo: joga e continua editável em Avançado
    CTX['velho/modelo'] = 32000; OLD = {"list": [{"id": "a", "preset": "openrouter", "name": "Meu", "base": "https://openrouter.ai/api/v1", "key": KEY, "model": "velho/modelo", "ctx": 16000, "maxTokens": "", "temp": 0.7, "topP": ""}], "active": "a"}
    pg = page(b, OLD); H['chat'].clear(); ok(pg.is_hidden('#banner'), 'perfil antigo: sem aviso'); pg.click('#lib .mhero [data-act=quick]'); pg.wait_for_timeout(1200); fim(pg); manda(pg, 'Oi.')
    ok(H['chat'] and all('models' not in x and x['model'] == 'velho/modelo' and x['temperature'] == 0.7 for x in H['chat']) and saved(pg) == OLD, 'perfil antigo joga igual, sem reservas')
    pg.evaluate("document.querySelector('#b-models').click()"); pg.wait_for_timeout(300); pg.click('[data-act=m-edit]'); ok('avançado' in pg.inner_text('#models-box h4').lower() and pg.input_value('#m-temp') == '0.7', 'perfil antigo abre em Avançado')
    pg.fill('#m-temp', '0.5'); pg.click('[data-act=m-save]'); ok(saved(pg)['list'][0]['temp'] == 0.5, 'e salva'); pg.click('[data-act=m-new]'); ok(pg.is_hidden('#m-base'), 'Avançado fechado ao adicionar'); pg.click('#m-adv summary'); ok(pg.is_visible('#m-base') and pg.is_visible('#m-top'), 'formulário completo dentro de Avançado')
    pg.click('#m-adv summary'); pg.evaluate("() => { document.querySelector('#m-adv summary').click(); const s = document.querySelector('#m-preset'); s.value = 'groq'; s.dispatchEvent(new Event('change', {bubbles: true})); }"); pg.wait_for_timeout(200); ok(pg.is_visible('#m-base') and 'groq' in pg.input_value('#m-base'), 'mexer no provedor logo ao abrir não fecha o Avançado'); pg.select_option('#m-preset', 'openrouter')
    foto(pg, '12_avancado'); cabe(pg, 'Avançado aberto')
    # modelo do modo trocado à mão vira perfil comum
    pg.click('#m-adv summary'); pg.click('[data-act=qk-go]'); pg.wait_for_timeout(1200); pg.evaluate("document.querySelector('#b-models').click()"); pg.wait_for_timeout(300); pg.click('.slist li.cur [data-act=m-edit]'); pg.fill('#m-model', 'velho/modelo'); pg.click('[data-act=m-save]'); m = saved(pg)['list'][-1]
    ok(m['model'] == 'velho/modelo' and 'alts' not in m and 'mode' not in m, 'trocar o modelo à mão tira as reservas do modo'); ok(not pg.errs, 'sem erros de página ' + str(pg.errs))
    b.close()
