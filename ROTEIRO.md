# Roteiro: por onde continuar

Ler isto primeiro. **Atualizado em 01/01/2027:** o evento Dexter (falso Alien visível) já rodou no jogo, na cópia de teste `FC_TESTE`. A continuação está em [`PROXIMOS.md`](mods/false-contact/PROXIMOS.md), que substitui a ordem de testes do passo 4 abaixo.

## O que já está decidido

- O falso Alien é a mesma criatura, com outro comportamento: confunde, assusta, faz graça e **quase sempre só assusta**. Ele pode fingir que vai matar e desistir, e às vezes ataca de verdade. O Gabryel mudou a regra antiga ("nunca mata") em 31/12/2026, para o jogador nunca ter certeza.
- Primeiro ele segue um roteiro (corre de A até B, finge o bote, foge). Na cena da dúvida, ele volta a usar a IA do jogo quando ataca.
- Não é preciso criar uma cópia do jogador para ele correr.
- No radar, falso e verdadeiro podem aparecer juntos ou separados. O falso não some quando o verdadeiro começa a caçar; o jogador pode morrer por confiar no ponto errado, e isso é aceito.
- O verdadeiro não pode se aproveitar do falso bote: ele fica longe enquanto a cena roda.
- O falso também pode surgir e sumir como um fantasma. Dançar fica para depois, em um mod separado: o [plano](mods/alien-dance/PLANO.md) está escrito e nada foi montado.
- Os áudios ficam neste repositório, que é público. Quem escolhe a situação de cada som é o Gabryel.

## No Windows, um passo por vez

1. Na pasta do projeto, com o jogo e o OpenCAGE fechados:

   ```powershell
   git switch main
   git pull
   ```

2. Abrir o Claude Code nessa pasta e pedir: "Leia o ROTEIRO.md e vamos fazer o teste 1".
3. Fazer backup do nível e ligar "Don't write saves".
4. Seguir os testes 1 a 5, na ordem, em [`ENCONTROS.md`](mods/false-contact/ENCONTROS.md#ordem-dos-testes-no-jogo). Duas tentativas por teste; depois, plano B.
5. Anotar cada resultado em [`MONTAGEM.md`](mods/false-contact/MONTAGEM.md) na hora, e desligar "Don't write saves" no fim.

O teste 1 e o começo do teste 2 usam o nível como está gravado, sem montar nada. O `ritmo.json` novo só entra depois deles.

Não rodar `audio.cmd` antes de separar os sons: ele converteria todos de uma vez.

## Perguntas para o Gabryel

Nenhuma trava os testes 1 a 3. Sem resposta, vale a sugestão.

| # | Pergunta | Sugestão |
|---|---|---|
| 1 | Qual som combina com cada situação? Preencher a [`_ficha.md`](mods/false-contact/audio/originais/_para-ouvir/_ficha.md) | Começar por um só, para a `passagem`, de até 3 s |
| 2 | Quantos encontros por nível? | 3 a 5, com no máximo um de perto |
| 3 | A mesma piada pode repetir? | Não no mesmo nível |
| 4 | No falso bote, ele encosta no jogador (derruba, treme a tela) ou só chega perto e foge? | Só chega perto; encostar fica para depois do teste 3 |
| 5 | O que ele faz se o jogador usar fogo ou arma nele? | Foge e some, como o verdadeiro recuaria |
| 6 | E se o jogador estiver escondido no armário? | Ele passa na frente e vai embora, sem abrir |
| 7 | Terminar o hospital inteiro antes de ir para outros níveis? | Sim: um nível completo mostra se a ideia funciona |

## Onde está cada coisa

| Arquivo | Conteúdo |
|---|---|
| [`ENCONTROS.md`](mods/false-contact/ENCONTROS.md) | Situações, sequência, comportamento, radar e testes |
| [`PROXIMOS.md`](mods/false-contact/PROXIMOS.md) | Próximos testes, em ordem, e pendências |
| [`PADROES.md`](mods/false-contact/PADROES.md) | Situações que se repetem, a ideia para cada uma e o ambiente de teste |
| [`CENAS.md`](mods/false-contact/CENAS.md) | A cena `passagem`, com montagem e proteções |
| [`RITMO.md`](mods/false-contact/RITMO.md) | Quando um contato falso acontece |
| [`MONTAGEM.md`](mods/false-contact/MONTAGEM.md) | O que está gravado no nível e o que já foi testado |
| [`audio/README.md`](mods/false-contact/audio/README.md) | Como os sons entram no jogo |
| [`alien-dance/PLANO.md`](mods/alien-dance/PLANO.md) | Plano futuro: outro mod, com o Alien dançando |
