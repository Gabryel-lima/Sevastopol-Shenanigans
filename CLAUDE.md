# Sevastopol-Shenanigans

Mods de *Alien: Isolation* (cópia da Epic, Windows) com o OpenCAGE. Responder em português.
Ler `ROTEIRO.md` primeiro: decisões, próximo passo e perguntas em aberto. Depois `PLANO.md`: evidências, riscos e fases. Uso da automação no `README.md`.

## Estado
- Fase 0 (ambiente): feita em 30/12/2026 no PC do Gabryel (Epic, reconhecida como `EPIC_GAMES_STORE`).
- Contato falso montado e gravado em `PRODUCTION/SCI_HOSPITALLOWER`, visto no radar do jogo; som ainda não confirmado de ouvido. Detalhes e próximo passo: `mods/false-contact/MONTAGEM.md`.

## Regras
- Não alterar arquivos do jogo sem backup e sem o usuário saber. Não apagar backups. Não patchear o `AI.exe` por conta própria.
- Não inventar entidades, pinos ou caminhos: conferir na documentação (opencage.co.uk/docs) ou no código do OpenCAGE/CathodeLib. Separar o que foi confirmado do que é suposição.
- Não abrir nem salvar níveis no OpenCAGE com o jogo usando os mesmos arquivos.
- O repositório é público: nada de arquivos do jogo, inclusive dentro de `.omp`. Exceção para áudio: o Gabryel autorizou versionar aqui os áudios de meme que ele escolheu (31/12/2026), sabendo que o repositório é público. Não incluir gravação pessoal ou privada.
- Todo áudio é nivelado antes de entrar no jogo (regra do Gabryel, 31/12/2026): mesmo volume percebido (LUFS) do som original que ele substitui, até 3 dB acima se for para se destacar, e pico máximo de -3 dBFS. Áudio que já vem estourado é abaixado, nunca aumentado. O volume das opções do jogo deve agir por cima, porque o evento continua o mesmo; falta confirmar no jogo.
- Todo ambiente de teste é versionado como receita em `mods/false-contact/ambientes/` (regra do Gabryel, 31/12/2026): parâmetros, peças e script que o recria, nunca os arquivos do jogo. Mudou o nível de teste, atualizar a receita no mesmo commit e rodar `montar.py conferir`. Manter também a cópia local no PC.
- Nos ambientes de teste de encontro com o Alien, a bateria da lanterna fica sempre cheia e o radar sempre disponível, mesmo com vários eventos no mesmo mapa (regra do Gabryel, 31/12/2026).
- Pedir ao usuário uma ação manual por vez.
- Git: uma única branch por sessão e um único PR para a `main`.
- Merge na `main` sem pedir, depois de revisar o diff e passar os testes (autorizado pelo Gabryel em 30/12/2026). Não fazer merge com teste falhando, arquivo do jogo ou gravação pessoal. A documentação precisa dizer o que não foi testado no jogo.

## Técnica
- A busca do jogo fica só no `Find-Game.ps1` (mesmo algoritmo do TurboTraffic-IV). Mod novo: pasta em `mods/` com `mod.json` e os mesmos `install.cmd` e `uninstall.cmd` do `false-contact`.
- `mod.ps1` e `Find-Game.ps1` precisam rodar no Windows PowerShell 5.1: UTF-8 com BOM, sem `??`, `&&` ou operador ternário.
- Testes: `python3 tests/test_mod.py` (Linux ou macOS, com `pwsh`; usam jogo e OpenCAGE falsos; inclui `Find-Game.Tests.ps1`, que também roda sozinho no Windows), `test_audio.py` (`pwsh` e `ffmpeg`), `test_ritmo.py`, `test_cenas.py` e `test_conjunto.py` (simulações), `test_pinos.py` (nomes de pinos; exige `CATHODELIB=<clone do CathodeLib>`).
- Com o OpenCAGE instalado: `claude mcp add opencage -- "<pasta do OpenCAGE>\OpenCAGE.MCP.exe"`.
