# Áudio

`audio.cmd` converte o que estiver em `originais/` para WAV mono, 48 kHz, PCM de 16 bits, em `prontos/`. `originais/` está no Git, por decisão do Gabryel; `prontos/`, não. Os MP3 foram guardados sem os metadados, que traziam dados do celular de quem os criou; o som é idêntico.

## Cenas

Cada esquete tem uma pasta e, se tiver mais de um momento, uma subpasta por momento: `falso-ataque/bote`, `falso-ataque/fuga`. A lista fica em `cenas.json`; para criar uma cena, acrescente uma linha e rode `audio.cmd`. Som fora das cenas da lista é convertido, com aviso.

`segundos` é a duração máxima sugerida; acima dela, `audio.cmd` avisa, mas converte. Os valores são estimativas, porque nenhuma cena do falso Alien rodou no jogo ainda.

**Um som por cena.** Nada é sorteado: cada pasta corresponde a um som no jogo. Para guardar outros candidatos na mesma pasta, comece o nome com `_` (`_risada2.mp3`). Com dois sem `_`, `audio.cmd` converte os dois, avisa e deixa a cena fora de `trocas.json`.

Em `cenas.json`, `grafo` e `entidade` dizem quem toca o som, e `evento`, qual som do jogo ele substitui:

| Pasta | Quem toca | Situação |
|---|---|---|
| `radar/plausivel` | `FC_Som_Plausivel` | No nível, com som provisório; ninguém ouviu |
| `radar/absurdo` | `FC_Som_Absurdo` | No nível, com som provisório; ninguém ouviu |
| `passagem` | `FA_Som` | Grafo pronto, fora do jogo |
| `falso-ataque/bote`, `falso-ataque/fuga`, `elevador`, `duto`, `atras`, `perseguicao`, `acima`, `fantasma` | Ninguém ainda | Só a pasta: falta o grafo e reservar o evento |

Faltam eventos: das oito pastas sem grafo, só duas cabem nos eventos livres do [`MONTAGEM.md`](../MONTAGEM.md). Para achar mais, usar a ferramenta `find_spare_sound_events` do OpenCAGE, no PC do jogo, ou criar um soundbank.

Sons ainda sem cena ficam em `originais/_para-ouvir`. Não rode `audio.cmd` com eles lá: o `_` só vale para nome de arquivo, e ele converteria todos.

`prontos/trocas.json` traz, por cena, os argumentos do `replace_sound`.

## Como o som entra no jogo

1. **Trocar um evento existente (usado hoje).** `replace_sound` do MCP, com `level_only`, põe o WAV no lugar de um evento 3D do jogo que o nível não usa, só naquele nível. É automatizável. O nome do evento continua sendo o do jogo.
2. **Criar um soundbank.** Permite nomes próprios (`FC_...`), mas exige a janela New Soundbank: nenhuma ferramenta do MCP cria o banco a partir de WAVs.

O caminho 1 foi aceito pelo OpenCAGE no PC do Gabryel em 30/12/2026, com `FC_TEST_01` e `FC_TEST_05`. Os sons ainda não foram ouvidos no jogo.

## Eco nas salas

**Regra prática: escolher sons secos, sem eco nem música de fundo gravados.** O eco deve vir do jogo. Eco gravado seria igual em todo lugar e se somaria ao da sala.

Confirmado:
- O jogo tem reverberação por ambiente. O nível é dividido em espaços, e isso define qual reverberação vale em cada um ([documentação do OpenCAGE](https://opencage.co.uk/docs/save-and-build/), [entrevista com a equipe de som](https://audiotechnology.com/?p=29542)). Há 20 tipos, como `roomverb_vent`, `roomverb_large_room` e `roomverb_corridor`, escolhidos em `reverb_name` do `SoundEnvironmentMarker` (`SoundEnvironmentData.cs`).
- O `replace_sound` troca só o áudio. A configuração do evento no banco, onde ficam os envios de reverberação, é copiada sem mudança (`WwiseMediaInjector.cs`).

Provável, falta ouvir no jogo:
- O som trocado recebe o eco da sala, se o evento original recebia. Não verificamos se os eventos `play_computer_android_comms_*` recebem.
- Não sabemos se vale a sala de onde sai o som ou a do jogador.

Teste: tocar `FC_TEST_05`, que é seco, em uma sala grande e em um duto. Se soar igual, trocar por um evento que receba eco. Gravar o eco no WAV fica como último recurso, um arquivo por cena.

## Confirmado no código do OpenCAGE (`b8c8ea9`)

- O importador aceita PCM sem compressão ou float, de 8 a 192 kHz e até 8 canais, e recusa WAV comprimido (`WaveFile.cs`).
- Num soundbank novo, o nome do evento só pode ter letras sem acento, números e `_`, e não pode repetir um nome do jogo. O alcance e o 3D vêm do som escolhido em "Sounds like" (`LevelSoundBankDialog.cs`).

## Testes do `audio.cmd`

Passou em Linux com PowerShell 7 e ffmpeg reais. Falta rodar no Windows, com PowerShell 5.1.
