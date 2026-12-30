# Áudio

`audio.cmd` converte o que estiver em `originais/` para WAV mono, 48 kHz, PCM de 16 bits, em `prontos/`. As duas pastas ficam fora do Git.

## Cenas

Cada esquete tem uma pasta e, se tiver mais de um momento, uma subpasta por momento: `falso-ataque/bote`, `falso-ataque/fuga`. A lista fica em `cenas.json`; para criar uma cena, acrescente uma linha e rode `audio.cmd`. Vários sons na mesma pasta são alternativas para o mesmo momento. Som fora das cenas da lista é convertido, com aviso.

`segundos` é a duração máxima sugerida; acima dela, `audio.cmd` avisa, mas converte. Os valores são estimativas, porque nenhuma cena do falso Alien rodou no jogo ainda.

## Como o som entra no jogo

1. **Trocar um evento existente (usado hoje).** `replace_sound` do MCP, com `level_only`, põe o WAV no lugar de um evento 3D do jogo que o nível não usa, só naquele nível. É automatizável. O nome do evento continua sendo o do jogo.
2. **Criar um soundbank.** Permite nomes próprios (`FC_...`), mas exige a janela New Soundbank: nenhuma ferramenta do MCP cria o banco a partir de WAVs.

O caminho 1 foi aceito pelo OpenCAGE no PC do Gabryel em 30/12/2026, com `FC_TEST_01` e `FC_TEST_05`. Os sons ainda não foram ouvidos no jogo.

## Confirmado no código do OpenCAGE (`b8c8ea9`)

- O importador aceita PCM sem compressão ou float, de 8 a 192 kHz e até 8 canais, e recusa WAV comprimido (`WaveFile.cs`).
- Num soundbank novo, o nome do evento só pode ter letras sem acento, números e `_`, e não pode repetir um nome do jogo. O alcance e o 3D vêm do som escolhido em "Sounds like" (`LevelSoundBankDialog.cs`).

## Testes do `audio.cmd`

Passou em Linux com PowerShell 7 e ffmpeg reais. Falta rodar no Windows, com PowerShell 5.1.
