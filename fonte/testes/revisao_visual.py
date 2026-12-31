# Revisão visual: abre o app como num celular (412×915 e 320×640), passa pelas telas principais,
# salva fotos de cada uma e aponta problemas que os outros testes não veem: coisa que passa da tela, texto cortado,
# botão pequeno demais para o dedo e letra pequena demais.
#
# Uso:  python3 fonte/testes/revisao_visual.py [pasta_de_saida]
#   MESA_BACKUP=/caminho/backup.json  usa um backup de verdade (nunca coloque backups pessoais no repositório)
#   MESA_APP=...                       outro arquivo do app (padrão: fonte/saida/mesa_rp.html, a build de verdade)
# Sai com código 1 se achar algo grave (passa da tela, botão com menos de 36 px ou texto cortado).
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
OUT = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/revisao_visual').rstrip('/') + '/'
os.makedirs(OUT, exist_ok=True)
BK = os.environ.get('MESA_BACKUP')
URL = 'https://artifact.test/'

DET = r"""(label) => {
  const W = innerWidth, out = [];
  const inScroller = e => { for (let p = e.parentElement; p; p = p.parentElement) { const cs = getComputedStyle(p); if (/(auto|scroll)/.test(cs.overflowX) && p.scrollWidth > p.clientWidth + 2) return true; } return false; };
  const sh = document.querySelector('#sheet:not([hidden])'), io = document.querySelector('#io:not([hidden])');
  const root = io || sh || document.body;
  root.querySelectorAll('*').forEach(e => {
    if (!e.offsetParent && getComputedStyle(e).position !== 'fixed') return;
    if (e.closest('#gstage, #gshow')) return; /* cenário e avisos do Modo jogo são desenho, saem da tela de propósito */
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight) return;
    const cs = getComputedStyle(e); const txt = (e.innerText || e.value || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 45);
    if (r.right > W + 1 && !inScroller(e)) out.push(['GRAVE', 'passa da tela', txt || e.id || e.className]);
    if (e.children.length === 0 && txt && e.scrollWidth > e.clientWidth + 2 && cs.overflowX !== 'visible' && cs.textOverflow !== 'ellipsis' && !/(auto|scroll)/.test(cs.overflowX)) out.push(['GRAVE', 'texto cortado', txt]);
    const tap = e.matches('button, a[href], [role=tab], summary, select, input[type=checkbox], input[type=radio]');
    if (tap && r.height < 36 && !e.closest('.vw')) out.push(['GRAVE', 'botão pequeno ' + Math.round(r.height) + 'px', txt]);
    else if (tap && r.height < 42) out.push(['AVISO', 'botão justo ' + Math.round(r.height) + 'px', txt]);
    if (e.children.length === 0 && txt && parseFloat(cs.fontSize) < 12) out.push(['AVISO', 'letra ' + cs.fontSize, txt]);
  });
  const seen = new Set(); return out.filter(x => { const k = x.join('|'); if (seen.has(k)) return false; seen.add(k); return true; }).map(x => [label].concat(x));
}"""

def visible_scroller(pg):
    pg.evaluate("""() => { document.querySelectorAll('[data-rv]').forEach(e => e.removeAttribute('data-rv'));
      const els = [...document.querySelectorAll('*')].filter(e => { const s = getComputedStyle(e); return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 20 && e.offsetParent !== null && e.clientHeight > 250; });
      els.sort((a, b) => (b.clientHeight * b.clientWidth) - (a.clientHeight * a.clientWidth)); if (els[0]) els[0].setAttribute('data-rv', '1'); }""")
    return pg.query_selector('[data-rv]')

ISSUES = []
def check(pg, name, max_frames=6):
    """Fotografa a tela inteira rolando o conteúdo principal e roda o detector em cada pedaço."""
    sc = visible_scroller(pg); k = 0
    while True:
        pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}{name}_{k}.png')
        ISSUES.extend(pg.evaluate(DET, f'{name}#{k}'))
        k += 1
        if not sc or k >= max_frames: break
        done = pg.evaluate("e => { const before = e.scrollTop; e.scrollTop = before + e.clientHeight - 80; return e.scrollTop === before; }", sc)
        if done: break
    if sc: pg.evaluate("e => e.scrollTop = 0", sc)

with sync_playwright() as p:
    for theme, LARG in [('light', 412), ('dark', 320)]:  # o app é sempre escuro: 412 px num celular claro e 320 px num escuro
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': LARG, 'height': 915 if LARG == 412 else 640}, has_touch=True, is_mobile=True, color_scheme=theme)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1;"); pg.add_init_script(MOCK)
        pg.route(URL, lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=html)); pg.goto(URL); pg.wait_for_timeout(1200)
        t = theme[0]
        if theme == 'light': check(pg, 'l0_primeira_vez', 3)
        if BK:
            pg.set_input_files('#f-import', BK); pg.wait_for_timeout(2500)
            if pg.is_visible('#b-close'): pg.click('#b-close')
        pg.evaluate("document.querySelector('#b-home').click()"); pg.wait_for_timeout(1500)
        check(pg, t + '1_biblioteca', 8)
        cm = pg.query_selector('#lib [data-act=card-more]')
        if cm: cm.click(); pg.wait_for_timeout(300); check(pg, t + '1b_cartao_aberto', 1); pg.click('#cmenu [data-act=card-close]'); pg.click('#lib [data-act=lib-all]'); pg.wait_for_timeout(300); check(pg, t + '1c_selecao', 2); pg.click('#lib [data-act=lib-back]')
        # abre a história mais recente, ou começa uma com o primeiro personagem
        if pg.query_selector('#lib [data-act=resume]'): pg.click('#lib .mhero [data-act=resume]')
        else:
            pg.click('#lib [data-act=quick] >> nth=0'); pg.wait_for_timeout(1500)
        pg.wait_for_selector('#msgs .msg', timeout=15000); pg.wait_for_timeout(800)
        if pg.is_enabled('#in'):
            pg.fill('#in', '*Olho em volta.* "Tudo bem?"'); pg.click('#b-send'); pg.wait_for_timeout(3000)
        check(pg, t + '2_conversa', 1)
        more = pg.query_selector_all('#msgs .msg .acts .more')
        if more: more[-1].click(); pg.wait_for_timeout(300); check(pg, t + '2b_mensagem_mais', 1); more[-1].click()
        if pg.is_visible('#b-tools'): pg.click('#b-tools'); pg.wait_for_timeout(300); check(pg, t + '2c_barra_mais', 1); pg.click('#b-tools')
        for btn, name in [('#b-settings', '3_ajustes'), ('#b-memory', '4_memoria'), ('#b-stories', '5_historias')]:
            pg.evaluate('s => document.querySelector(s).click()', btn); pg.wait_for_timeout(700)  # Histórias sai do topo da conversa no celular
            if btn == '#b-settings':
                check(pg, t + name, 2)
                for d in pg.query_selector_all('#sh-settings details.grp'): d.evaluate('d => d.open = true')
                check(pg, t + name + '_abertos', 14)
            elif btn == '#b-memory':
                for tab in pg.query_selector_all('#mtabs button'):
                    tab.click(); pg.wait_for_timeout(300); check(pg, t + name + '_' + tab.get_attribute('data-tab'), 8)
            else: check(pg, t + name, 4)
            pg.click('#b-close'); pg.wait_for_timeout(300)
        # Modo jogo: fala, escolhas com missão, ferramentas, histórico, pausa e conquistas; e em telas pequenas
        pg.evaluate("g => { window.__game = g; }", {'lugar': 'Rua do mercado velho', 'tipo': 'bairro', 'dia': 3, 'hora': '19:12', 'clima': 'chuva', 'vinculo': {'confianca': 46, 'afeto': 63, 'tensao': 58, 'porque': 'x'}, 'calor': 3, 'nova_missao': 'Descobrir quem está no carro prata', 'escolhas': ['*Entro sem discutir e fecho o portão devagar.*', '"Entra você. Eu vou ver quem é esse carro."', '*Fico parado e pego o celular.* "Diz a placa. Vou anotar."']})
        if pg.is_visible('#b-game'):
            pg.click('#b-game'); pg.wait_for_timeout(800)
            pg.fill('#in', '*Olho em volta.* "Tudo bem?"'); pg.click('#b-send'); pg.wait_for_timeout(1500); check(pg, t + '6_jogo_fala', 1)
            k = 0
            while pg.is_visible('#g-next') and k < 30: pg.click('#g-next'); pg.wait_for_timeout(80); k += 1
            pg.wait_for_timeout(5000); check(pg, t + '6b_jogo_escolhas', 1)
            pg.click('.g-offer button >> nth=0'); pg.wait_for_timeout(400); check(pg, t + '6c_jogo_missao', 1)
            pg.click('#g-tools'); pg.wait_for_timeout(300); check(pg, t + '6d_jogo_ferramentas', 1); pg.click('#g-tools')
            pg.click('#g-log'); pg.wait_for_timeout(400); check(pg, t + '6e_jogo_historico', 1); pg.click('#g-log')
            for w, h in ([(360, 640), (412, 480)] if LARG == 412 else [(320, 400)]):
                pg.set_viewport_size({'width': w, 'height': h}); pg.wait_for_timeout(300); check(pg, f'{t}6f_jogo_{w}x{h}', 1)
            pg.set_viewport_size({'width': LARG, 'height': 915 if LARG == 412 else 640})
            pg.click('#g-pause'); pg.wait_for_timeout(400); check(pg, t + '7_pausa', 4)
            pg.click('.gmenu button:has-text("Conquistas")'); pg.wait_for_timeout(400); check(pg, t + '7b_conquistas', 3); pg.click('#b-close')
        if errs: ISSUES.append([theme, 'GRAVE', 'erro de script', '; '.join(errs)[:300]])
        b.close()

def uniq(xs):
    seen = {}
    for i in xs: seen.setdefault(tuple(i[1:]), []).append(i[0])
    return [list(k) + [', '.join(v[:3]) + (' +%d' % (len(v) - 3) if len(v) > 3 else '')] for k, v in seen.items()]
grave = uniq([i for i in ISSUES if i[1] == 'GRAVE']); aviso = uniq([i for i in ISSUES if i[1] == 'AVISO'])
with open(OUT + 'relatorio.txt', 'w', encoding='utf-8') as f:
    for i in grave + aviso: f.write(' | '.join(i) + '\n')
print(f'Fotos e relatório em {OUT}')
print(f'GRAVES: {len(grave)}  AVISOS: {len(aviso)}')
for i in grave[:60]: print('GRAVE', ' | '.join(i[1:-1]), '@', i[-1])
sys.exit(1 if grave else 0)
