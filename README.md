# Sevastopol-Shenanigans

Mods de *Alien: Isolation* (PC) feitos com o [OpenCAGE](https://opencage.co.uk).

O primeiro é o **False Contact**: contatos falsos no Motion Tracker e sons posicionais. Ainda em planejamento, sem versão jogável. O plano está em [PLANO.md](PLANO.md).

## Uso

Requer Windows, Git, o jogo (Epic, Steam ou GOG) e, para instalar mods, o OpenCAGE com a Steam aberta.

```powershell
git clone https://github.com/Gabryel-lima/Sevastopol-Shenanigans.git
cd Sevastopol-Shenanigans
.\setup.cmd
```

O `setup.cmd` (também funciona com dois cliques) acha o jogo, faz o primeiro backup e registra o jogo no OpenCAGE. Deixe o jogo e o OpenCAGE fechados.

`.\mod.cmd help` lista os outros comandos: `status`, `backup`, `restore`, `export`, `install`, `update` e `uninstall`.

A automação foi testada só com jogo e OpenCAGE simulados, ainda não no Windows. Testes: `python3 tests/test_mod.py` (Linux ou macOS, com `pwsh`). O ritmo dos eventos tem uma simulação própria: `python3 tests/test_ritmo.py`.

### Sons

1. Dê dois cliques em `audio.cmd`. Ele cria uma pasta por cena em `mods\false-contact\audio\originais`.
2. Coloque cada som (mp3, ogg, m4a, wav ou vídeo) na pasta da cena dele e rode de novo. Se faltar o `ffmpeg`, ele oferece a instalação pelo winget.
3. Os WAVs saem em `audio\prontos`, nas mesmas pastas: `falso-ataque\fuga\risada.mp3` vira `falso-ataque\fuga\FC_FALSO_ATAQUE_FUGA_RISADA.wav`.

Para usar só um trecho, ponha os segundos no nome: `risada@1.5-3.2.mp3`. Os sons escolhidos ficam fora do Git. Os provisórios, em `audio\provisorios`, foram gerados por síntese para este projeto. Testes: `python3 tests/test_audio.py` (com `pwsh` e `ffmpeg`).

Este repositório não contém arquivos do jogo. Projeto de fã, sem vínculo com a SEGA, a Creative Assembly ou a 20th Century Studios.
