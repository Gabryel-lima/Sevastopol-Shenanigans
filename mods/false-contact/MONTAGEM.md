# Montagem no nível do hospital

Estado em 30/12/2026, no PC do Gabryel (OpenCAGE 1.0.0.0, jogo da Epic). O nível foi gravado com Save & Build. O contato foi visto no radar do jogo. **O som ainda não foi confirmado de ouvido.**

## O que está no nível

- Nível: `PRODUCTION/SCI_HOSPITALLOWER`. Já usa um `MotionTrackerPing` original, na M10.
- Composite `FalseContact\\FC_Contato_Falso`, feito do `ritmo.json`, na raiz do nível em `[63.96, -0.5, -12.5]`. Aberto direto pelo OpenCAGE, o jogo começa em `[63.96, -0.48, -8.17]`, de frente para a zona.
- Contato em `[60.9, 0.5, -24.1]`: 12 m à frente da zona, com piso embaixo e parede no meio (conferido com `raycast`).
- Valores de teste: saída 4 (ping e som plausível) com peso 1, saídas 1, 2, 3 e 5 com 0,0001, espera de 5 s. Antes de distribuir, voltar aos valores do `ritmo.json`.

## Disparo pelo olhar (gravado, ainda não testado no jogo)

`FC_Zona.on_entered` não aciona mais o Portão direto. Agora liga `FC_Olhar` (`TriggerCameraViewCone`, alvo em `FC_Contato`, elipse 0,6 x 1,0, sem considerar paredes), e `FC_Olhar.enter` aciona o Portão. Sair da zona ou desligá-la para `FC_Olhar`. O jogo original usa o mesmo desenho, por exemplo na M04. Os testes abaixo foram feitos antes, com o disparo só pela zona. Backup dessa versão: `20261230-170636-119-manual`.

## Sons

`FC_Banco` carrega `M11_pt1_SCI_AndroidLab_Lower`, um banco do jogo com eventos 3D que este nível não usa. O áudio é trocado só neste nível (`replace_sound` com `level_only`, em `WORLD/LEVEL_SOUND_OVERRIDE.PCK`), sem criar soundbank e sem mexer nos sons gerais.

| Evento | Alcance | Uso agora |
|---|---|---|
| `play_computer_android_comms_on_left` | 30 m | `FC_Som_Plausivel`: FC_TEST_01, batidas em duto |
| `play_computer_android_comms_off_left` | 30 m | `FC_Som_Absurdo`: FC_TEST_05, buzina |
| `play_computer_android_comms_on_right` | 30 m | livre |
| `play_computer_android_comms_off_right` | 30 m | livre |
| `play_alien_attack_lower_pre_movement` | 50 m | livre |

Trocar um som é repetir o `replace_sound` com outro WAV; `audio.cmd` deixa os argumentos prontos em `audio/prontos/trocas.json`. Usar `variations: "all"`: sem isso só a variação 0 troca, e as outras do evento original continuam tocando (`McpAnimationAssetTools.cs`). Conferir com `describe_sound_event` se os eventos já trocados têm mais de uma. Os eventos de `Dynamic_Load` não servem: cada nível carrega o seu.

## Pesos do sorteio: nunca usar zero no meio

Medido no jogo com 4 disparos por caso (`TriggerWeightedRandom`, saídas 1 a 5):

| Pesos | Resultado |
|---|---|
| 0; 0; 0; 1; 0 | nenhuma saída |
| 0; 0,0001; 0,0001; 1; 0,0001 | nenhuma saída |
| 0,0001; 0; 0; 1; 0 | sempre a saída 1 |
| 0,0001; 0,0001; 0; 1; 0,0001 | sempre a saída 1 |
| 0,0001; 0,0001; 0,0001; 1; 0 | sempre a saída 4 |

Os cinco casos combinam com uma regra: o sorteio ignora tudo a partir do primeiro peso zero. A regra é deduzida, não documentada. Com a saída 1 em zero nada saía, a espera nunca começava e a trava ficava fechada depois da primeira entrada. Para isolar uma saída, usar 0,0001 nas outras. Os pesos normais do `ritmo.json` não têm zero e sortearam as saídas 1 a 4 em 10 disparos.

## Testes do `RITMO.md`

| # | Resultado |
|---|---|
| 1 | Passou. O ponto aparece no radar com `start_ping` e some com `stop_ping`, cerca de 6 s depois. O registro mostra o som começando e terminando. |
| 2 | Passou para nova entrada durante o contato: a trava recusa. |
| 3 | Passou. Depois da espera, a entrada seguinte gera novo contato. |
| 4 | Não testado. O jogo aberto direto no nível não tem checkpoint na memória. Um salto para o checkpoint `Entry` com o contato ativo recolocou o jogador, mas `FC_Restaurado` não disparou no registro e o ping só parou pelo próprio tempo. Não prova o que acontece ao morrer e recarregar. |
| 5 | Não testado. |
| 6 | Parcial. Com `FC_Perigo` ligado à mão, ping e sons param na hora, e uma nova entrada é barrada. Não havia inimigo no nível, então não se sabe se `NPC_Highest_Awareness_Monitor` percebe o Alien. |
| 7 | Passou, disparando o sorteio direto: o som absurdo começou só na primeira vez. |

## Para testar

- Aberto direto pelo OpenCAGE, o jogador não tem o Motion Tracker. Chamar `trigger` em `WEAPON_GiveToPlayer_4`, na instância `Debug_Loadout_1` de `MISSIONS_HospitalLower_1`, entrega o aparelho só naquela sessão.
- O jogo pausa ao perder o foco. A tela preta da primeira abertura era isso.
- "Don't write saves" foi desligado em 30/12/2026 e conferido no jogo (`dont_write_saves=0`).

## Eco das salas

O nível já tem 39 `SoundEnvironmentMarker`, que definem a reverberação por ambiente (`roomverb_small_room`, `roomverb_corridor`, `roomverb_Vent` e outros). Falta ouvir se os nossos sons recebem esse eco. Por isso, os áudios devem chegar secos, sem eco gravado.

## Onde retomar

**A ordem que vale agora está em "Ordem dos testes no jogo", no [`ENCONTROS.md`](ENCONTROS.md).** A lista abaixo guarda os detalhes de preparo.

Testes adiados pelo Gabryel em 30/12/2026. O jogo voltou a poder gravar saves; ligar "Don't write saves" antes de testar e desligar no fim.

1. Entregar o Motion Tracker (ver "Para testar") e conferir o disparo pelo olhar: de costas nada, virando para a porta dispara, e repete depois da espera.
2. Confirmar o som e o eco de ouvido, com o Gabryel jogando.
3. Teste 0 do [`CENAS.md`](CENAS.md): `spawn_npc` e `despawn_npc` em `SCENE_ALIEN`, com modo deus.
4. Testes 4, 5 e 6 do `RITMO.md`. No 4, anotar se `FC_Restaurado` dispara ao morrer e recarregar.
5. Trocar pelos áudios escolhidos e voltar aos pesos e à espera do `ritmo.json`.
6. Só depois, o `ritmo.json` atual (33 nós, 70 links), que ainda não rodou no jogo. O nível tem a versão anterior, de 21 nós, mais o `FC_Olhar` posto à mão; o JSON agora já traz o `FC_Olhar`. Manter posição, sons e banco.

Para voltar o nível ao original: backup `20261230-163258-652-manual`.

O OpenCAGE descartou 16 aliases da raiz do nível ao gravar. Ele os marca como `unresolved`: apontavam para entidades que não existem.
