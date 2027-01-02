# Ambientes de teste

Receitas dos níveis-laboratório do mod. O repositório guarda só a receita: os arquivos do nível são do jogo e ficam no PC.

| Ambiente | Para que serve | Receita |
|---|---|---|
| `FC_TESTE` | Evento Dexter no saguão e perseguição no corredor de 36 m do hospital | [`fc_teste.json`](fc_teste.json) |

Com o OpenCAGE aberto e o jogo fechado:

```powershell
python mods\false-contact\ambientes\montar.py conferir mods\false-contact\ambientes\fc_teste.json --opencage "<pasta do OpenCAGE>"
```

- `conferir` só lê: compara o nível aberto com a receita. Rodar antes de cada commit que mude o ambiente.
- `montar` recria do zero e pede `--sons` com a pasta dos WAV já nivelados. Faça backup antes, porque ele mexe no `MAIN.PKG` e no `LEVEL_TEXT_DATABASES.XML`. **Ainda não foi testado:** a `FC_TESTE` atual foi montada em passos separados.
- `curva` na receita de um som: depois de montar, com o jogo fechado, rodar `curva.py` no `LEVEL_SOUND_OVERRIDE.PCK` do nível com esses valores. O `montar` e o `conferir` ainda não fazem nem verificam isso.
- `volume.py` sobe um WAV mono com limitador, com teto de -1 dBFS.
- A origem precisa ser o hospital já com o contato falso ([`MONTAGEM.md`](../MONTAGEM.md)), porque é ele que carrega o banco do som.

Só do teste, não levar para a campanha: começo do jogador, bateria que quase não gasta, ponto de volta e esperas curtas da cena.
