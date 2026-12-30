# Montagem no nível do hospital

Estado em 30/12/2026, no PC do Gabryel (OpenCAGE 1.0.0.0, jogo da Epic). O nível foi gravado com Save & Build. **O contato montado ainda não foi visto nem ouvido no jogo.**

## O que está no nível

- Nível: `PRODUCTION/SCI_HOSPITALLOWER`. Já usa um `MotionTrackerPing` original, na M10.
- Composite `FalseContact\\FC_Contato_Falso`, feito do `ritmo.json`, na raiz do nível em `[63.96, -0.5, -12.5]`. Aberto direto pelo OpenCAGE, o jogo começa em `[63.96, -0.48, -8.17]`, de frente para a zona.
- Contato em `[60.9, 0.5, -24.1]`: 12 m à frente da zona, com piso embaixo e parede no meio (conferido com `raycast`).
- Valores de teste: só a saída 4 (ping e som plausível), espera de 5 s.

## Sons

`FC_Banco` carrega `M11_pt1_SCI_AndroidLab_Lower`, um banco do jogo com eventos 3D que este nível não usa. O áudio é trocado só neste nível (`replace_sound` com `level_only`, em `WORLD/LEVEL_SOUND_OVERRIDE.PCK`), sem criar soundbank e sem mexer nos sons gerais.

| Evento | Alcance | Uso agora |
|---|---|---|
| `play_computer_android_comms_on_left` | 30 m | `FC_Som_Plausivel`: FC_TEST_01, batidas em duto |
| `play_computer_android_comms_off_left` | 30 m | `FC_Som_Absurdo`: FC_TEST_05, buzina |
| `play_computer_android_comms_on_right` | 30 m | livre |
| `play_computer_android_comms_off_right` | 30 m | livre |
| `play_alien_attack_lower_pre_movement` | 50 m | livre |

Trocar um som é repetir o `replace_sound` com outro WAV. Os eventos de `Dynamic_Load` não servem: cada nível carrega o seu.

## Confirmado no jogo

- O nível original abre pelo OpenCAGE e o Live Link conecta.
- `start_ping` do ping original da M10 é aceito com o jogo rodando. A aparência no radar não foi vista.

## Falta

1. Ver o contato no radar e ouvir o som. A primeira abertura depois da gravação ficou em tela preta, pausada por "system UI", com uma janela de login do Windows na frente. A causa não está confirmada.
2. Os testes de checkpoint e de perigo do `RITMO.md`.
3. Antes de jogar de verdade, desligar "Don't write saves" e abrir o jogo uma vez pelo OpenCAGE.

O OpenCAGE descartou 16 aliases da raiz do nível ao gravar. Ele os marca como `unresolved`: apontavam para entidades que não existem.
