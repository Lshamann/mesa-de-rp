# Testa a sincronização com GitHub falso: ver senha, trocar token vencido e recomeçar com senha nova.
import os, json, re, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html'), encoding='utf-8').read()
URL = 'https://mesa.test/app.html'
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m)
GIST = {}; TOK = {'ok': 'ghp_' + 'x' * 36}
def gh_route(route):
    req = route.request; url = req.url; meth = req.method
    H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET,POST,PATCH,OPTIONS'}
    if meth == 'OPTIONS': return route.fulfill(status=204, headers=H)
    if req.headers.get('authorization') != 'Bearer ' + TOK['ok']: return route.fulfill(status=401, headers=H, body='{}')
    def js(o, st=200): route.fulfill(status=st, headers=dict(H, **{'Content-Type': 'application/json'}), body=json.dumps(o))
    now = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime()) + '.%03dZ' % (int(time.time() * 1000) % 1000)
    path = url.split('api.github.com')[1]
    if path == '/user': return js({'login': 'Lshamann'})
    if path.startswith('/gists?'): return js([{'id': k, 'files': {f: {} for f in v['files']}} for k, v in GIST.items()])
    if path == '/gists' and meth == 'POST':
        b = json.loads(req.post_data); gid = 'g%d' % (len(GIST) + 1)
        GIST[gid] = {'files': {k: v['content'] for k, v in b['files'].items()}, 'updated_at': now}
        return js({'id': gid, 'updated_at': now}, 201)
    m = re.match(r'/gists/(\w+)$', path)
    if m:
        g = GIST.get(m.group(1))
        if not g: return js({}, 404)
        if meth == 'PATCH':
            b = json.loads(req.post_data)
            for k, v in b['files'].items(): g['files'][k] = v['content']
            g['updated_at'] = now
        return js({'id': m.group(1), 'updated_at': g['updated_at'], 'files': {k: {'content': c, 'truncated': False} for k, c in g['files'].items()}})
    return js({}, 404)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 400, 'height': 820}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('https://api.github.com/**', gh_route)
    pg.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html))
    pg.add_init_script("window.__MESA_TEST = 1;")
    pg.goto(URL); pg.wait_for_timeout(1200)
    cfg = lambda: json.loads(pg.evaluate("localStorage.getItem('rp.sync')") or 'null')
    pg.click('#b-settings'); pg.wait_for_timeout(400)
    pg.fill('#sy-token', TOK['ok']); pg.fill('#sy-p1', 'segredo123'); pg.fill('#sy-p2', 'segredo123'); pg.click('[data-sy=connect]'); pg.wait_for_timeout(3000)
    ok(len(GIST) == 1 and cfg() and cfg()['pass'] == 'segredo123', 'conectou e criou o arquivo')
    content0 = list(GIST.values())[0]['files']['mesa-rp.sync.json']
    # ver senha
    pg.click('#sync-box summary >> text=Ver senha de criptografia'); pg.click('[data-sy=showpass]'); pg.wait_for_timeout(100)
    ok(pg.inner_text('#sy-pass') == 'segredo123', 'Ver senha mostra a senha guardada')
    # token vence
    TOK['ok'] = 'ghp_' + 'y' * 36
    pg.click('[data-sy=now]'); pg.wait_for_timeout(2000)
    ok('recusou o token' in pg.inner_text('#sync-box'), 'token vencido avisa')
    ok(pg.evaluate("document.querySelector('#sync-box details.pdet').open"), 'Trocar token já aparece aberto')
    pg.fill('#sy-newtoken', 'ghp_' + 'z' * 36); pg.click('[data-sy=retoken]'); pg.wait_for_timeout(1500)
    ok('recusou' in pg.inner_text('#sy-msg'), 'token errado é recusado sem mexer em nada')
    pg.fill('#sy-newtoken', TOK['ok']); pg.click('[data-sy=retoken]'); pg.wait_for_timeout(2500)
    c = cfg()
    ok(c['token'] == TOK['ok'] and c['pass'] == 'segredo123' and c['gist'] == 'g1' and not c.get('err'), 'Trocar token mantém senha e arquivo e volta a sincronizar')
    # desconectar e esquecer a senha
    pg.click('[data-sy=off]'); pg.wait_for_timeout(100)
    ok('a senha sai deste aparelho' in pg.inner_text('[data-sy=off]'), 'Desconectar avisa que a senha sai do aparelho')
    pg.click('[data-sy=off]'); pg.wait_for_timeout(300)
    pg.fill('#sy-token', TOK['ok']); pg.fill('#sy-p1', 'outra9999'); pg.fill('#sy-p2', 'outra9999'); pg.click('[data-sy=connect]'); pg.wait_for_timeout(2500)
    ok('não abre' in pg.inner_text('#sy-msg') and pg.is_visible('[data-sy=replace]'), 'senha errada oferece recomeçar')
    pg.click('[data-sy=replace]'); pg.wait_for_timeout(100)
    ok('Confirmar' in pg.inner_text('[data-sy=replace]'), 'recomeçar pede confirmação')
    pg.click('[data-sy=replace]'); pg.wait_for_timeout(3000)
    c = cfg()
    ok(c and c['pass'] == 'outra9999' and c['gist'] == 'g1' and len(GIST) == 1, 'conectado com a senha nova no mesmo arquivo')
    ok(list(GIST.values())[0]['files']['mesa-rp.sync.json'] != content0, 'arquivo do GitHub foi substituído')
    pg.click('[data-sy=now]'); pg.wait_for_timeout(2000)
    ok('Conectado como @Lshamann' in pg.inner_text('#sync-box') and 'não abre' not in pg.inner_text('#sync-box'), 'sincroniza normalmente depois')
    # foto de cena viaja, troca e some junto com o personagem (imagem inventada, feita na hora)
    FOTO = "const img = async s => { const c = document.createElement('canvas'); c.width = 700; c.height = 1050; const x = c.getContext('2d'); for (let i = 0; i < 400; i++) { x.fillStyle = `hsl(${(i * s) % 360} 60% 50%)`; x.fillRect((i * 37) % 700, (i * 91) % 1050, 60, 80); } return await new Promise(r => c.toBlob(r, 'image/jpeg', .9)); };"
    cx2 = b.new_context(viewport={'width': 400, 'height': 820}); q = cx2.new_page(); q.on('pageerror', lambda e: errs.append(str(e))); q.route('https://api.github.com/**', gh_route); q.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body='')); q.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); q.add_init_script("window.__MESA_TEST = 1;"); q.goto(URL); q.wait_for_timeout(1000)
    ev = lambda g, js: g.evaluate("async () => { const M = window.__mesa, S = M.S; " + js + " }"); syn = lambda g: (ev(g, "await M.syncNow(true)"), g.wait_for_timeout(300))
    ve = lambda g: ev(g, "const c = S.chars.get('ft'), f = c && M.fotoOf(c); return f ? [f.id, f.x, ((await S.store.getImg(f.id)) || '').length > 5000] : null"); tem = lambda g, i: g.evaluate("i => !!localStorage.getItem('rp.img.' + i)", i)
    ev(pg, FOTO + "const f = await img(7), port = await M.fileToPortrait(f); await M.importAllObj({format: 'mesa-rp-all-v1', stories: [], chars: [{id: 'ft', name: 'Pessoa Teste', role: 'char', description: 'x', openings: [{id: 'o', text: 'oi'}], portrait: port, updated: 5}]}); await M.fotoCenaSet(S.chars.get('ft'), {file: f, x: 40})"); f1 = ve(pg); syn(pg)
    ev(q, "await M.syncConnect('%s', 'outra9999'); await M.syncNow(true)" % TOK['ok']); q.wait_for_timeout(400); ok(f1 and f1[1:] == [40, True] and ve(q) == f1, f'a foto de cena chega ao outro aparelho, com enquadramento {ve(q)}')
    ev(q, "M.setLook('ft', {voice: {rate: 1.3}})"); ev(pg, FOTO + "await M.fotoCenaSet(S.chars.get('ft'), {file: await img(11)})"); f2 = ve(pg); syn(pg); syn(q); syn(pg)
    ok(ve(q) == f2 and f2[0] != f1[0] and not tem(q, f1[0]) and ev(pg, "return M.lookOf('ft').voice.rate") == 1.3 and ve(pg) == f2, 'foto trocada num e voz mudada no outro: ficam as duas, e a foto velha sai')
    ev(pg, "S.view = 'library'; M.renderLibrary(); document.querySelector('#lib .pc[data-id=ft] .cmore').click(); const d = () => document.querySelector('#cmenu [data-act=del]').click(); d(); d();"); pg.wait_for_timeout(400); syn(pg); syn(q); ok(not ev(q, "return S.chars.has('ft')") and not tem(q, f2[0]) and tem(pg, f2[0]), 'excluído: some do outro aparelho, e fica na Lixeira deste')
    ev(pg, "await M.trashRestore('ft')"); syn(pg); syn(q); ok(ve(q) == f2 and ve(pg) == f2, 'restaurado: a foto volta nos dois'); cx2.close()
    print('errors', errs)
    ok(not errs, 'sem erros de página')
