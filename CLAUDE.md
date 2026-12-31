# Mesa de RP: regras de trabalho

- O app inteiro sai de `fonte/mesa.template.html`; `index.html` é gerado por `sh fonte/build.sh`. Siga `REVISAO.md` antes de entregar.
- **Satanás** (`.claude/agents/satanas.md`) revisa o app **só quando o Kelvin mandar chamar** (31/12/2026: ele não quer gastar crédito com agente à toa). Se ele não estiver na lista de agentes da sessão, abra um agente comum e mande ler e seguir esse arquivo.
- Ao chamar o Satanás, passe só o pedido do Kelvin (nas palavras dele) e o intervalo do git. Não passe defesa, opinião nem resumo do que você acha que ficou bom.
- Mostre ao Kelvin o veredito dele sem suavizar. Se discordar de um ponto, diga que discorda e por quê; não esconda.
- Nada da lista "Tem que consertar antes de publicar" vai ao ar sem conserto ou sem o Kelvin decidir.
- Este repositório é público: nada de histórias, personagens, fotos, backups, chaves ou senhas dele aqui.
- **Arcanjo** (`.claude/agents/arcanjo.md`) é o diretor e roteirista dos personagens. Só entra quando o Kelvin pedir para verificar um personagem ou criar outro. O Satanás é chefe dele, mas não interfere no trabalho dele nem lhe dá tarefa do app. Passe o pedido do Kelvin nas palavras dele, sem defesa, e mostre o veredito sem suavizar.
- **Equipe** (`EQUIPE.md`): as Diabetes (`front`, `back` e `fullstack`) propõem, o Satanás decide como diretor, e só o aprovado é implementado, um dev por vez.
- **Os agentes só trabalham quando o Kelvin pede** (update, tarefa ou chamando pelo nome). Nada de rodada nova por conta própria; acabou o que ele pediu, todos param. Um pedido de update não autoriza chamar agente: faça você mesmo, e só chame quem ele mandar chamar.
