# Ideias e pendências da Mesa de RP

Leia isto primeiro, seja você (Kelvin) ou uma conversa nova com o Claude. Aqui fica o que já existe, o que falta testar, o que vem depois e os problemas conhecidos. Para pedir algo, escreva em **Pedidos** lá embaixo (pelo próprio GitHub, no celular: abrir o arquivo → lápis → salvar) ou diga numa conversa: "leia o IDEIAS.md do repositório Lshamann/mesa-de-rp".

## Como o app é feito

- É um app de arquivo único. A fonte está em `fonte/mesa.template.html` e o build gera três saídas:
  - `fonte/saida/mesa_rp.html`: o app dentro do Claude, publicado como artifact em https://claude.ai/artifact/MhixUeaJz8hmDmNU7YzKEB (privado do dono; usa o Claude, sem chave);
  - `fonte/saida/Mesa_de_RP_API.html`: cópia com API num arquivo só (também fica no projeto "Mesa de RP" do Claude);
  - `index.html`, `sw.js`, `manifest.webmanifest`, `bergamot-worker.js` na raiz: o site em https://lshamann.github.io/mesa-de-rp/.
- Para gerar tudo: `sh fonte/build.sh` (Python 3 e Playwright).
- Auditoria de botões: `fonte/testes/crawl.py` clica em cada controle de cada tela num Claude simulado e hostil (sem seletor de arquivo, sem confirm, cópia recusada) e aponta erros e botões mortos; `test_pro.py` cobre as saídas de emergência. Os dois usam o Claude simulado de `fonte/testes/mock_claude.py` e rodam sem servidor: `python3 fonte/testes/test_pro.py` e `python3 fonte/testes/crawl.py`.
- Testes com servidor falso em `fonte/testes/`. Rode `node fonte/testes/mockapi2.js` (porta 8788) e `python3 -m http.server 8790` na raiz, depois `python3 fonte/testes/test_tl.py` e `python3 fonte/testes/test_big.py`.
- Regras que valem sempre:
  - chaves de API, token do GitHub e senha de sincronização ficam só no aparelho; nunca entram em backup nem neste repositório;
  - histórias e personagens de quem usa nunca vêm para cá;
  - o app do Claude não acessa a internet (só o Claude); API, tradutor offline e sincronização existem só no site.

## O que já existe (até 15/11/2026)

- Modelos: Claude (dentro do Claude) ou API (OpenRouter, Gemini, Groq, DeepSeek, Mistral, OpenAI, Ollama, LM Studio, personalizada), com medidor de uso e plano B quando o limite do Claude acaba.
- Tau: desde 16/11/2026 não vem mais dentro do app nem fica neste repositório. É uma ficha particular (com o guia de suaíli dentro) que o dono importa em Histórias. O único personagem de exemplo é o Mestre da Mesa.
- Personagens: editor com IA, cards do SillyTavern, Chub, conversas .jsonl do SillyTavern, personagem a partir de imagem, elenco em grupo, teste antes de jogar e revisão da ficha.
- Memória: resumo automático, estado da cena (com "quem sabe o quê"), lore aprendida, fichas de NPC com rotina, boatos, diário em capítulos.
  Desde 18/11/2026 também: fatos fixos, agenda do mundo e “Sobre você” (aparência de {{user}}, editável durante a história).
- Personagens: etiquetas e busca na biblioteca, versões anteriores da ficha, mundos (lore compartilhada entre personagens), e o narrador faz a aparência de {{user}} ter consequência (estranha, compara, procura semelhança).
- Idiomas: revisão espaçada das palavras salvas (Errei/Acertei; 1, 3, 7, 16 e 40 dias) e “Corrigir minha frase” com a IA.
- Leitura e backup: tamanho e fonte da letra, espaço entre linhas, cor de destaque; lembrete de backup; livro em .epub (diário ou conversa).
- 18/11/2026 (segunda leva): “Anteriormente…” ao voltar para uma história depois de 6 horas; ☆ marcar momentos e 🔎 buscar na história (inclui mensagens antigas); 🎲 dados (o narrador respeita o resultado); lixeira de 30 dias para histórias e personagens; 🎭 NPC vira personagem; 🗺️ lugares mantidos pelo anotador.
- 18/11/2026 (realismo): regras universais para o narrador (competência, vontade própria, emoção com inércia, memória imperfeita, logística, consequências, dinheiro, clima) com nível Leve, Realista ou Cru (Ajustes e por história); 🏷️ reputação por grupo; 🌍 o mundo anda sem você (fatos de fora de cena quando o tempo passa); ☁️ clima e estações (dia a dia com a simulação).
- 18/11/2026 (visual Noite): quase preto com violeta (claro: branco com roxo), Space Grotesk e Inter, balões na conversa, caixa de mensagem flutuante e histórias recentes na biblioteca. As opções de design ficam no canvas “Mesa de RP — opções de design” do Claude.
- 24/11/2026: ⏪ Voltar até aqui em qualquer mensagem (inclusive as antigas): desfaz aquele momento e tudo depois, restaura as anotações pelo ponto de volta ou pede à IA que limpe da memória o que foi desfeito, com Desfazer a volta. Corrigido: arrastar a linha de botões das mensagens pedia outra versão da resposta.
- 01/12/2026: 🔞 Conteúdo adulto em Ajustes e por história (Contido, Maduro, Explícito), com confirmação de idade e limites fixos (só adultos, consentimento, nada sob poder, coação ou inconsciência).
- 03/12/2026 (ideias do SillyTavern e do AI Dungeon): 🧭 Direção escondida para a próxima resposta; 🧭 Regerar com pedido e Corrigir só um detalhe; ✍️ Por mim (a IA escreve a ação do jogador a partir de um rascunho); ⚡ Reviravolta; 💭 Pensamentos dos personagens (só o jogador vê); ❓ Perguntar ao narrador fora da história (dá para fixar a resposta); 🎯 Objetivos (o anotador marca quando cumpre; Voltar desfaz); 💞 Vínculo (confiança, afeto e tensão de 0 a 100); começo personalizado e personas salvas na tela de início; anti-repetição e expressões proibidas; Pensar antes de escrever (plano escondido); atalhos de texto; estatísticas da história; aviso no título quando a resposta fica pronta; card de novidades na biblioteca; 🕐 relógio da história sem a simulação (o anotador conta dia e hora; agenda e clima passam a funcionar); 🔎 O que o narrador lê (Memória).
- 04/12/2026: 🤫 Segredos: personagens só sabem o que viram, ouviram ou deduziram de uma pista. Regras de conhecimento e anonimato em inglês para o narrador; o anotador separa o acontecimento de quem fez (boato de ação disfarçada não leva o nome), não transforma momento íntimo em boato, não põe grupo inteiro em "sabem" sem ter presenciado, e reputação só muda se o grupo sabe que foi o jogador. Lista de segredos com quem sabe e quem suspeita (e por qual pista) em Memória; 🤫 Em segredo na barra da conversa; 🕵️ Checar vazamentos para limpar anotações antigas (com desfazer); Voltar e Regerar levam os segredos junto.
- 05/12/2026: 🗣️ Língua das falas (por enquanto só no Tau, ou em fichas com "langSwitch": true): troca a língua nativa do personagem e da gente dele numa história (suaíli, inglês, português ou outra). Botão na barra da conversa, seletor em Memória e na tela de início (que também passa as falas da abertura para a língua escolhida). Traduzir passa a usar essa língua e o guia da ficha some enquanto a língua for outra.
- 11/12/2026: 💸 Modo econômico (cópia com API): liga sozinho em modelos :free, Groq e Gemini; anotador a cada 6 respostas, diário a cada 48 mensagens, sem Anteriormente e Enquanto isso automáticos, palavras aprendidas só pelo anotador. Contador de pedidos do dia em Ajustes, aviso aos 40 pedidos em modelo :free e mensagem clara quando a cota grátis do dia acaba.
- 11/12/2026: 🎨 Retrato no editor: “Prompt do retrato” (a IA escreve o prompt em inglês a partir da ficha, para colar no ChatGPT ou outro gerador) e, só no site, “Gerar retrato” grátis pelo Pollinations (outra versão, usar como retrato).
- 11/12/2026: Sincronização: Trocar token (vencido ou revogado) sem desconectar e sem perder a senha; Ver senha de criptografia; Desconectar avisa que a senha sai do aparelho; Esqueci a senha (substitui o arquivo do GitHub pelos dados do aparelho, com senha nova). Escolha de modelo com lista própria (o datalist nativo falhava no Chrome do Android).
- 13/12/2026: Barrinhas do Vínculo voltaram a encher (a classe "bar" colidia com a barra do topo) e a caixa do Perguntar deixou de mexer no ajudante de criar personagem (classe "qa"). Novo `fonte/nomes.py`: gera o sumário `fonte/NOMES.md` (classes, ids, funções, ações, chaves) a cada build, `--check nome` diz se um nome já existe, e a build para se houver id ou nome de topo repetido.
- 13/12/2026: 🗺️ Mapa dos lugares (desenhado sob pedido, distâncias no prompt, lugar atual marcado); 📅 linha do tempo (marcos do anotador por dia, com ir até a mensagem); 🎭 humor do dia do personagem; 📨 recados ao voltar (cartão, você decide se entra); 📌 fixar e ✏️ trocar trecho selecionado; ⇆ comparar versões; 🧬 novo personagem no mesmo mundo; 📄 PDF da história. A revisão da ficha já existia (Testar antes de jogar → Revisar ficha com a IA) e passou a checar nomes, idades, parentesco e aberturas que não batem com o cenário.
- 22/12/2026: Arrumação depois de uma revisão de uso no celular (412 px, claro e escuro, com backup de verdade). Mensagens mostram só o essencial e o resto no ⋯ (antes eram 11 botões numa fileira, 7 fora da tela); barra da conversa com ＋ e só as ferramentas escolhidas à vista (Ajustes → Barra da conversa); Ajustes em 8 seções que abrem e fecham; Memória em 4 abas (Lembranças, Cena agora, Pessoas e lore, Desta história, com a nota de cena e a ficha); lore nova em lote; cartões da biblioteca com Jogar e ⋯; botões com altura de dedo; topo sem o botão Ficha quando a simulação está desligada; linha "Lore:" escondida por padrão; novidades não aparecem para quem nunca usou; ideias fecham ao enviar; "Continuar" mostra o personagem; APP_V atualizado. Novo `REVISAO.md` (lista de checagem antes de entregar) e `fonte/testes/revisao_visual.py` (fotos de todas as telas e detector de coisa cortada, fora da tela ou pequena demais).
- 28/12/2026: 🎮 Modo jogo, ligado por história (`st.game.on`; botão no topo da conversa, tela de início ou Memória → Desta história). A resposta do narrador termina com um bloco escondido `<jogo>{…}</jogo>` (regras em `gameSpec`, leitura em `gameParse`, aplicação em `gameApply`): lugar, tipo de cenário, dia, hora, clima, vínculo, calor (0 a 5), missões e 3 escolhas, sem consulta extra por resposta; só quando o bloco falta (abertura, modelo que esqueceu) roda uma consulta curta (`gameAsk`), e no modo econômico só se a pessoa pedir. O bloco fica em `m.gv[versão]`. Palco com 16 cenários desenhados em SVG × 4 horários × clima (`sceneSvg`; cada lugar tem semente própria), quadro do personagem com as expressões, HUD com radar (usa o mapa da história), hora, vínculo, calor e missão; fala em páginas com texto aparecendo aos poucos; histórico mostra a conversa normal. Avisos de lugar, missão cumprida ou perdida, capítulo (diário) e final. 23 conquistas e finais em `S.index.ach` e `S.index.ends` (vão no backup e na sincronização). Som ambiente e efeitos por WebAudio, desligado de início. Imagem própria por lugar (`st.game.bg`). Clima inspirado em GTA, com desenho, nomes e textos próprios. Conserto: `boot()` descartava `looks`, `trash` e `gone` do índice ao reabrir, e as expressões e a lixeira se perdiam no salvamento seguinte. Foto fixa por personagem (`looks[id].fix`, na Pausa e em Rosto e voz) para quem não quer a troca por expressão. Teste: `test_jogo.py`.
- 01/01/2027: 🔌 Conectar modelo colando a chave: cartões OpenRouter, Gemini e Groq, modo Grátis à vista e Bom e barato e Qualidade escondidos até serem testados (`off` em `OR_MODES`; provedores em `QUICK`), formulário antigo em Avançado. No OpenRouter vai a fila no campo `models` (`routeOf`, no máximo 3; no Grátis só passa `:free`), cruzada com o catálogo ao conectar e de novo se um modelo sumir (`modeSync`). Vale o menor contexto da fila (`ctxOf`). Quem respondeu fica em `m.bv[versão]` e aparece no palco e no Roteiro. Sem modelo, a cena mostra “Configurar modelo para responder”; “Agora não” fica em `rp.nomodel`. Os modos pedem pouco raciocínio e deixam 1.500 tokens de folga, senão a resposta vem vazia. Grátis testado com chave de verdade: passaram GLM 5.3, Particle 1 e Nemotron 3 Ultra; Nemotron 3.5 Super e Flint 1.1 voltaram vazios; Gemma 4 e Intellect 4 estavam lotados e não foram testados. Teste: `test_conectar.py`.
- Linha do tempo: Voltar, Regerar, trocar de versão, editar a última resposta e Ramificar levam o estado junto; "Recalcular do zero" para histórias antigas.
- Simulação: fome, sede, energia, higiene, necessidades, saúde, relógio, inventário realista.
- Idiomas: tradução por IA, Google e offline (Bergamot); dicionário de palavras aprendidas em cena, com níveis e revisão.
- Rosto e voz: expressões por humor que trocam sozinhas e vozes por personagem.
- Robustez (15/11/2026): quando o ambiente bloqueia a janela de arquivos, a cópia ou o download (app do Claude no celular), o app abre uma caixa para colar ou copiar à mão; Ajustes → Diagnóstico mostra ambiente e erros da sessão; rascunho da mensagem não se perde ao recarregar; renomear histórias.
- Simulação vem desligada em histórias novas (liga na tela de início, na Ficha ou em Ajustes).
- Site: login com senha, bloqueio automático e sincronização criptografada pelo GitHub (Gist secreto).

## Prosa (segundo app)

- Mensageiro em que os contatos são personagens de IA: https://lshamann.github.io/mesa-de-rp/prosa/ e artifact próprio no Claude. Fonte em `fonte/prosa/` (`python3 fonte/prosa/build.py`).
- v1 (11/11/2026): lista de conversas, balões, digitando, lida, contato criado por uma frase, importar card PNG/JSON, trazer personagens da Mesa de RP (mesmo navegador), contato que puxa assunto sozinho (espaça se ficar sem resposta), resumo automático de conversas longas, backup.
- No site usa o modelo ativo da Mesa de RP (mesmo navegador) ou um próprio em Ajustes.
- 15/11/2026: card colado como texto (Novo contato → Colar um card), Copiar backup e Restaurar do texto colado, para quando a janela de arquivos ou o download não funcionam.
- Ideias: grupos, fotos e áudios, status, notificações de verdade (precisa de servidor), sincronização como a da Mesa.
- Personagem novo: Idris dos Santos.

## Para testar jogando

- [ ] No app do Claude no celular: Histórias → Escolher arquivo abre a caixa “Trazer arquivo”? Colar o backup funciona? E copiar e baixar?
- [ ] O guia de suaíli novo (regras 🧩 e busca) ajuda a montar frases?
- [ ] O Tau fala suaíli correto, sem traduzir, e as palavras que ele ensina entram no 📖 Palavras?
- [ ] O Tau ri e provoca na medida certa (sem virar palhaço quando o perigo é real)?
- [ ] As fichas de NPC e os boatos respeitam quem estava presente?
- [ ] "Recalcular do zero" na história do dedo quebrado limpou tudo?
- [ ] Sincronização entre celular e computador (e uma exclusão viajando).
- [ ] Expressões dos personagens trocando na conversa.
- [ ] Modo jogo no celular: o modelo devolve o bloco sempre? As escolhas são boas e em primeira pessoa? O calor só sobe quando alguém viu?
- [ ] Modo jogo com modelo grátis do OpenRouter: o bloco vem ou cai no botão “Me dê escolhas”?
- [ ] O som do Modo jogo no Android (volume, e se para ao trocar de app).
- [ ] O francês de um personagem lido com voz francesa no "Ouvir".
- [ ] Os personagens notam a aparência de quem joga? Ex.: parente de pele clara: procuram semelhança ou estranham?
- [ ] Dados com o Mestre da Mesa: resultado baixo complica de verdade?
- [ ] “Anteriormente…” resume bem depois de um dia sem jogar?
- [ ] Lugares: o anotador cria e atualiza sem inventar?
- [ ] Realismo Cru: o mundo cobra sem ficar sádico? E o Leve continua divertido?
- [ ] Enquanto isso: os fatos de fora de cena aparecem aos poucos, sem despejar tudo?
- [ ] 🧭 Direção e Regerar com pedido: o narrador segue sem citar a instrução? "Só corrigir" mexe só no que foi pedido?
- [ ] ✍️ Por mim imita o seu jeito de escrever (pessoa, tamanho, formato)?
- [ ] 💭 Pensamentos combinam com a personalidade e não inventam segredos?
- [ ] 🎯 Objetivos e 💞 Vínculo: o anotador marca na hora certa e o vínculo muda devagar?
- [ ] Anti-repetição: as expressões repetidas somem das respostas seguintes?
- [ ] Pensar antes de escrever: o plano nunca aparece na tela?
- [ ] 🗣️ Língua das falas no Tau: ele e a aldeia falam mesmo a língua escolhida, sem comentar a troca? E em português, sem barreira?
- [ ] 🤫 Segredos: depois de uma ação em segredo, alguém sabe ou desconfia sem pista? Checar vazamentos acha e corrige?

## Ideias para depois

Feito em 18/11/2026 (saiu desta lista): ~~cena rápida~~ (o botão Continuar já existia), ~~tamanho e estilo da resposta~~ (Ajustes e Nota de cena já existiam), ~~resposta aparecendo aos poucos~~ (já existia), fatos fixos, agenda do mundo, aparência de {{user}} editável, etiquetas e busca, versões da ficha, mundos (lore compartilhada), repetição espaçada, corrigir minha frase, lembrete de backup, aparência da leitura, livro em ePub, testes automáticos no GitHub.

- Revisão semanal agendada que só propõe melhorias (nunca publica sozinha); depende de a ferramenta de tarefas agendadas estar disponível na conversa.
- Sincronização dentro do app do Claude: não dá por ora, porque o app não acessa a internet (só o Claude). Os dados já aparecem em todos os aparelhos da mesma conta do Claude; para levar ao site, use "Copiar tudo" e cole lá.
- Gerar as imagens de expressão dentro do app, se surgir um gerador disponível.

## Problemas conhecidos

- Os testes que dependem de servidor falso (`test_tl.py`, `test_big.py`) ainda esperam um personagem com id `tau`: use `TEST_CHAR=fonte/testes/fixtures/personagem_teste.json sh fonte/build.sh` antes de rodá-los. Os outros rodam com `sh fonte/testes/rodar_tudo.sh` (e o GitHub roda isso sozinho a cada envio).
- No app do Claude no celular a janela de escolher arquivo não abre: cards em .png não entram por lá (use o .json colado, ou o navegador, ou o site). Isso foi confirmado só em ambiente simulado; se algum botão ainda falhar, mande o relatório de Ajustes → Diagnóstico.
- Pontos de volta só existem a partir da atualização de 07/11/2026; em histórias anteriores, use Memória → Recalcular do zero.
- Ramos criados antes de 07/11/2026 não aparecem na árvore de Histórias.
- Sincronização: se a mesma história mudou em dois aparelhos, fica a versão mais nova inteira (não mescla mensagens).
- O tradutor offline depende do espelho dos modelos no Hugging Face.
- Nos testes antigos de mock, `test_feat.py` trava no clique de lore (limitação do mock, não do app).

## Pedidos

<!-- Escreva aqui o que quer mudar, um por linha. Ex.: - O Tau esquece o nome da irmã depois de muitas mensagens. -->
### Pedido do Kelvin (31/12/2026): conectar modelo colando a chave, com modelos de reserva

> **Situação em 01/01/2027: pronto no branch `claude/eager-mayer-41xneg`, menos uma parte.** Falta jogar os modelos de **Bom e barato** e **Qualidade** com uma conta que tenha crédito (a chave usada no teste era de conta sem crédito), e os sugeridos do Gemini e do Groq. Até lá, por decisão do Kelvin, os dois modos pagos ficam escondidos: para mostrar, tirar o `off: true` deles em `OR_MODES`.

> Registrado a pedido do Kelvin depois de uma revisão do site publicado como usuário novo, sem modelo configurado. Executar na próxima rodada que ele pedir; este registro, sozinho, não é ordem para chamar a equipe (regra do projeto continua valendo).

**O problema (reproduzido no site, celular, usuário novo)**

1. Abrir o site sem nenhum modelo configurado e tocar "Agora não" no aviso "Nenhum modelo de IA configurado".
2. Tocar "Jogar com o Mestre" e avançar as falas da taverna até a última.
3. Na última fala, o campo "O que você faz ou diz?" e o botão "Enviar" ficam desativados, sem nenhuma explicação na tela e sem botão para resolver. O "Modelo: nenhum" só aparece escondido dentro de "Ferramentas" (+).
4. Ao recarregar a página, o aviso de modelo volta mesmo depois do "Agora não", por cima do conteúdo.
5. Quem chega na tela de configurar modelo encontra um formulário técnico (URL base, chave, contexto, temperatura, Top P…), que espanta quem só quer colar uma chave e jogar.

**O que o Kelvin quer, nas palavras dele:** basicamente a pessoa coloca a chave de API do OpenRouter (por exemplo) e o app já alterna automaticamente entre modelos que estão funcionando.

**Desenho pedido**

- Caminho principal simples, em cartões, não formulário:
  1. tocar no cartão do provedor (OpenRouter em destaque; Gemini e Groq também com cartão simples);
  2. colar a chave;
  3. escolher o modo: **Grátis**, **Bom e barato** ou **Qualidade**;
  4. tocar **"Conectar e jogar"**.
- URL base, contexto, temperatura, Top P e o resto do formulário atual continuam existindo, mas escondidos em "Avançado" (fechado por padrão). Quem já usa perfil manual não perde nada.
- Na cena sem modelo, o campo desativado vira um botão visível: **"Configurar modelo para responder"**, que leva direto ao caminho simples acima. Nunca deixar a pessoa num beco sem explicação.
- O aviso "Nenhum modelo de IA configurado" lembra o "Agora não" (não volta a cada recarregamento) e não fica por cima do conteúdo; se voltar um dia, que seja discreto.

**Modelos de reserva (o coração do pedido)**

- Não alternar de modelo aleatoriamente a cada mensagem: em RP isso muda a voz do narrador no meio da cena. O desenho é **um modelo principal + reservas em ordem**, e a reserva só entra quando o principal falha (erro, limite/429, queda, moderação, contexto estourado).
- No OpenRouter, usar o campo `models` do pedido (lista em ordem de prioridade): se o principal falhar, o próprio OpenRouter tenta o próximo no mesmo pedido. Não usar `openrouter/auto` nem `openrouter/free` como padrão, porque podem trocar de modelo a cada mensagem.
- A lista de cada modo é **curta e curada no código** (não "todos os modelos do catálogo"): só entram modelos testados no app de verdade — ficha do personagem, segredos/"quem sabe o quê", bloco do Modo jogo e português decente. Ao conectar, cruzar a lista curada com o catálogo real da conta (`GET /models`, que o app já sabe buscar) e descartar o que não estiver disponível para aquela chave.
- Mostrar discretamente qual modelo respondeu cada mensagem, inclusive quando foi uma reserva (ex.: selo pequeno "respondeu: modelo X (reserva)"). Sem isso, ninguém entende por que a voz mudou.
- Contexto: usar o **menor** contexto da lista do modo (ou o do modelo que respondeu por último, se for menor) para decidir histórico/resumo, para a reserva não estourar quando assumir.
- **Grátis só contém modelos `:free`** e nunca cai silenciosamente para modelo pago. Se a cota gratuita diária da conta acabar, alternar de modelo não resolve: mostrar mensagem clara em português dizendo isso e sugerindo esperar, trocar de modo ou de provedor.
- Modos pagos avisam, antes de conectar, que gastam crédito da conta do provedor.
- Gemini/Groq: cartão simples + modelo sugerido, sem prometer reserva automática entre modelos (a reserva automática é do OpenRouter). Os outros provedores e o perfil personalizado continuam como estão.

**Regras que não podem quebrar**

- A chave continua só no navegador/aparelho de quem usa: nunca em backup, log, commit, mensagem de erro ou neste repositório; só é enviada ao provedor escolhido. Manter a proteção atual ao trocar endereço/provedor (não mandar a chave salva para outro endereço sem a pessoa confirmar).
- Compatibilidade: perfis antigos salvos (`rp.models`) continuam funcionando e editáveis; quem já tem modelo configurado não é forçado a refazer nada.
- Chave inválida, sem crédito ou sem internet: erro em português claro, dizendo o que fazer, sem apagar o que a pessoa já digitou/colou.
- Nada pessoal (histórias, personagens, chaves) entra no repositório, como sempre.

**Fora de escopo deste pedido**

- Criar personagem com o Arcanjo como caminho principal, arte das cenas e a arrumação pequena ("Missões" abrindo tela "Memória", "1 mensagens", etc.) foram conversados na mesma revisão, mas **não** fazem parte deste pedido. Só fazer se o Kelvin pedir depois.

**Testes e critérios de aceitação**

- Com mock de API: principal respondendo 429/erro → a reserva responde no mesmo envio, e a tela mostra que foi a reserva.
- Modo Grátis nunca envia modelo pago, nem como reserva.
- Chave inválida e cota gratuita esgotada mostram as mensagens claras em português.
- Usuário novo sem modelo: nenhum beco — sempre há botão visível para configurar; "Agora não" é lembrado após recarregar.
- Perfil antigo (`rp.models`) abre, joga e continua editável em "Avançado".
- Rodar `sh fonte/testes/rodar_tudo.sh`, revisar visualmente em largura de celular (~412 px) e seguir o `REVISAO.md` antes de entregar, como sempre. Atualizar `NEWS`/`APP_V` se for o padrão da rodada.
- Ao terminar, remover este pedido daqui (ou marcar como feito com a data), para a lista continuar confiável.
