#!/bin/sh
# Roda todos os testes que não precisam de servidor, numa build de teste (com um personagem fictício de id "tau").
# Ao final refaz a build de verdade, sem personagem embutido. Uso: sh fonte/testes/rodar_tudo.sh
cd "$(dirname "$0")/../.." || exit 1
R=$(pwd)
TEST_CHAR=$R/fonte/testes/fixtures/personagem_teste.json sh fonte/build.sh > /dev/null || exit 1
fail=0
echo "== nomes"; python3 fonte/nomes.py --test || fail=1
for t in test_pro test_pins test_chars test_srs test_misc test_batch2 test_places test_realism test_reimport test_ht test_rewind test_adult test_refs test_refs2 test_refs3 test_secrets test_lang test_eco test_sync test_popfit test_more test_ux; do
  echo "== $t"
  out=$(timeout 600 python3 fonte/testes/$t.py 2>&1); echo "$out" | grep -v "^PASS" | tail -12
  p=$(echo "$out" | grep -c "^PASS"); f=$(echo "$out" | grep -c "^FAIL \|Traceback\|FAILS: \[.\+\]")
  echo "$t: $p ok, $f falhas"; [ "$f" -gt 0 ] && fail=1
done
echo "== crawl (auditoria de botões)"
out=$(timeout 3600 python3 fonte/testes/crawl.py 2>&1); echo "$out" | grep "^ACHADO\|NÃO ENTROU\|Traceback" | head -20
n=$(echo "$out" | grep -c "^ACHADO\|Traceback"); echo "crawl: $n achados"; [ "$n" -gt 0 ] && fail=1
echo "== revisão visual (celular 412 px, claro e escuro)"
out=$(timeout 900 python3 fonte/testes/revisao_visual.py /tmp/mesa_revisao_visual 2>&1); echo "$out" | grep "^GRAVE\|GRAVES:\|Traceback" | head -20
echo "$out" | grep -q "GRAVES: 0" || fail=1
sh fonte/build.sh > /dev/null
[ "$fail" -eq 0 ] && echo "TUDO OK" || echo "HÁ FALHAS"
exit $fail
