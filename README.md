# Sevastopol-Shenanigans

Mods de *Alien: Isolation* (PC) feitos com o [OpenCAGE](https://opencage.co.uk).

O primeiro é o **False Contact**: contatos falsos no Motion Tracker e sons posicionais. Em construção, sem versão para instalar. Por onde continuar: [ROTEIRO.md](ROTEIRO.md). O plano está em [PLANO.md](PLANO.md).

## Estado em 30/12/2026

| Parte | No jogo |
|---|---|
| Contato falso no radar ([montagem](mods/false-contact/MONTAGEM.md), [ritmo](mods/false-contact/RITMO.md)) | Aparece e some; a trava e a espera funcionam |
| Disparo pelo olhar do jogador | Gravado no nível, **não testado** |
| Sons e eco das salas ([áudio](mods/false-contact/audio/README.md)) | O registro mostra o som tocando; **ninguém ouviu ainda** |
| Morrer ou recarregar com o contato ativo | **Não testado** |
| Parar quando o Alien percebe o jogador | **Não testado** |
| Falso Alien visível ([cenas](mods/false-contact/CENAS.md)) | **Não testado**; só desenhado e simulado |

## Uso

Requer Windows, Git, o jogo (Epic, Steam ou GOG) e, para instalar mods, o OpenCAGE com a Steam aberta.

```powershell
git clone https://github.com/Gabryel-lima/Sevastopol-Shenanigans.git
cd Sevastopol-Shenanigans
.\setup.cmd
```

O `setup.cmd` (também funciona com dois cliques) acha o jogo, faz o primeiro backup e registra o jogo no OpenCAGE. Deixe o jogo e o OpenCAGE fechados.

### Instalar os mods

Ainda não há pacote para instalar: o instalador avisa isso e para. Quando houver, com o jogo fechado e a Steam aberta:

| Dois cliques em | Faz |
|---|---|
| `install.cmd` | Instala. Com mais de um mod, mostra a lista para escolher um, vários ou todos |
| `mods\<mod>\install.cmd` | Instala só aquele mod |
| `uninstall.cmd`, nos mesmos lugares | Remove; os outros mods continuam |

Pelo terminal: `.\mod.cmd install -Mod false-contact,outro-mod`, ou `-Mod todos`.

O jogo é procurado nas lojas, depois nas pastas de costume de cada disco e, por fim, nos discos inteiros. A pasta achada fica em `config.local.json`, fora do Git. `.\mod.cmd find` procura de novo e só mostra onde está. Para apontar na mão: `-GamePath "D:\pasta do jogo"`.

Para criar outro mod, faça uma pasta em `mods` com um `mod.json` e copie para ela o `install.cmd` e o `uninstall.cmd` do `false-contact`, sem mudar nada: eles usam o nome da pasta.

`.\mod.cmd help` lista os outros comandos: `status`, `backup`, `restore`, `export` e `update`.

No Windows, só `setup` e `backup` foram testados com o jogo real; o resto, inclusive os instaladores e a busca nova, só com jogo e OpenCAGE simulados no Linux. Testes: `python3 tests/test_mod.py` (Linux ou macOS, com `pwsh`). O ritmo e as cenas têm simulações próprias: `test_ritmo.py`, `test_cenas.py` e `test_conjunto.py`, na mesma pasta. `test_pinos.py` confere os nomes de nós e pinos com um clone do CathodeLib (instruções no arquivo).

### Sons

1. Dê dois cliques em `audio.cmd`. Ele cria uma pasta por cena em `mods\false-contact\audio\originais`.
2. Coloque cada som (mp3, ogg, m4a, wav ou vídeo) na pasta da cena dele e rode de novo. Se faltar o `ffmpeg`, ele oferece a instalação pelo winget.
3. Os WAVs saem em `audio\prontos`, nas mesmas pastas: `falso-ataque\fuga\risada.mp3` vira `falso-ataque\fuga\FC_FALSO_ATAQUE_FUGA_RISADA.wav`.

Entra no jogo um som por cena. Para guardar outros na mesma pasta, comece o nome com `_`.

Para usar só um trecho, ponha os segundos no nome: `risada@1.5-3.2.mp3`. Os sons escolhidos ficam em `audio\originais`, no Git; os direitos são dos respectivos autores. Os WAVs gerados não entram. Os provisórios, em `audio\provisorios`, foram gerados por síntese para este projeto. Testes: `python3 tests/test_audio.py` (com `pwsh` e `ffmpeg`).

Este repositório não contém arquivos do jogo. Projeto de fã, sem vínculo com a SEGA, a Creative Assembly ou a 20th Century Studios.
