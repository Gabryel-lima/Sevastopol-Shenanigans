# O falso Alien

Um segundo Alien, visível, que assusta e vai embora. O verdadeiro não muda. É a etapa depois do contato no radar.

**Nada daqui rodou no jogo ainda.** Testes adiados pelo Gabryel em 30/12/2026. Fontes: flowgraphs originais embutidos no OpenCAGE (`b8c8ea9`) e tabela de entidades do CathodeLib (`69ef3a8`).

Situações, ordem dos encontros e a análise do radar estão em [`ENCONTROS.md`](ENCONTROS.md).

## O que está confirmado nos dados do jogo

| Precisamos de | O jogo já faz |
|---|---|
| Outro Alien, só de cena, neste nível | `SCENE_ALIEN`, na `M10_E3` (SCI_HOSPITALLOWER): uma caixa o cria, ele toca uma animação, outra caixa o remove |
| Dois Aliens ao mesmo tempo | M33: um mesmo gatilho cria `ABDUCTION_ALIEN` e `ALPHA_ALIEN` |
| Andar até um ponto e sumir | M33: `BETA_WALK_1.succeeded` → `BETA_ALIEN.despawn_npc`. Em `PODLC_Ripley`, o desenho inteiro da `passagem`: `Alien_2` nasce, `CMD_GoTo_2`, some |
| Não aparecer no radar | M33 e `m14_sc07`: `finished_spawning` → `CHR_SetShowInMotionTracker.set_false` |
| Esperar parado e sair do duto | M33, `TUNNEL_ALIEN`: parado e fora do radar, depois `exit_ceiling_vent_6m_fast`; no fim, `enter_ceiling_vent_6m` e some |
| Som preso ao Alien | `BackstagePlayerDetection`: `Sound.object_position` → `npc_reference` |
| Reagir a para onde o jogador olha | `ChallengeMap14`: caixa liga o `TriggerCameraViewCone`, que dispara `enter` |

## O que ainda é hipótese

1. **Que ele nunca mate.** Os comandos têm `override_all_ai`, que pelo nome tira a IA do controle. Falta ver o que acontece no instante entre nascer e começar a correr, e se o jogador encostar nele.
2. Que `PLAYER_ALLY` e `NEVER_AGGRESSIVE` funcionem num Alien. O jogo muda a aliança de Aliens na M33, mas os dados que temos não dizem para qual valor.
3. Que o som acompanhe o Alien em movimento, e não fique onde começou.
4. Que o Alien verdadeiro ignore o falso.

`PREVENT_ALL_ATTACKS` parece a resposta óbvia, mas não é: segundo o código do OpenCAGE, essa opção só tem efeito no **jogador**. Usá-la nele também impediria o Alien verdadeiro de atacar.

## As proteções da cena

A regra é nunca deixar o falso Alien vivo e sem comando, porque aí ele vira um Alien comum.

- Todo comando domina a IA e, ao terminar ou falhar, remove o Alien.
- `FA_Limite` o remove em 8 s, aconteça o que acontecer.
- Checkpoint restaurado e `Cancelar` também o removem.
- Aliança e comportamento calmo são uma segunda barreira, não a principal.
- O caminho passa a pelo menos 6 m da zona do jogador.

## Cena 1: passagem

O jogador entra na zona **e** olha para o corredor; o Alien cruza correndo de um lado ao outro e some atrás da parede. Grafo em [`cenas/passagem.json`](cenas/passagem.json) (20 nós, 43 links; nomes de pinos e parâmetros conferidos). É a primeira porque não usa animação e mantém distância.

### Montagem

1. Fazer backup do nível.
2. Escolher um corredor que cruze a visão do jogador, perto da zona atual. `FA_Alien` (início) e `FA_Destino` ficam **atrás de paredes**, dos dois lados. Conferir os dois pontos com `query_navmesh`, para o Alien (classe 1), e a falta de visão até eles com `raycast`. As posições do JSON são só exemplo.
3. `create_composite` com o JSON, `place_in: "root"` e a posição. `FA_Ponto_Olhado` fica no meio do trecho visível.
4. `FA_Som.sound_event`: `play_alien_attack_lower_pre_movement` (50 m, livre), com o som trocado por `replace_sound` e `level_only`. O banco já é carregado pelo `FC_Banco`.
5. Save & Build, recarregar. Rodar primeiro com o modo deus do Debug Menu; ele protege o teste, não faz parte do mod.

### Testes, em ordem

| # | Fazer | Passa se |
|---|---|---|
| 0 | Antes de montar: no nível original, `call_method` `spawn_npc` em `SCENE_ALIEN` e, no fim, `despawn_npc` | Um Alien de cena aparece e some sob comando |
| 1 | `Disparar` pelo Live Link, de longe | Nasce, corre, some. Anotar a duração |
| 2 | Entrar na zona de costas e depois virar | Só dispara ao olhar |
| 3 | Ouvir com fone enquanto ele cruza | O som vai de um lado ao outro |
| 4 | Ficar no caminho, com modo deus | Ele não ataca. **Se atacar, parar aqui** |
| 5 | Repetir o 4 sem modo deus | O jogador não morre |
| 6 | Restaurar checkpoint com ele na tela | Não sobra Alien |
| 7 | Cena com o Alien verdadeiro por perto | O verdadeiro age normalmente |

**Conflito esperado com o ritmo:** o monitor de perigo do `RITMO.md` usa `CheckAllNPCs`. O falso Alien pode ser contado como ameaça e cancelar a própria cena. Por isso `FA_Passagem` não está ligado ao sorteio; ligar só depois do teste 7, com [`cenas/ligar-passagem.json`](cenas/ligar-passagem.json), como descrito no `RITMO.md`.

### Pinos para o ritmo

- `Armar`: espera até 10 s o jogador olhar para o corredor. Se ele olhar, a cena começa; se não, só emite `Terminou`.
- `Disparar`: começa já, sem conferir o olhar.
- `Desarmar`: impede a cena que ainda espera o olhar; se o Alien já nasceu, não muda nada. `Terminou` sai no prazo do `Armar`.
- `Cancelar`: remove o Alien e desarma. `Terminou` chega em até 18 s, mesmo se nada estava acontecendo.
- `Terminou`: sai no fim de todo `Armar` ou `Disparar` aceito.
- Ao ligar no ritmo, `FA_Zona` fica com `enable_on_reset` desligado.

## Próximas cenas

| Cena (pasta de som) | Como | Falta descobrir |
|---|---|---|
| `duto` | Parado, fora do radar; ao olhar, sai pelo duto e foge | Nome do clipe no `ANIMATION.PAK` (`list_animations`) |
| `falso-ataque/bote` e `/fuga` | Corre até 2 m do jogador, para, toca um clipe de ameaça e foge | O clipe, e o teste 5 aprovado. Não usar `CMD_LaunchMeleeAttack`: é o ataque de verdade |
| `elevador` | Entra, a porta fecha, some lá dentro | Se o Alien anda no elevador. Na M04 o jogo faz isso com um humano |

## Som, ponto de vista e eco

- **Direção e distância** vêm do motor, porque o som é um evento 3D.
- **Eco nas salas:** é o efeito que o Gabryel quer. A frente dos áudios está verificando como o jogo faz isso; o resultado fica em `audio/README.md`.
- **Música:** a cena não mexe nela. O Alien novo pode influenciar a trilha, que reage a Aliens; ouvir no teste 1.
