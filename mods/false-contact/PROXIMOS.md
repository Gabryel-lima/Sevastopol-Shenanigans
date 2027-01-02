# Próximos testes

Situação em 02/01/2027. Evento Dexter e perseguição no corredor aprovados no laboratório.

## Em andamento

Nada. O Gabryel vai escolher o próximo cenário e o áudio.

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
- **Ouvir o volume de perto na perseguição**, reduzido depois do último teste.
- **Perseguição, voltar pelo corredor com ele vivo:** pela leitura do grafo, entrar na `FP_Perto` rearma a cena 3 s depois, mesmo no meio da perseguição. Conferir no jogo se voltar e cruzar a `FP_Zona` de novo repete o som ou atrapalha a cena.
- **Levar a perseguição para a campanha:** escolher e conferir corredores com caminho livre até o jogador, e baixar a chance de ataque, que no laboratório é meio a meio.
- **Levar o evento Dexter para a campanha:** esperas longas, raridade, limite por fase, nada de surgir durante uma fuga do verdadeiro, e cobrir quem carrega o jogo já dentro da área.
- **Conferir o `FC_Olhar`**, que já está gravado no hospital da campanha e nunca foi testado.
- **Recriar a `FC_TESTE` do zero** com `ambientes/montar.py montar`. Só o `conferir` foi testado.
- **Nivelar todos os áudios** pelo `audio.ps1`.

## Resposta do Gabryel

- Na passagem do corredor, ele também pode atacar, ou só passa?
