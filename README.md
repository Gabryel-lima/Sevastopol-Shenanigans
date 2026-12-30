# Sevastopol-Shenanigans

Mods de *Alien: Isolation* (PC) feitos com o [OpenCAGE](https://opencage.co.uk).

O primeiro é o **False Contact**: contatos falsos no Motion Tracker e sons posicionais. Ainda em planejamento, sem versão jogável. O plano está em [PLANO.md](PLANO.md).

## Uso

Requer Windows, Git, o jogo (Epic, Steam ou GOG) e, para instalar mods, o OpenCAGE com a Steam aberta.

```powershell
git clone https://github.com/Gabryel-lima/Sevastopol-Shenanigans.git
cd Sevastopol-Shenanigans
.\mod.cmd status
.\mod.cmd backup
```

`.\mod.cmd help` lista os outros comandos: `restore`, `export`, `install`, `update` e `uninstall`.

A automação foi testada só com jogo e OpenCAGE simulados, ainda não no Windows. Testes: `python3 tests/test_mod.py` (Linux ou macOS, com `pwsh`).

Este repositório não contém arquivos do jogo. Projeto de fã, sem vínculo com a SEGA, a Creative Assembly ou a 20th Century Studios.
