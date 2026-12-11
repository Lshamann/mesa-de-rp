# Testa o modo econômico e o contador de pedidos na cópia com API (sem window.claude), com uma API falsa.
import os, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html')
html = open(APP, encoding='utf-8').read()
URL = 'https://mesa.test/app.html'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
MODEL = {"list": [{"id": "m1", "preset": "openrouter", "name": "Grátis", "base": "https://fake.api/v1", "key": "k", "model": "tester/modelo:free", "ctx": 32000, "maxTokens": "", "temp": 0.9, "topP": ""}], "active": "m1"}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    calls = []; mode = {'fail': False}
    def api(route):
        body = json.loads(route.request.post_data or '{}'); txt = json.dumps(body.get('messages', []), ensure_ascii=False)
        kind = 'keeper' if 'anotador de continuidade' in txt else 'other' if len(body.get('messages', [])) == 1 else 'reply'
        calls.append(kind)
        if mode['fail']:
            return route.fulfill(status=429, content_type='application/json', body=json.dumps({"error": {"message": "Rate limit exceeded: free-models-per-day"}}))
        out = json.dumps({"estado": {"lugar": "Praia", "hora": "tarde"}, "lore": []}) if kind == 'keeper' else ('*Tau ri.* "Sawa."' if kind == 'reply' else '- ok')
        route.fulfill(status=200, content_type='application/json', body=json.dumps({"choices": [{"message": {"content": out}, "finish_reason": "stop"}]}))
    pg.route('https://fake.api/**', api)
    pg.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
    pg.add_init_script("window.__MESA_TEST = 1; try { if (!localStorage.getItem('rp.models')) localStorage.setItem('rp.models', " + json.dumps(json.dumps(MODEL)) + "); } catch {}")
    pg.goto(URL); pg.wait_for_timeout(1200)
    ev = lambda js: pg.evaluate("async () => { const M = window.__mesa; " + js + " }")
    ok(ev("return M.ecoOn();") is True, 'modelo :free liga o modo econômico sozinho')
    pg.click('[data-act=quick][data-id=tau]'); pg.wait_for_timeout(1200)
    def send(t):
        pg.fill('#in', t); pg.click('#b-send'); pg.wait_for_timeout(900)
    send('Oi'); pg.wait_for_timeout(600)
    ok(calls.count('keeper') == 1, 'primeira resposta ainda monta o estado da cena')
    k0 = calls.count('keeper')
    for i in range(5): send('Ação ' + str(i))
    pg.wait_for_timeout(600)
    ok(calls.count('keeper') == k0, 'com o modo econômico, 5 respostas sem anotador extra')
    send('Ação 6'); pg.wait_for_timeout(800)
    ok(calls.count('keeper') == k0 + 1, 'anotador roda na sexta resposta')
    n = ev("return JSON.parse(localStorage.getItem('rp.req')).n;")
    ok(n == len(calls), 'contador de pedidos do dia confere com a API')
    ev("M.prefs.eco = 'off';")
    ok(ev("return M.ecoOn();") is False, 'desligar à mão vale mesmo com modelo grátis')
    k1 = calls.count('keeper')
    for i in range(3): send('Normal ' + str(i))
    pg.wait_for_timeout(800)
    ok(calls.count('keeper') == k1 + 1, 'sem o modo econômico, anotador a cada 3')
    pg.click('#b-settings'); pg.wait_for_timeout(300)
    ok(pg.is_visible('#seg-eco') and 'Pedidos feitos hoje' in pg.inner_text('#eco-count'), 'Ajustes mostra o modo e o contador')
    pg.click('#seg-eco >> text=Automático'); pg.wait_for_timeout(100)
    ok(ev("return M.ecoOn();") is True, 'Automático volta a ligar no modelo :free')
    pg.evaluate("document.querySelector('#b-close').click()"); pg.wait_for_timeout(200)
    ok(ev("return M.apiHttpError(429, JSON.stringify({error:{message:'Rate limit exceeded: free-models-per-day'}})).code;") == 'api_freelimit', 'erro 429 de cota diária reconhecido')
    ok(ev("return M.apiHttpError(429, JSON.stringify({error:{message:'Too many requests'}})).code;") == 'rate_limited', '429 comum continua sendo espera curta')
    mode['fail'] = True
    send('Mais uma'); pg.wait_for_timeout(800)
    ok('Acabou a cota grátis de hoje' in pg.inner_text('body'), 'aviso claro quando a cota grátis acaba')
    print('errors', errs)
    ok(not errs, 'sem erros de página')
