# Lista de checagem antes de entregar

Criada em 22/12/2026, depois que o Kelvin apontou que as entregas não tinham conferência de qualidade, só de funcionamento.
Cada item é sim ou não. Se algum for "não", conserta antes de entregar, ou avisa o que ficou de fora e por quê.

## Mudança no app

**Funciona**
- [ ] Teste novo (ou atualizado) cobre o que mudou, usando a interface de verdade (`window.__MESA_REAL_UI = 1`) quando a mudança é visual.
- [ ] `sh fonte/testes/rodar_tudo.sh` terminou com TUDO OK (nada de rodar `build.sh` enquanto a suíte roda).
- [ ] `python3 fonte/nomes.py --check nome` antes de criar id, função ou classe nova.

**Cabe e se lê no celular**
- [ ] `python3 fonte/testes/revisao_visual.py /pasta` com 0 GRAVES (passa da tela, texto cortado, botão com menos de 30 px).
- [ ] Olhei as fotos das telas que mudaram, no claro e no escuro, a 412 px de largura. Nada encavalado, nada sumindo.
- [ ] Botão novo tem pelo menos 36 px de altura e texto que diz o que faz.

**Não pesa no uso**
- [ ] A função nova ficou no lugar certo: o que se usa toda hora fica à vista; o resto fica no ⋯, no ＋ ou numa seção dos Ajustes.
- [ ] Dá para desligar, se ela gasta consulta extra ou muda o que o narrador escreve.
- [ ] Diz quantas consultas extras gasta, e respeita o modo econômico.
- [ ] Textos que citam onde as coisas ficam ("em Memória → …") ainda apontam para o lugar certo.

**Entrega**
- [ ] Novidades (`NEWS`) e `APP_V` atualizados.
- [ ] Build de verdade sem o personagem de teste (`grep -c "Tau (teste)" index.html` = 0).
- [ ] Commit, push, artifact e documento do projeto atualizados.
- [ ] O Satanás (`.claude/agents/satanas.md`) revisou, e o que ele mandou consertar foi consertado ou o Kelvin decidiu deixar.

## Ficha de personagem

- [ ] Idades e datas batem (nascimento, idade hoje, quantos anos tinha em cada acontecimento).
- [ ] Nomes não se repetem entre personagens da mesma ficha, e ninguém sobrou da versão antiga.
- [ ] Nada fixa quem é o {{user}} além do que o jogador pediu (sem persona inventada, sem raça, nome ou história escolhidos por mim).
- [ ] Cada detalhe marcante (gesto, comida, objeto, frase) aparece uma vez; a regra contra repetição está nas regras.
- [ ] Limites de conhecimento: ninguém sabe o que não viu.
- [ ] Realismo conferido no mundo real (uniforme, polícia, leis, gírias, lugares). O que for licença criativa está dito como tal.
- [ ] Limites fixos respeitados (só adultos, consentimento, nada sob poder ou coerção).
- [ ] Importei a ficha no app de verdade e conferi aberturas, lore e persona.
