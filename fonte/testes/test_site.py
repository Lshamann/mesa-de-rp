# O site instalado (GitHub Pages) sem internet: cada página abre a si mesma, página de erro não vira a cópia guardada,
# rede parada usa a cópia, e quem tinha o cache antigo passa para o novo. MESA_SITE aponta para outra build.
import os, threading, time, http.server
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.environ.get('MESA_SITE') or os.path.join(HERE, '..', '..')
ok = lambda c, m: print(('PASS ' if c else 'FAIL ') + m, flush=True)
MODE = {'v': 'ok'}; SEEN = []
class Hd(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=SITE, **k)
    def log_message(s, *a): pass
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
    def do_GET(s):
        nav = s.path.split('?')[0].endswith(('/', '.html')); SEEN.append((MODE['v'], s.path)) if nav else 0
        if nav and MODE['v'] == 'off': s.close_connection = True; s.connection.close(); return
        if nav and MODE['v'] == 'slow': time.sleep(9)
        if nav and MODE['v'] in ('404', '503'): s.send_response(int(MODE['v'])); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(b'<title>ERRO DO SERVIDOR</title>'); return
        try: super().do_GET()
        except (BrokenPipeError, ConnectionResetError, ValueError): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Hd); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = 'http://localhost:%d/' % srv.server_port
with sync_playwright() as p:
    b = p.chromium.launch(); cx = b.new_context(); pg = cx.new_page()
    pg.goto(U + 'manifest.webmanifest'); pg.evaluate("async () => { const c = await caches.open('mesa-rp-v2'); await c.put('./index.html', new Response('<title>VELHO</title>', {headers: {'Content-Type': 'text/html'}})); const d = await caches.open('mesa-bergamot-v1'); await d.put('./modelo', new Response('pacote')); }")
    pg.goto(U); pg.wait_for_function("() => navigator.serviceWorker.controller", timeout=20000); pg.wait_for_timeout(1000); mesa = pg.title()
    k = pg.evaluate("async () => [await caches.keys(), !!(await (await caches.open('mesa-bergamot-v1')).match('./modelo'))]")
    ok('mesa-rp-v3' in k[0] and 'mesa-rp-v2' not in k[0] and k[1], 'o cache antigo sai, e o pacote do tradutor offline fica')
    pg.goto(U + 'prosa/'); prosa = pg.title(); pg.wait_for_timeout(500); ok(prosa != mesa, 'Mesa e Prosa são páginas diferentes (%s, %s)' % (mesa, prosa))
    def go(m, u):
        MODE['v'] = m; q = cx.new_page(); t = time.time()
        try: q.goto(u, timeout=20000); r = q.title()
        except Exception as e: r = 'NÃO ABRIU'
        q.close(); return r, time.time() - t
    ok(go('off', U)[0] == mesa, 'sem internet, depois de abrir a Prosa, a Mesa abre a Mesa')
    ok(go('off', U + 'prosa/')[0] == prosa, 'sem internet, a Prosa abre a Prosa')
    ok(go('503', U)[0] == mesa and go('404', U)[0] == mesa, 'página de erro do servidor não aparece no lugar da Mesa'); ok(go('off', U)[0] == mesa, 'e não fica guardada como se fosse a Mesa')
    r, t = go('slow', U); ok(r == mesa and 3 < t < 8, 'rede parada: abre a cópia em %.1f s' % t)
    ok(go('ok', U)[0] == mesa and go('ok', U + 'index.html')[0] == mesa, 'a internet voltou: abre normal')
    ok({m for m, _ in SEEN} == {'ok', 'off', '503', '404', 'slow'}, 'as falhas de rede chegaram mesmo ao servidor de teste')
    b.close()
