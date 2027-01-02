# Próximos testes

Situação em 01/01/2027. Evento Dexter fechado no laboratório; falta só rever a perseguição mais longa.

## Em andamento

- **Perseguição no corredor** (padrão 1, áudio do Lula): testar se ele chega perto antes de sumir ou fugir. Depois, pôr a chance de ele atacar de verdade.

## Para testar, em ordem

1. **Evento Dexter, conferida rápida:** com 20 s a mais, ele persegue e some? O radar chega sozinho, e o Alien parado não marca nele? A lanterna acende depois de morrer e voltar?
2. **Passagem no corredor** (padrão 2, `CORRIDOR_4`): ele corre de um ponto a outro, com o som se aproximando e se afastando.
3. **Mesmo som em três lugares:** recepção, corredor e saguão. Mostra se o eco muda sozinho.
4. **Passagem diante do armário** (padrão 4), com o jogador escondido.
5. **Duto no teto** (padrão 3): barulho em cima, sem aparecer.
6. **Os dois juntos:** o falso não atrapalha o verdadeiro, e o radar trata os dois igual.
7. Os outros padrões de [`PADROES.md`](PADROES.md), um por vez.

## Pendente

- **Troca entre o falso e o verdadeiro:** estudar como fazer um sair e o outro voltar. Ver "Falso ou verdadeiro?" em [`PADROES.md`](PADROES.md).
- **Levar o evento Dexter para a campanha:** esperas longas, raridade, limite por fase, nada de surgir durante uma fuga do verdadeiro, e cobrir quem carrega o jogo já dentro da área.
- **Conferir o `FC_Olhar`**, que já está gravado no hospital da campanha e nunca foi testado.
- **Recriar a `FC_TESTE` do zero** com `ambientes/montar.py montar`. Só o `conferir` foi testado.
- **Nivelar todos os áudios** pelo `audio.ps1`.

## Resposta do Gabryel

- Na passagem do corredor, ele também pode atacar, ou só passa?
