# Ritmo dos contatos falsos

Desenho pronto para montar no editor. O grafo está em [`ritmo.json`](ritmo.json), no formato que a ferramenta `create_composite` do `OpenCAGE.MCP.exe` recebe.

**O que está confirmado:** os 33 nós, 70 links e todos os parâmetros existem na tabela de entidades do CathodeLib (`69ef3a8`), com o tipo de pino certo. `tests/test_pinos.py` refaz essa conferência.
**O que o jogo já mostrou** (30/12/2026, detalhes no [`MONTAGEM.md`](MONTAGEM.md)): a primeira versão do grafo (21 nós, 46 links, sem o vigia do Alien nem a cena) carrega, o contato aparece no radar e some em cerca de 6 s, e a trava, a espera e o "só uma vez" funcionam.
**O que falta:** recarregar um checkpoint com o contato ativo, a reação ao Alien e confirmar o som de ouvido. A simulação (`python3 tests/test_ritmo.py`) prova que a lógica é coerente, não que o motor a siga.

## O jogo já faz isso

Os flowgraphs originais embutidos no OpenCAGE (`b8c8ea9`) mostram 9 entidades `MotionTrackerPing` com o nome padrão, mais algumas renomeadas. Os exemplos úteis:

| Onde | Como |
|---|---|
| `M10_E3` (SCI_HOSPITALLOWER) | Caixa `[M10]FAKE MT PING`: `on_entered` → `start_ping`, `on_exited` → `stop_ping`. `FakePosition` → `PositionMarker.reference`. O mais simples para copiar. |
| `Archetypes\Script\UI\FakeAlienPing` | Sorteia uma posição em volta do jogador, dura um tempo aleatório e pode repetir. Usado na M25 (ENG_ALIEN_NEST). |
| `M07_Pt1`, `M21_Pt01` | O fim do ping é contado a partir de `started_ping`. |
| `VendMachine_Drink` | `PlayerTriggerBox` → `LogicOnce` → `TriggerWeightedRandom`: o mesmo esqueleto usado aqui. |

O teste no jogo confirmou: o ponto aparece no radar.

## Fluxo

```
Zona ─► Olhar (virou para o contato?) ─► dois Portões (há perigo?) ─não─► Trava ─► Sorteio
Sorteio 1, 2 ─► nada ───────────────────────────────► Espera 90 s ─► reabre a Trava
Sorteio 3    ─► ping ───────────► Duração 6 s ─► fim ─► Espera
Sorteio 4    ─► ping + som plausível ─► idem
Sorteio 5    ─► ping, som absurdo 2,5 s depois ─► idem   (uma vez; depois vale como "nada")
Sorteio 6    ─► cena do falso Alien ─► Terminou ─► Espera   (peso 0 até a cena ser ligada)

Perigo: não apaga nada; só impede contato ou cena que ainda não começou

Limpeza (checkpoint restaurado ou Cancelar):
  desliga a Zona, aborta os tempos, para ping e sons ─► 20 s ─► religa a Zona e reabre a Trava
```

## Decisões

- **"Nada" precisa de link.** A trava só reabre no fim da espera. Uma saída com peso e sem link deixaria a trava fechada para sempre.
- **Nenhum peso pode ser zero antes da última saída usada.** No jogo, o sorteio ignorou tudo a partir do primeiro zero. Com a saída 1 em zero, nada sai, a espera não começa e a trava fica fechada. Para anular uma saída, usar 0,0001. A regra foi deduzida de 5 combinações, com 4 disparos cada; não está documentada.
- **"Nada" ocupa duas saídas.** Com `allow_same_pin_in_succession` desligado, uma única saída de "nada" nunca sairia duas vezes seguidas, e o jogador aprenderia que depois do silêncio sempre vem algo.
- **Peso não é frequência.** Proibir repetição achata os pesos. Pela simulação:

| Resultado | Peso | Frequência |
|---|---|---|
| Nada (1 e 2) | 50% | 48% (34% logo após outro "nada") |
| Só ping (3) | 25% | 24% |
| Ping + som plausível (4) | 17% | 18% |
| Ping + absurdo (5) | 8% | 10% dos sorteios, mas só o primeiro toca |

- **Espera fixa, sem sorteio.** O jogador não vê o relógio: o disparo também depende de ele entrar na região.
- **Sons com `start_on` e `restore_on_checkpoint` desligados.** Os dois vêm ligados por padrão. O segundo indica que um som pode voltar a tocar ao recarregar.

Pesos, 6 s, 90 s e 20 s são pontos de partida, não valores medidos. Ajustar jogando.

## Morrer com o ping ativo

**Não dá para saber pelo código se o contato fica preso.** O jogo guarda e devolve o estado dos scripts (`LogicSwitch.on_restored_true`, `Sound.restore_on_checkpoint`), mas nada diz se `MotionTrackerPing` e `TriggerDelay` entram nisso. O caso ruim é o ping voltar sem o tempo que o encerraria.

O desenho não depende da resposta: `CheckpointRestoredNotify.restored`, que o jogo usa em 13 composites, aciona a Limpeza. A simulação cobre os quatro casos (tempos e ping, cada um restaurado ou não), e sem essa ligação o ping de fato fica preso nela. No jogo, a M10 não tem essa proteção, o que sugere, sem provar, que o problema seja raro.

## Durante a caçada

Dois vigias, cada um com seu portão. Com perigo em qualquer um nada novo começa, mas o contato ou a cena em andamento termina normalmente.

| Vigia | Observa | Certeza |
|---|---|---|
| `FC_Vigia_Alien` (`NPC_multi_behaviour_monitor`) | Só o Alien ligado ao pino `Alien`. Perigo quando ele ataca, procura, suspeita ou sabe do jogador; acaba quando ele volta aos dutos (`Backstage_set`) | O jogo faz igual em `Audio_Alien_AI_Monitor`, na M10. Falta testar aqui |
| `FC_Vigia` (`NPC_Highest_Awareness_Monitor`, `CheckAllNPCs`) | Qualquer NPC, como humanos e androides | Não se sabe se enxerga o Alien |

O perigo do Alien só termina quando ele recua, então o erro mais provável é silêncio demais. Nenhum dos dois cobre um Alien perto que ainda não percebeu o jogador.

**Sem ligar os pinos `Alien` e `Vigiar`, o Alien verdadeiro não é observado.**

**Decisão do Gabryel (31/12/2026):** apagar o falso revelava qual ponto era o verdadeiro. O preço aceito é o jogador poder morrer por confiar no ponto errado. Uma cena armada que ainda espera o olhar é desarmada pelo pino `Cena_Desarmar`.

## Ligar no nível

Na raiz, por proxy quando a entidade estiver em outro composite. No SCI_HOSPITALLOWER, o Alien da M10 é `BackstagePlayerDetection_2`, em `M10_E3`. Outros Aliens do nível precisam ser conferidos.

| De | Para |
|---|---|
| `FC.Alien` | `BackstagePlayerDetection_2.npc_reference` |
| `BackstagePlayerDetection_2.activated` | `FC.Vigiar` |
| `BackstagePlayerDetection_2.deactivated` | `FC.Alien_Saiu` |

Só depois que a cena `passagem` passar nos testes do [`CENAS.md`](CENAS.md), rodar o `script_batch` do MCP com [`cenas/ligar-passagem.json`](cenas/ligar-passagem.json), primeiro com `dry_run`. Ele liga os quatro pinos (`Cena`, `Cena_Cancelar`, `Cena_Desarmar` e `Terminou`), põe `Weighting_06` = 0,05 e desliga `enable_on_reset` em `FA_Zona`, para a cena não disparar sozinha por cima de um contato. Tudo vai em um passo só de propósito: com peso e sem os links, a trava não reabre. O arquivo supõe que as instâncias na raiz se chamam `FC_Contato_Falso` e `FA_Passagem`; conferir antes.

`tests/test_conjunto.py` simula os dois grafos juntos, com essas ligações. No jogo, nada disso rodou.

**Por que o falso Alien não cancela a própria cena:** o vigia do Alien só conhece o verdadeiro. O vigia geral, que contaria o falso, é desligado antes de a cena começar e religado quando ela termina. Durante a cena (cerca de 30 s no máximo), humanos e androides não são observados; o Alien verdadeiro continua sendo. Nunca ligar o falso Alien ao pino `Alien`.

**`Armar`** espera até 10 s o jogador olhar para o corredor. Se ele não olhar, a cena termina sem criar o Alien.

**Não reduzir `FC_Rearme` abaixo de 20 s.** Depois de um corte, a cena pode levar até 18 s para emitir `Terminou`, mesmo que não houvesse cena. O `FC_Rearme` precisa vir depois para descartar essa espera.

## Montagem

1. Criar com `create_composite`, passando `ritmo.json`, mais `place_in: "root"` e a posição da região. Salvar e recarregar o nível: um composite novo não entra pelo Live Link.
2. Mover `FC_Contato` para um lugar plausível, a 8–18 m, que o jogador não veja (o alcance padrão em `SetMotionTrackerRange` é 20). Ajustar `half_dimensions` de `FC_Zona`. O contato só sai com o jogador na zona **e** olhando para `FC_Contato`; `FC_Olhar` não considera paredes.
3. Definir `sound_event` em `FC_Som_Plausivel` e `FC_Som_Absurdo`. O banco é carregado à parte (ver `PLANO.md`).
4. **Versão de teste:** `Weighting_03` = 1, os pesos 1, 2, 4 e 5 = 0,0001 (nunca 0, ver Decisões), `allow_same_pin_in_succession` = true, `FC_Espera.Sec` = 5. O `true` é necessário: proibir repetição obrigaria o sorteio a alternar com as outras saídas. Voltar aos valores do `ritmo.json` antes de distribuir.
5. Usar uma região longe de pontos de salvamento.

No nível já montado, trocar o composite pelo novo mantendo posição, sons e banco. O `FC_Olhar` já vem no JSON. `Weighting_06` pode ficar em 0 por ser a última saída.

`Disparar` e `Cancelar` são pinos do composite, para acionar sem andar até a região.

## Testes no jogo, em ordem

| # | Fazer | Esperado | Situação |
|---|---|---|---|
| 1 | Entrar na região e olhar para o contato | Um contato, que some em cerca de 6 s | Passou |
| 2 | Sair e voltar durante o contato e na espera | Nada de novo | Passou durante o contato; na espera, falta |
| 3 | Voltar depois da espera | Novo contato | Passou |
| 4 | Recarregar o checkpoint com o contato ativo | Radar limpo; a região volta em cerca de 20 s | Não testado |
| 5 | Repetir o 4 com um checkpoint salvo durante o contato | Igual | Não testado |
| 6 | Ser percebido pelo Alien com o contato ativo | O contato termina normalmente e nenhum outro começa. Anotar qual vigia disparou | Não testado. A versão gravada no nível ainda corta o contato |
| 7 | Peso 1 na saída 5 e 0,0001 nas outras, duas vezes | O absurdo toca só na primeira | Passou, disparando o sorteio direto |
| 8 | Cena ligada, `Weighting_06` = 1 e 0,0001 nas outras | O falso Alien cruza sem se cancelar e o ritmo volta | Depende dos testes do `CENAS.md` |
| 9 | Repetir o 8 com o Alien verdadeiro atacando | A cena termina normalmente e nenhuma outra começa | Depende dos testes do `CENAS.md` |

No teste 4, conferir também se `FC_Restaurado` dispara. Num salto para o checkpoint `Entry` (`game.jump_checkpoint`) ele não apareceu no registro, mas isso não é o mesmo que morrer e recarregar.

Se o 4 falhar, religar a Limpeza com 1 s de atraso no pino `trigger`: `restored` pode disparar antes de o estado voltar.
