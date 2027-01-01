# Encontros com o falso Alien

Proposta de situações e de ordem, para o Gabryel ajustar depois de ouvir os áudios. **Nada daqui rodou no jogo.** Os sons candidatos ficam em `audio/originais/_para-ouvir`.

Fontes: ligações dos flowgraphs originais e código do OpenCAGE (`b8c8ea9`) e tabela do CathodeLib (`69ef3a8`), lidos em 31/12/2026. "Confirmado" quer dizer que a ligação existe nos dados do jogo.

## Situações

Distâncias são pontos de partida: **perto** 2 a 6 m, **médio** 6 a 15 m, **longe** 15 a 30 m.

| Pasta de som | Onde ele está | Distância | O que o jogador percebe | Falta |
|---|---|---|---|---|
| `radar/plausivel`, `radar/absurdo` | Outra sala | Médio a longe | Só o ponto no radar e o som | Fazer o ponto andar (ver "Radar") |
| `acima` | Teto ou duto sobre o jogador | Perto | Só o som | Marcador no teto; não precisa de Alien |
| `passagem` | Cruza o corredor à frente | Médio | Vê correr de um lado ao outro e sumir | Testes do `CENAS.md` |
| `duto` | Saída de duto | Médio | Ele se revela e foge | Nome da animação |
| `atras` | Atrás, jogador de costas | Perto a médio | Som e ponto; ao virar, não há nada | Grafo |
| `perseguicao` | Corre por trás e desiste | De longe até perto | Passos e som se aproximando | Ele pode matar às vezes (regra de 31/12/2026) |
| `falso-ataque/bote`, `/fuga` | À frente, colado | Perto | Bote falso e fuga | Animação, e a mesma prova |
| `fantasma` | Surge parado à frente e some | Médio | Um vislumbre de 1 a 2 s | Ver "Fantasma" |
| `elevador` | Entra e desce | Médio | Piada visual | Se ele anda no elevador |

## Sequência proposta

Do ambíguo ao absurdo. A piada só funciona se antes houve medo.

1. **Dúvida:** `radar/plausivel`, sem piada.
2. **Presença:** `acima`.
3. **Vislumbre:** `passagem`, a primeira vez que ele é visto.
4. **Confusão:** o ponto falso e o verdadeiro juntos no radar.
5. **Paranoia:** `atras`; o jogador vira e não há nada.
6. **Susto:** `duto` ou `fantasma`.
7. **Clímax:** `perseguicao` ou `falso-ataque`, no máximo um por nível.
8. **Desfecho:** `elevador` ou `radar/absurdo`.

Entre dois encontros há silêncio, e parte dos contatos falsos nunca tem piada. Cada som absurdo toca uma vez por nível.

**Corredor propício:** não achamos no OpenCAGE nada que detecte corredores sozinho durante o jogo. Cada corredor é escolhido e montado à mão, nível por nível, conferindo chão (`query_navmesh`) e visão (`raycast`). O composite pode ser levado a outros níveis (`port_composites`, `export_composites_to_levels`); a troca de som com `level_only` é refeita em cada um.

**Por onde começar:** os níveis em que o jogo já usa o Alien livre, com o composite `BackstagePlayerDetection`. Na campanha: M04, M07, M10, M11, M14, M25, M27, M32 e M33, além de 13 missões de ambiente. O primeiro continua sendo o hospital (M10), onde o contato já está montado.

## Como o falso Alien se comporta

### Ele precisa ver o jogador para correr?

**Não.** São duas coisas diferentes:

- **Roteiro:** `CMD_GoTo` com `RUN` manda ir de A até B, sem pedir alvo. Em `PODLC_Ripley` um Alien nasce, vai até um ponto e some assim. É o que a `passagem` usa.
- **Caçada:** a IA corre porque percebeu alguém. O jogo força isso à parte, com `NPC_ForceCombatTarget` (na M09, um Alien com alvo no jogador).

Por isso não é preciso criar uma cópia do jogador. Existe um `NPC_FakeSense`, que faz um personagem perceber algo em outro lugar, mas ele levaria o falso a caçar, que é o risco a evitar. Passar longe, ou vir por trás e passar direto, é escolher os pontos A e B.

### Igual ao original, mas sem matar

> Mudou em 31/12/2026: o falso agora pode atacar e matar às vezes. Ver "Evento Dexter" em [`PADROES.md`](PADROES.md). O texto abaixo fica como registro e vale para as cenas em que ele só finge.

A ideia do Gabryel: a mesma criatura, com o comportamento mudado. Ele finge o ataque e desiste antes da morte.

| Pergunta | Confirmado nos dados | Hipótese, falta testar |
|---|---|---|
| Pode haver dois Aliens com IA? | Sim: `ChallengeMap2`, onda 10, cria dois e configura o comportamento; a M33 também tem dois | Que o hospital aguente os dois juntos |
| Dá para mudar só o falso? | Os comandos são ligados a um personagem, e o `set_npc` do OpenCAGE altera uma instância sem mexer nas outras | O aprendizado do Alien (truques liberados) parece ser um só para todos |
| Dá para proibir o ataque? | `CMD_ModifyCombatBehaviour` tem `ALLOW_ATTACK`, `ALLOW_MELEE`, `ALLOW_ASSAULT` e outros. O jogo usa essa entidade em humanos | Não achamos o jogo usando isso em um Alien. Pode deixá-lo parado, ou não impedir a morte |

**Caminho recomendado, em duas etapas:**

1. **Roteiro primeiro.** Ele corre até uns 2 m do jogador, para, toca uma animação de ameaça e foge. A IA nunca assume, então é o mais seguro.
2. **IA própria depois**, só se a etapa 1 passar: deixar o falso andar e procurar sozinho, com o ataque proibido. Se ele matar uma vez no teste, volta-se ao roteiro.

`CMD_LaunchMeleeAttack` e `CMD_ForceMeleeAttack` ficam de fora: são o ataque de verdade.

### O verdadeiro longe durante o falso ataque

Só vale para `falso-ataque` e `perseguicao`. Nas cenas distantes, a confusão é desejada.

1. **Antes:** só começar se o verdadeiro estiver nos dutos ou a mais de 25 m (`CHR_IsWithinRange`) e sem perigo no ritmo.
2. **Ao começar:** mandar só ele recuar, com `NPC_WithdrawAlien`. O jogo faz isso em `PODLC_Ripley` e na M32, com o Alien ligado por `TriggerBindCharacter`.
3. **Depois:** `cancel`, uns 10 s após o falso sumir, para ele não reaparecer colado.
4. **Se ele aparecer mesmo assim:** o falso foge na hora, sem prender nem atrasar o jogador.

Falta testar se o recuo é rápido o bastante e se o barulho da cena atrai o verdadeiro. Não usar `force_withdraw_hide`: ele tira o verdadeiro do radar e entregaria a cena.

### Fantasma

Aparecer do nada e sumir. Três meios existem nos dados:

- `spawn_npc` e `despawn_npc`, o mais simples e já usado na `passagem`;
- `hide_npc` e `show_npc`, do próprio composite do Alien;
- `CMD_GoTo` com `move_type` `TELEPORT`, para "pipocar" de um ponto a outro.

Começar pelo primeiro: nasce, fica parado 1 a 2 s (`CMD_Idle`) e some. É a exceção à regra de sumir escondido, então entrega que é o falso; usar pouco e tarde. Falta ver se ele surge inteiro ou com atraso.

### Dançar

Fica para depois, mas não parece inviável: o OpenCAGE tem `import_animation`, que adapta uma animação externa a outro esqueleto. Ninguém testou com o Alien.

## Ordem dos testes no jogo

Do mais barato ao mais incerto. Regras para não travar:

- **Uma pergunta por teste**, com resposta de passou ou falhou. "Mais ou menos" conta como falhou.
- **No máximo duas tentativas**, mudando uma coisa só entre elas. Falhou duas vezes, anota-se o que houve e segue o plano B, sem uma terceira.
- **Um teste que falha não para os outros**, salvo o que a coluna "Trava" diz.
- Antes de cada sessão: backup do nível e "Don't write saves" ligado. No fim, desligar.

| # | Pergunta | Como | Passou se | Plano B após duas falhas | Trava |
|---|---|---|---|---|---|
| 1 | Nosso som toca no jogo? | No nível já gravado, `call_method` `start` em `FC_Som_Absurdo`, perto do contato | Dá para ouvir, e o lado muda ao girar a câmera, 3 de 3 | Trocar o evento por um de `find_spare_sound_events`; se não der, criar um soundbank | Só o som. O resto segue mudo |
| 2 | O Alien aparece, corre e some? | Primeiro `spawn_npc` e `despawn_npc` em `SCENE_ALIEN`, sem montar nada. Depois, `Disparar` na `passagem` | Nasce, cruza e some em até 8 s, 3 de 3, sem sobrar Alien | Nasce, mas não corre: animação com deslocamento no lugar do `CMD_GoTo`. Nem nasce: só radar e som | 3, 4 e 5 |
| 3 | Ele deixa o jogador vivo? | Ficar no caminho e encostar nele, com modo deus; depois, sem | Nenhum ataque em 5 vezes com e 5 sem modo deus | Manter 6 m de distância em todas as cenas e tirar o falso bote | 5, e as cenas de perto |
| 4 | O verdadeiro atrapalha? | Rodar a `passagem` com ele por perto; depois, com `NPC_WithdrawAlien` antes | Ele age normalmente nas cenas de longe; com o recuo, não chega ao jogador durante a cena, 3 de 3 | Fazer cenas de perto só em trechos em que o verdadeiro não existe | Só as cenas de perto |
| 5 | Ele pode ter IA própria? | `CMD_ModifyCombatBehaviour` com o ataque proibido, só no falso | Anda e procura por 5 minutos perto do jogador sem matar, e o verdadeiro ainda mata | Ficar no roteiro, com mais variações | Nada |

**Já dá para entregar algo em qualquer ponto:** com o 1, contatos com som; com o 2, a corrida no corredor; com o 3 e o 4, o falso bote. O 5 é melhoria, não requisito.

Correm em paralelo, sem depender desses: escolher os sons e comparar no radar um ponto que anda (`MoveInTime`) com o Alien real.

**O risco de ficar só no roteiro:** o jogador decora. Por isso cada cena precisa de mais de um corredor, sentido e desfecho, e às vezes não acontece nada.

## Gatilhos naturais do jogo (referência, não padrão)

| Confirmado nos dados | Onde |
|---|---|
| A música muda quando o Alien ataca, procura, faz varredura, percebe o jogador escondido ou volta aos dutos | `Audio_Alien_AI_Monitor` → `Ambient_Music_Script` |
| **Ver o Alien** toca um susto musical: ele precisa estar no alcance e ficar um tempo mínimo na tela, e o susto só rearma depois de um tempo sem vê-lo | `AllowViewconeSting`, `Music_AI_Viewcone` |
| Humanos e androides mudam a música por nível de atenção | `NPC_Highest_Awareness_Monitor` → `MusicTrigger` |
| Entrar em uma área, abrir uma porta ou cumprir objetivo toca música | `PlayerTriggerBox`, `Door_*`, `ObjectiveComplete` |
| A música tem modos de ameaça, furtividade e distância do Alien | `MusicTrigger.rtpc_set_mode` |
| O segundo Alien da M33 tem um susto musical próprio | `TriggerViewCone_2nd Alien` → `2Aliens Stinger` |
| Um Alien nasce, corre até um ponto e some: o mesmo desenho da `passagem` | `PODLC_Ripley`, `Alien_2` |

A equipe de som contou que evitou ligar a música direto à distância, para não entregar a posição do Alien ([entrevista](https://audiotechnology.com/?p=29542)).

**Hipótese:** se o falso Alien altera a distância que a música usa. O composite dele soma 1 ao contador global `Active_Aliens` ao nascer; não sabemos quem lê esse contador.

## Radar: dá para saber qual é o falso?

**Do jeito que está hoje, provavelmente sim.** O contato montado é um ponto parado que some em 6 s, e o radar do jogo só mostra o que se move. Não dá para prometer que ficará impossível distinguir: isso só o teste no fim desta página responde.

| Onde vaza | Correção proposta | Situação |
|---|---|---|
| Ponto parado | `FakePosition` ligado a um `MoveInTime` | O jogo faz isso em `PODLC_Ripley`. Falta comparar com o real |
| Anda em linha reta e atravessa parede | Trechos curtos em sequência, por onde o Alien andaria | `MoveInTime` só tem início e fim |
| Sempre 6 s | Terminar pelo movimento: parar ou sair do alcance | Hipótese: ao parar, o real some do radar |
| `despawn_npc` apaga o ponto em pleno movimento | Parar 2 a 3 s atrás da parede e só então remover | Muda `passagem.json`; não feito |
| Dois pontos para um Alien só | Nas cenas com corpo, nunca usar `MotionTrackerPing`; o personagem já deve aparecer sozinho | A M33 e a M06 precisam escondê-lo de propósito, o que indica isso |
| O falso só corre; o real também anda | Variar entre andar e correr | Hipótese |
| Ponto sem passos nem ruído | Som plausível em parte dos contatos | Falta ouvir |
| Ver o real toca o susto musical; ver o falso talvez não | Dar ao falso um susto igual, com o mesmo tempo mínimo | O susto do jogo vigia um Alien específico |
| **A piada entrega o falso** | Tocar só depois que o ponto sumiu, e nunca com os dois na tela | Entrega depois, não durante |
| O falso some quando o jogador olha | Usar só em `atras`, e raramente | O jogo faz isso na M21 |
| Mesmo lugar em toda partida | Vários pontos e sorteio, inclusive de "nada" | O sorteio já existe |
| **O falso sumia quando o real agia** | Agora termina normalmente | Mudado no `ritmo.json`; falta testar |

O Alien verdadeiro só é tirado do radar por script em momentos especiais (uma sequência da M10 e trechos da M14, por exemplo). Não copiar isso como se fosse o sumiço normal.

**Juntos ou separados.** Por decisão do Gabryel (31/12/2026), o contato falso não some mais quando o Alien verdadeiro começa a caçar. Durante a caçada só não começa outro. O preço aceito é morrer por confiar no ponto errado.

### Teste às cegas

Gravar 20 contatos, 10 de cada, sem piada. Alguém que não conhece o mod diz qual é qual. Perto de 10 acertos, é chute. Com 15 ou mais, há vazamento: perguntar o que entregou.
