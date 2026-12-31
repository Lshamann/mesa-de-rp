# Achados da Diabete Full Stack (31/12/2026). Cada caso repete três vezes, com a interface de verdade.
# Uso: test_full.py [caso...]
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'mock_claude.py'), encoding='utf-8').read())
API = open(os.environ.get('MESA_API') or os.path.join(HERE, '..', 'saida', 'Mesa_de_RP_API.html'), encoding='utf-8').read()
U1, U2 = 'https://artifact.test/', 'https://mesa.test/app.html'; CASOS = []
def caso(f): CASOS.append(f); return f
def ficha(id, nome, idade): return {"id": id, "name": nome, "role": "char", "description": f"{nome} tem {idade} anos e trabalha no porto.", "openings": [{"id": "o", "label": "Cais", "text": f"*{nome} espera no cais.*"}], "updated": 5}
NARA, IVO = ficha('nara', 'Nara', 34), ficha('ivo', 'Ivo', 50)
def hist(id, n=5, ch=NARA, longo=0, **k):
    ms = []
    for i in range(n):
        t = f"Fala {i} de {id}." + " texto longo" * longo
        ms.append({"id": f"{id}m{i}", "role": "user" if i % 2 else "assistant", "text": t, **({} if i % 2 else {"alts": [t], "ai": 0, "lore": []})})
    return {"id": id, "charId": ch["id"], "charName": ch["name"], "title": "História " + id, "created": 1, "updated": 1000, "setup": {"name": "Teo", "pro": "ele", "look": "", "bio": "Teo tem 30 anos.", "extra": ""}, "messages": ms, "memory": "", "notes": "", "archived": 0, "archiveChunks": 0, **k}
def abre(*hs, api=False, extra='', w=412):
    pg = B.new_context(viewport={'width': w, 'height': 900}).new_page(); pg.erros = []; pg.on('pageerror', lambda e: pg.erros.append(str(e)))
    pg.route('**/*', lambda r: r.fulfill(status=200, content_type='text/html; charset=utf-8', body=API if api else html) if r.request.url.split('#')[0] in (U1, U2) else r.abort())
    pg.add_init_script("window.__MESA_TEST = 1; window.__MESA_REAL_UI = 1; localStorage.setItem('rp.ginv', '1');")
    if not api: pg.add_init_script(MOCK)
    if extra: pg.add_init_script(extra)
    pg.goto(U2 if api else U1); pg.wait_for_function("() => window.__mesa && window.__mesa.S.store && window.__mesa.S.view === 'library'"); pg.wait_for_timeout(300)
    pg.evaluate("o => window.__mesa.importAllObj(o, {quiet: true})", {"format": "mesa-rp-all-v1", "exported": 1, "chars": [NARA, IVO], "stories": [{"story": h, "archive": []} for h in hs]}); return pg
def ev(pg, js): return pg.evaluate("async () => { const M = window.__mesa, S = M.S; " + js + " }")
def vai(pg, id): pg.evaluate("id => window.__mesa.loadStory(id)", id); pg.wait_for_timeout(300)
def livre(pg): pg.wait_for_function("() => !window.__mesa.S.busy"); pg.wait_for_timeout(200)
# troca a resposta da IA quando o pedido contém um texto: {trecho: [resposta, demora em ms]}
def ia(pg, regras): pg.evaluate("r => { const o = window.__mesa.S.sample; window.__mesa.S.sample = async (i, p) => { const t = typeof i === 'string' ? i : ''; for (const [k, [v, ms]] of Object.entries(r)) if (t.includes(k)) { await new Promise(f => setTimeout(f, ms)); return {text: typeof v === 'string' ? v : JSON.stringify(v), truncated: false}; } return o(i, p); }; }", regras)

# ---- memória aberta enquanto o resumo automático chega
def _memoria(digita, botao):
    pg = abre(hist('a', 41, longo=140, memory='- Memória velha.')); vai(pg, 'a'); ia(pg, {'mantém a memória': ['- Memória NOVA do resumo.', 2500]})
    pg.fill('#in', 'oi'); pg.click('#b-send'); pg.wait_for_timeout(300); pg.click('#b-memory')
    if digita: pg.click('#mem'); pg.keyboard.press('Control+End'); pg.keyboard.type(digita)
    livre(pg); assert ev(pg, "return S.story.archived") > 0; pg.click(botao); pg.wait_for_timeout(150); return ev(pg, "return S.story.memory")
@caso
def memoria_so_salvar(): return _memoria('', '#b-mem-save') == '- Memória NOVA do resumo.'
@caso
def memoria_nota_no_fim(): return _memoria(' Ela perdeu a chave.', '#b-close') == '- Memória NOVA do resumo.\n- Ela perdeu a chave.'
@caso
def memoria_linha_nova(): return _memoria('\n- Teo sabe nadar.', '#b-mem-save') == '- Memória NOVA do resumo.\n- Teo sabe nadar.'
@caso
def memoria_sem_resumo_no_meio():
    pg = abre(hist('a', memory='- Um.\n- Dois.')); vai(pg, 'a'); pg.click('#b-memory'); pg.fill('#mem', '- Dois mudou.'); pg.click('#b-mem-save'); a = ev(pg, "return S.story.memory"); pg.click('#b-mem-prev')
    return a == '- Dois mudou.' and ev(pg, "return S.story.memory") == '- Um.\n- Dois.' and pg.input_value('#mem') == '- Um.\n- Dois.'

# ---- a IA do editor e a imagem anexada ficam com o dono certo
GERADA = {"name": "GERADA", "role": "char", "tagline": "t", "description": "Ficha de outra pessoa", "personality": "p", "scenario": "c", "rules": "r", "openings": [{"label": "x", "text": "y"}], "lore": [], "persona": {"name": "Z"}}
def _editor(regras, abre_ia):
    pg = abre(); ia(pg, regras); ev(pg, "M.openEditor(null)"); abre_ia(pg); pg.wait_for_timeout(100); pg.click('#e-cancel')
    if pg.is_visible('#io'): pg.click('#io button:has-text("Descartar")')
    ev(pg, "M.openEditor(S.chars.get('ivo'))"); return pg
@caso
def dono_ficha_da_ia():
    pg = _editor({'designer de personagens': [GERADA, 1600]}, lambda pg: (pg.fill('#e-idea', 'uma pirata'), pg.click('[data-ai=full]')))
    livre_ja = pg.is_enabled('[data-ai=full]'); st1 = pg.is_visible('#ai-status'); pg.wait_for_timeout(2300)
    return livre_ja and not st1 and pg.input_value('#e-name') == 'Ivo' and not pg.is_visible('#ai-status') and pg.erros == []
@caso
def dono_segundo_pedido():
    pg = _editor({'designer de personagens': [GERADA, 1200]}, lambda pg: (pg.fill('#e-idea', 'uma pirata'), pg.click('[data-ai=full]')))
    pg.wait_for_timeout(300); pg.fill('#e-idea', 'mais velho'); pg.click('[data-ai=full]'); pg.wait_for_timeout(700); a = pg.input_value('#e-name'); pg.wait_for_timeout(1200)
    return a == 'Ivo' and pg.input_value('#e-name') == 'GERADA'
@caso
def dono_perguntas():
    pg = _editor({'Faça de 2 a 3 perguntas': [[{"q": "Pergunta da pirata?", "opcoes": ["a", "b"]}], 1000]}, lambda pg: (pg.fill('#e-idea', 'uma pirata'), pg.click('[data-act=ai-ask]')))
    pg.wait_for_timeout(1500); return 'pirata' not in pg.inner_text('#ed-body').lower() and pg.erros == []
@caso
def dono_imagem():
    pg = abre(hist('a'), hist('b', ch=IVO)); vai(pg, 'a'); ev(pg, "S.imgOK = true"); pg.set_input_files('#f-scene', D + 'pro_copy.png'); pg.wait_for_selector('#att img'); vai(pg, 'b'); v = pg.is_visible('#att')
    pg.fill('#in', 'Oi'); pg.click('#b-send'); livre(pg); m = ev(pg, "return !!S.story.messages.at(-2).imgId"); vai(pg, 'a'); w = pg.is_visible('#att'); pg.click('#b-send'); livre(pg); n = ev(pg, "return !!S.story.messages.at(-2).imgId"); vai(pg, 'b'); vai(pg, 'a')
    return not v and not m and w and n and not pg.is_visible('#att')

# ---- fichas de pessoas: cada um com a sua
def _fichas(*nomes):
    pg = abre(hist('a')); vai(pg, 'a')
    for i, n in enumerate(nomes): pg.evaluate("n => { const S = window.__mesa.S; window.__mesa.applyKeeperJSON(S.story, {estado: {lugar: 'Cais'}, npcs: [{nome: n[0], sabe: n[1]}]}); }", [n, f"segredo {i}"])
    return ev(pg, "return S.story.npcs.map(p => p.name + '=' + p.sabe)")
@caso
def pessoas_tratamento(): return _fichas('Dona Rosa', 'Dona Marta', 'Sargento Lima', 'Sargento Rocha', 'Tia Cida', 'Seu Zé') == ['Dona Rosa=segredo 0', 'Dona Marta=segredo 1', 'Sargento Lima=segredo 2', 'Sargento Rocha=segredo 3', 'Tia Cida=segredo 4', 'Seu Zé=segredo 5']
@caso
def pessoas_sobrenome(): return _fichas('João Silva', 'João Pedro') == ['João Silva=segredo 0', 'João Pedro=segredo 1']
@caso
def pessoas_mesma(): return _fichas('Rosa', 'Dona Rosa', 'Dona Rosa Lima', 'ROSA') == ['Dona Rosa Lima=segredo 3'] and _fichas('Dr. Bruno', 'Doutor Bruno Reis') == ['Doutor Bruno Reis=segredo 1'] and _fichas('Delegado', 'Delegado Ramos') == ['Delegado Ramos=segredo 1']
@caso
def pessoas_duvida(): return _fichas('João Silva', 'João Pedro', 'João') == ['João Silva=segredo 0', 'João Pedro=segredo 1', 'João=segredo 2'] and _fichas('Sargento Lima', 'Dona Lima') == ['Sargento Lima=segredo 0', 'Dona Lima=segredo 1']
@caso
def pessoas_no_prompt():
    pg = abre(hist('a', npcs=[{"id": "p1", "name": "Dona Rosa", "sabe": "sabe do mapa"}, {"id": "p2", "name": "Dona Marta", "sabe": "sabe da chave"}])); vai(pg, 'a'); t = ev(pg, "S.story.messages.at(-1).text = 'Dona Rosa acena.'; return JSON.stringify(M.buildTurns(S.story, S.char, S.story.messages.length).turns)")
    return 'sabe do mapa' in t and 'sabe da chave' not in t and 'Outras pessoas já conhecidas: Dona Marta' in t

# ---- história sem dados sai da lista também na nuvem
NUVEM = "(window.__db.get('data/users/u1/app').stories.map(s => s.id))"
def _tira():
    pg = abre(hist('a'), hist('b')); pg.evaluate("window.__db.delete('data/users/u1/app/stories/a')"); vai(pg, 'a'); pg.click('#io button:has-text("Tirar da lista")'); pg.wait_for_timeout(200); return pg
@caso
def lista_tira():
    pg = _tira(); a = pg.evaluate(NUVEM); vai(pg, 'b'); pg.fill('#in', 'oi'); pg.click('#b-send'); livre(pg); pg.wait_for_timeout(600)
    return a == ['b'] and pg.evaluate(NUVEM) == ['b'] and ev(pg, "return S.index.stories.map(s => s.id)") == ['b']
@caso
def lista_volta_se_mais_nova():
    pg = _tira(); pg.evaluate("() => { const x = window.__db.get('data/users/u1/app'); x.stories.push({id: 'a', title: 'A', updated: 5000, count: 1, chunks: 0, charId: 'nara', charName: 'Nara'}); }"); vai(pg, 'b'); pg.fill('#in', 'oi'); pg.click('#b-send'); livre(pg); pg.wait_for_timeout(600)
    return sorted(pg.evaluate(NUVEM)) == ['a', 'b']
@caso
def lista_backup_traz():
    pg = _tira(); pg.evaluate("o => window.__mesa.importAllObj(o)", {"format": "mesa-rp-all-v1", "stories": [{"story": hist('a'), "archive": []}]}); return sorted(pg.evaluate(NUVEM)) == ['a', 'b']
@caso
def lista_no_site_nao_marca():
    pg = abre(hist('a'), hist('b'), api=True); pg.evaluate("localStorage.removeItem('rp.story.a')"); vai(pg, 'a'); pg.click('#io button:has-text("Tirar da lista")'); pg.wait_for_timeout(200)
    return ev(pg, "return [S.index.stories.map(s => s.id), (S.index.gone || []).length]") == [['b'], 0]

# ---- bloqueio: link, download e arquivo dão um prazo, não uma saída livre
def _bloqueio(como, fora, grace=0):
    pg = abre(hist('a'), api=True, extra="(() => { let v = 'visible', d = 0; const n = Date.now; Date.now = () => n() + d; Object.defineProperty(document, 'visibilityState', {get: () => v}); Object.defineProperty(document, 'hidden', {get: () => v === 'hidden'}); window.__sai = () => { v = 'hidden'; document.dispatchEvent(new Event('visibilitychange')); }; window.__volta = s => { d += s * 1000; v = 'visible'; window.dispatchEvent(new Event('focus')); document.dispatchEvent(new Event('visibilitychange')); }; })();")
    pg.evaluate("g => localStorage.setItem('rp.lock', JSON.stringify({user: 'teo', mode: 'leave', grace: g, idle: 0, salt: 'AA==', iter: 1, hash: 'x'}))", grace)
    if como == 'link': pg.evaluate("() => { const a = document.createElement('a'); a.target = '_blank'; a.href = '#x'; a.addEventListener('click', e => e.preventDefault()); document.body.append(a); a.click(); a.remove(); }")
    if como == 'arquivo':
        with pg.expect_file_chooser(): pg.click('#lib [data-act=import]')
    if como == 'download': pg.evaluate("document.querySelector('#b-stories').click()"); pg.evaluate("document.querySelector('#b-all-json').closest('details') && (document.querySelector('#b-all-json').closest('details').open = true)"); pg.click('#b-all-json'); pg.wait_for_timeout(500)
    pg.evaluate("window.__sai()"); veu = pg.evaluate("/locked|veil/.test(document.documentElement.className)"); pg.evaluate("s => window.__volta(s)", fora)
    return [veu, pg.is_visible('#lock'), pg.evaluate("document.documentElement.classList.contains('veil')")]
@caso
def bloqueio_8_horas(): return all(_bloqueio(c, 8 * 3600) == [True, True, False] for c in ('link', 'arquivo', 'download', ''))
@caso
def bloqueio_volta_logo(): return _bloqueio('link', 60) == [True, False, False] and _bloqueio('arquivo', 60) == [True, False, False] and _bloqueio('download', 10) == [True, False, False]
@caso
def bloqueio_carencia(): return _bloqueio('', 30, 60) == [True, False, False] and _bloqueio('', 90, 60) == [True, True, False] and _bloqueio('download', 40, 300) == [True, False, False] and _bloqueio('', 5) == [True, True, False]

# ---- Apagar resposta devolve a mensagem inteira
def _manda(pg, t=''):
    if t: pg.fill('#in', t)
    pg.click('#b-send'); livre(pg)
def _apaga(pg): pg.click('#msgs .msg:last-of-type [data-act=more]'); pg.click('#msgs [data-act=undo]'); pg.wait_for_timeout(300)
ULT = "const m = S.story.messages.at(-2); return [m.text, !!m.imgId, !!m.secret, m.dir || '']"
@caso
def devolve_tudo():
    pg = abre(hist('a')); vai(pg, 'a'); ev(pg, "S.imgOK = true"); pg.set_input_files('#f-scene', D + 'pro_copy.png'); pg.wait_for_selector('#att img')
    pg.click('#b-dir') if pg.is_visible('#b-dir') else (pg.click('#b-tools'), pg.click('#b-dir')); pg.fill('#dir-in', 'Mais tensão'); pg.click('[data-dgo=next]'); pg.click('#b-tools'); pg.click('#b-secret')
    _manda(pg, 'Escondo a chave.'); a = ev(pg, ULT); _apaga(pg); v = [pg.is_visible(x) for x in ('#att', '#secpill', '#dirpill')]; _manda(pg)
    return a == ['Escondo a chave.', True, True, 'Mais tensão'] and v == [True] * 3 and ev(pg, ULT) == a
@caso
def devolve_so_imagem():
    pg = abre(hist('a')); vai(pg, 'a'); ev(pg, "S.imgOK = true"); pg.set_input_files('#f-scene', D + 'pro_copy.png'); pg.wait_for_selector('#att img'); _manda(pg); _apaga(pg); t = pg.input_value('#in'); _manda(pg)
    return t == '' and ev(pg, ULT)[:2] == ['[imagem]', True]
@caso
def devolve_sem_apagar_o_digitado():
    pg = abre(hist('a')); vai(pg, 'a'); _manda(pg, 'Abro a porta.'); pg.fill('#in', 'E corro.'); _apaga(pg); a = pg.input_value('#in'); vai(pg, 'a'); return a == 'Abro a porta.\nE corro.' == pg.input_value('#in')

# ---- Voltar até aqui também devolve a mensagem inteira, sem apagar o digitado; desfazer a volta traz a caixa como estava
@caso
def volta_no_tempo_devolve_tudo():
    pg = abre(hist('a')); vai(pg, 'a'); ev(pg, "S.imgOK = true"); pg.set_input_files('#f-scene', D + 'pro_copy.png'); pg.wait_for_selector('#att img')
    pg.click('#b-tools'); pg.click('#b-secret'); _manda(pg, 'Escondo a chave.'); _manda(pg, 'Outra coisa.'); pg.fill('#in', 'TEXTO MEU')
    n = ev(pg, "const l = S.story.messages; await M.rewindTo(l.at(-3).id); return S.story.messages.length"); pg.wait_for_timeout(900)
    v = [pg.is_visible(x) for x in ('#att', '#secpill')]; t = pg.input_value('#in'); pg.click('[data-act=rewind-undo]'); pg.wait_for_timeout(500)
    return [n, t, v, pg.input_value('#in')] if not (t == 'Escondo a chave.\nTEXTO MEU' and v == [True, True] and pg.input_value('#in') == 'TEXTO MEU') else True

# ---- um rascunho por história
@caso
def rascunho_por_historia():
    pg = abre(hist('a'), hist('b', ch=IVO)); vai(pg, 'a'); pg.fill('#in', 'Comecei em A'); vai(pg, 'b'); x = pg.input_value('#in'); _manda(pg, 'Oi Ivo'); pg.fill('#in', 'E em B'); vai(pg, 'a'); a = pg.input_value('#in'); vai(pg, 'b')
    return x == '' and a == 'Comecei em A' and pg.input_value('#in') == 'E em B'
@caso
def rascunho_enviado_some():
    pg = abre(hist('a')); vai(pg, 'a'); pg.fill('#in', 'Oi'); pg.wait_for_timeout(600); _manda(pg); vai(pg, 'a'); return pg.input_value('#in') == '' and pg.evaluate("localStorage.getItem('rp.draft')") is None
@caso
def rascunho_antigo_vale():
    pg = abre(hist('a')); pg.evaluate("localStorage.setItem('rp.draft', JSON.stringify({id: 'a', t: 'Do formato velho'}))"); vai(pg, 'a'); return pg.input_value('#in') == 'Do formato velho'
@caso
def rascunho_fica_com_continuar():
    pg = abre(hist('a')); vai(pg, 'a'); pg.fill('#in', 'Ainda pensando'); pg.wait_for_timeout(600); pg.click('#b-cont'); livre(pg); return pg.input_value('#in') == 'Ainda pensando' and 'Ainda pensando' in (pg.evaluate("localStorage.getItem('rp.draft')") or '')

# ---- edição de mensagem não salva
def _edita(pg, mid, t):
    if not pg.is_visible(f'#msgs [data-mid={mid}] [data-act=edit]'): pg.click(f'#msgs [data-mid={mid}] [data-act=more]')
    pg.click(f'#msgs [data-mid={mid}] [data-act=edit]')
    if t is not None: pg.fill('#editor', t)
@caso
def edicao_marcar_outra():
    pg = abre(hist('a', 9)); vai(pg, 'a'); _edita(pg, 'am8', 'Edição longa.'); pg.click('#msgs [data-mid=am4] [data-act=more]'); pg.click('#msgs [data-mid=am4] [data-act=star]'); a = pg.input_value('#editor'); pg.click('#msgs [data-act=save-edit]'); pg.wait_for_timeout(200)
    return a == 'Edição longa.' and ev(pg, "return S.story.messages[8].text") == 'Edição longa.' and pg.evaluate("localStorage.getItem('rp.draft')") is None
@caso
def edicao_sair_e_voltar():
    pg = abre(hist('a', 9), hist('b')); vai(pg, 'a'); _edita(pg, 'am6', 'Não salvei.'); pg.click('#b-home'); pg.wait_for_timeout(200); vai(pg, 'b'); s1 = pg.is_visible('#editor'); vai(pg, 'a'); a = pg.input_value('#editor') if pg.is_visible('#editor') else ''
    pg.click('#msgs [data-act=cancel-edit]'); vai(pg, 'a'); return not s1 and a == 'Não salvei.' and not pg.is_visible('#editor') and ev(pg, "return S.story.messages[6].text") == 'Fala 6 de a.'
@caso
def edicao_duas():
    pg = abre(hist('a', 9)); vai(pg, 'a'); _edita(pg, 'am6', 'Um.'); _edita(pg, 'am8', 'Dois.'); pg.click('#msgs [data-act=save-edit]'); pg.wait_for_timeout(200); _edita(pg, 'am6', None); return pg.input_value('#editor') == 'Um.'
@caso
def edicao_com_resumo():
    pg = abre(hist('a', 41, longo=60)); vai(pg, 'a'); ia(pg, {'mantém a memória': ['- Resumo do que houve antes.', 50]}); _edita(pg, 'am38', 'Edição durante o resumo.'); ev(pg, "await M.compact(true); M.renderLog()")
    pg.click('#msgs [data-act=save-edit]'); pg.wait_for_timeout(200); return ev(pg, "return [S.story.archived > 0, S.story.messages.filter(m => m.text === 'Edição durante o resumo.').map(m => m.id)]") == [True, ['am38']]
@caso
def edicao_fechar_o_app():
    pg = abre(hist('a', 9), api=True); vai(pg, 'a'); pg.wait_for_timeout(600); _edita(pg, 'am5', 'Fechei no meio.'); pg.reload(); pg.wait_for_timeout(600); vai(pg, 'a'); return pg.is_visible('#editor') and pg.input_value('#editor') == 'Fechei no meio.' and pg.erros == []

# ---- mensagem com imagem na nuvem lenta
LENTA = "(() => { const u = window.claude.use; window.claude.use = async n => { const r = await u(n); if (n !== 'db') return r; const w = d => ({...d, set: async v => { if (d.path.includes('/imgs/')) { await new Promise(f => setTimeout(f, 600)); if (window.__cai) throw {code: 'net'}; } return d.set(v); }, collection: c => { const x = d.collection(c); return {doc: i => w(x.doc(i))}; }}); return {...r, doc: p => w(r.doc(p))}; }; })();"
def _img_lenta(t=''):
    pg = abre(hist('a'), hist('b', ch=IVO), extra=LENTA); vai(pg, 'a'); ev(pg, "S.imgOK = true"); pg.set_input_files('#f-scene', D + 'pro_copy.png'); pg.wait_for_selector('#att img'); pg.fill('#in', t); return pg
@caso
def imagem_toque_duplo():
    pg = _img_lenta('Olha isto'); pg.evaluate("() => { const b = document.querySelector('#b-send'); b.click(); setTimeout(() => b.click(), 120); setTimeout(() => b.click(), 300); }"); pg.wait_for_timeout(2600); livre(pg)
    return ev(pg, "return S.story.messages.slice(5).map(m => m.role + (m.imgId ? ' img' : ''))") == ['user img', 'assistant'] and not pg.is_visible('#att') and pg.input_value('#in') == ''
@caso
def imagem_na_historia_certa():
    pg = _img_lenta('Olha isto'); pg.click('#b-send'); pg.wait_for_timeout(100); vai(pg, 'b'); pg.wait_for_timeout(1500); livre(pg)
    return ev(pg, "return [S.story.id, S.story.messages.length, (await S.store.getStory('b')).messages.length]") == ['a', 7, 5]
@caso
def imagem_que_nao_salvou():
    pg = _img_lenta(); pg.evaluate("window.__cai = true"); pg.click('#b-send'); pg.wait_for_function("() => window.__mesa.S.busy"); livre(pg); a = ev(pg, "return S.story.messages.length"); v = pg.is_visible('#att'); pg.evaluate("window.__cai = false"); pg.click('#b-send'); pg.wait_for_timeout(1500); livre(pg)
    return a == 5 and v and ev(pg, "return !!S.story.messages.at(-2).imgId")

# ---- (novos casos entram acima desta linha)
if __name__ == '__main__':
    with sync_playwright() as p:
        B = p.chromium.launch(); ruim = 0
        for f in CASOS:
            if sys.argv[1:] and not any(f.__name__.startswith(a) for a in sys.argv[1:]): continue
            r = []
            for _ in range(3):
                try: r.append(f())
                except Exception as e: r.append(str(e).split('\n')[0][:160])
            c = all(x is True for x in r); ruim += not c; print(('PASS ' if c else 'FAIL ') + f.__name__ + ('' if c else ' ' + str(r)), flush=True)
        B.close(); sys.exit(1 if ruim else 0)
