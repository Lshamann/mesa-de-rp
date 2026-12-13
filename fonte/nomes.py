#!/usr/bin/env python3
"""Sumário de nomes do Mesa de RP: classes CSS, ids, funções e variáveis de topo, chaves guardadas.

Uso:
  python3 fonte/nomes.py                 gera fonte/NOMES.md (sumário para consultar antes de criar algo)
  python3 fonte/nomes.py --check nome    diz se o nome já existe e onde (classe, id, função, chave)
  python3 fonte/nomes.py --test          falha se houver id repetido no HTML ou nome de topo repetido no JS

Por quê: em 13/12/2026 a barrinha do Vínculo usava a classe "bar", que já era a barra do topo,
e a caixa do Perguntar usava "qa", que já era do ajudante de criar personagem. Consulte antes de nomear.
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'mesa.template.html')
OUT = os.path.join(HERE, 'NOMES.md')

src = open(SRC, encoding='utf-8').read()
lines = src.split('\n')
def lineno(pos): return src.count('\n', 0, pos) + 1

# ---- CSS: classes e ids definidos em <style>
css_cls = collections.defaultdict(list); css_ids = collections.defaultdict(list)
for m in re.finditer(r'<style[^>]*>(.*?)</style>', src, re.S):
    base = m.start(1); css = m.group(1)
    for r in re.finditer(r'([^{}@]+)\{', css):
        sel = r.group(1)
        if ':' in sel.split(',')[0][:1]: continue
        ln = lineno(base + r.start(1) + (len(sel) - len(sel.lstrip())))
        for c in set(re.findall(r'(?<![\d-])\.([a-zA-Z][\w-]*)', sel)):
            if not re.match(r'^\d', c): css_cls[c].append(ln)
        for i in set(re.findall(r'#([a-zA-Z][\w-]*)', sel)):
            css_ids[i].append(ln)

# ---- JS: o script principal
js_m = max(re.finditer(r'<script>(.*?)</script>', src, re.S), key=lambda m: len(m.group(1)))
js, jbase = js_m.group(1), js_m.start(1)
top = collections.defaultdict(list)
for r in re.finditer(r'^(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)\s*\(', js, re.M):
    top[r.group(1)].append(lineno(jbase + r.start()))
for r in re.finditer(r'^(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=', js, re.M):
    top[r.group(1)].append(lineno(jbase + r.start()))
for r in re.finditer(r'^(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=[^;\n]*?,\s*([A-Za-z_$][\w$]*)\s*=', js, re.M):
    pass  # declarações múltiplas na mesma linha: a primeira já entra acima

# classes usadas no JS
js_cls = collections.defaultdict(list)
for r in re.finditer(r'\bel\(\s*"[a-z0-9]+"\s*,\s*"([^"]+)"', js):
    for c in r.group(1).split(): js_cls[c].append(lineno(jbase + r.start()))
for r in re.finditer(r'\.className\s*=\s*"([^"]+)"|classList\.(?:add|toggle|remove)\(\s*"([^"]+)"', js):
    for c in (r.group(1) or r.group(2)).split(): js_cls[c].append(lineno(jbase + r.start()))
for r in re.finditer(r'class="([^"$]+)"', src):
    for c in r.group(1).split(): js_cls[c].append(lineno(r.start()))

# ids: no HTML fixo e criados no JS
html_ids = collections.defaultdict(list)
body = src[:jbase]
for r in re.finditer(r'\bid="([^"]+)"', body):
    html_ids[r.group(1)].append(lineno(r.start()))
js_ids = collections.defaultdict(list)
for r in re.finditer(r'\.id\s*=\s*"([^"]+)"|id=\\?"([a-zA-Z][\w-]+)\\?"', js):
    v = r.group(1) or r.group(2); js_ids[v].append(lineno(jbase + r.start()))

# chaves guardadas e preferências
ls_keys = sorted(set(re.findall(r'LS\.(?:get|set|del)\(\s*"([^"]+)"', js)) | set(re.findall(r'"(rp\.[\w.-]+)"', js)))
pm = re.search(r'const PREF_DEF\s*=\s*\{(.*?)\};', js, re.S) or re.search(r'prefs = Object\.assign\(\{(.*?)\}', js, re.S)
prefs = sorted(set(re.findall(r'(\w+)\s*:', pm.group(1)))) if pm else []
acts = collections.Counter(re.findall(r'dataset\.(?:act|mx|px|sy|dgo|tw|lg|qt|dp|pick)\s*=\s*"([^"]+)"', js) + re.findall(r'data-(?:act|mx|px|sy)="([^"]+)"', src))

def check(name):
    found = []
    if name in css_cls: found.append(f'classe CSS .{name} (linhas {", ".join(map(str, css_cls[name][:8]))})')
    if name in js_cls and name not in css_cls: found.append(f'classe usada no JS sem CSS próprio (linhas {", ".join(map(str, js_cls[name][:8]))})')
    if name in css_ids or name in html_ids or name in js_ids: found.append(f'id #{name} (linhas {", ".join(map(str, (html_ids.get(name, []) + js_ids.get(name, []) + css_ids.get(name, []))[:8]))})')
    if name in top: found.append(f'nome de topo no JS (linhas {", ".join(map(str, top[name]))})')
    if name in ls_keys: found.append('chave guardada no aparelho')
    if name in prefs: found.append('chave de prefs')
    if name in acts: found.append(f'ação data-* ({acts[name]}x)')
    return found

if len(sys.argv) > 2 and sys.argv[1] == '--check':
    bad = 0
    for n in sys.argv[2:]:
        f = check(n.lstrip('.#'))
        print(('JÁ EXISTE  ' if f else 'livre      ') + n + ('' if not f else '\n  - ' + '\n  - '.join(f)))
        bad |= bool(f)
    sys.exit(1 if bad else 0)

problems = []
for k, v in top.items():
    if len(v) > 1: problems.append(f'nome de topo repetido no JS: {k} (linhas {v})')
for k, v in html_ids.items():
    if len(v) > 1: problems.append(f'id repetido no HTML: {k} (linhas {v})')
# a mesma classe com CSS em blocos distantes: costuma ser reuso por engano (o tema Noite redefine de propósito, por isso só avisa)
far = []
for k, v in sorted(css_cls.items()):
    vs = sorted(set(v))
    if len(vs) > 1 and vs[-1] - vs[0] > 120: far.append((k, vs))

if len(sys.argv) > 1 and sys.argv[1] == '--test':
    for p in problems: print('FAIL ' + p)
    print('PASS nomes: sem ids nem nomes de topo repetidos' if not problems else '')
    sys.exit(1 if problems else 0)

md = ['# Nomes do Mesa de RP', '',
      'Sumário gerado por `python3 fonte/nomes.py` a partir de `fonte/mesa.template.html`. Antes de criar classe, id, função, chave ou ação nova, rode `python3 fonte/nomes.py --check nome` (ou procure aqui) para não reaproveitar um nome que já é de outra coisa.', '',
      f'Totais: {len(css_cls)} classes CSS, {len(set(html_ids) | set(js_ids))} ids, {len(top)} nomes de topo no JS, {len(ls_keys)} chaves guardadas, {len(acts)} ações.', '']
if problems: md += ['## ⚠️ Problemas', ''] + ['- ' + p for p in problems] + ['']
md += ['## Classes CSS com regras em lugares distantes', '', 'Pode ser o tema Noite redefinindo de propósito, ou dois componentes usando o mesmo nome por engano. Confira antes de mexer.', '']
md += [f'- `.{k}`: linhas {", ".join(map(str, v[:10]))}' for k, v in far] + ['']
md += ['## Classes CSS', '', ' · '.join(f'`.{k}`' for k in sorted(css_cls)), '']
only_js = sorted(set(js_cls) - set(css_cls))
md += ['## Classes usadas só no JS (sem CSS próprio)', '', ' · '.join(f'`{k}`' for k in only_js), '']
md += ['## Ids', '', ' · '.join(f'`#{k}`' for k in sorted(set(html_ids) | set(js_ids))), '']
md += ['## Funções e variáveis de topo no JS', '', ' · '.join(f'`{k}`' for k in sorted(top, key=str.lower)), '']
md += ['## Ações (data-act, data-mx, data-px, data-sy…)', '', ' · '.join(f'`{k}`' for k in sorted(acts)), '']
md += ['## Chaves guardadas no aparelho', '', ' · '.join(f'`{k}`' for k in ls_keys), '']
if prefs: md += ['## Preferências (prefs)', '', ' · '.join(f'`{k}`' for k in prefs), '']
open(OUT, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(f'NOMES.md: {len(css_cls)} classes, {len(top)} nomes de topo, {len(problems)} problemas, {len(far)} avisos')
