# False Contact: revisão técnica e plano (v0.2)

Base: documentação oficial (opencage.co.uk/docs) e código público de `MattFiler/OpenCAGE` (commit `b8c8ea9`, 29/10/2026) e `OpenCAGE/CathodeLib` (`69ef3a8`, 24/10/2026), lidos em 30/12/2026.
O que já foi testado no jogo está em `mods/false-contact/MONTAGEM.md`. "CONFIRMADO" abaixo significa "consta na documentação ou no código", não "funciona na sua máquina".

## 1. Auditoria das afirmações do brief

| Afirmação | Classe | Evidência / correção |
|---|---|---|
| Compatibilidade com a Epic é incerta | **REFUTADO** | A documentação lista `EPIC_GAMES_STORE` entre as versões detectadas. O código tem patches, Live Link e hashes para ela. Falta só ver se o *seu* build é o esperado. |
| OpenCAGE exige o jogo na Steam | **REFUTADO** | Exige a **Steam aberta e logada** (o OpenCAGE é um app da Steam). O jogo pode ser o da Epic: aponta-se o `AI.exe`. |
| "Nunca aplicar patch no executável" | **INCOMPATÍVEL com a ferramenta** | O Launch Game altera o `AI.exe`. A regra viável é: nenhum patch *nosso*, e cópia limpa do `AI.exe` guardada fora do jogo. |
| Backup Manager basta como backup | **REFUTADO** | Cobre só a pasta do nível em `DATA/ENV`, e por padrão grava em `DATA/MODTOOLS/BACKUPS`, dentro do próprio jogo. Não cobre `AI.exe`, sons globais, configs nem saves. |
| `MotionTrackerPing` tem `FakePosition`, `start_ping`, `stop_ping` | **CONFIRMADO** | Documentação e tabela de entidades. É *tudo* que se sabe: nada descreve o comportamento. |
| O ping falso aparece no radar como contato comum | **CONFIRMADO no jogo** | O jogo original já usa `MotionTrackerPing` assim, por exemplo na M10 e na M25 (ver `mods/false-contact/RITMO.md`). O ponto foi visto no radar em 30/12/2026. |
| `PlayerTriggerBox`, `LogicOnce`, `LogicDelay`, `TriggerSwitch` | **CONFIRMADO** | Existem com os pinos citados. Há opções melhores, ver seção 3. |
| `VariableString` *pode* alimentar o `SoundLoadBank` | **Impreciso** | É *necessário* ligar. Segundo o código do editor, o jogo não lê o nome digitado direto em `sound_bank`. |
| Soundbank próprio, sem Wwise, herdando áudio 3D | **CONFIRMADO** | Com restrição: o banco pertence a **um nível**. Usar em 10 níveis exige criá-lo 10 vezes. |
| Doppler dinâmico | **DESCONHECIDO** | Nenhuma menção na documentação nem no código. Isso não prova ausência: o motor do jogo não é aberto. |

## 2. O que o brief não considerou

1. **Live Link.** Edições de script chegam ao jogo rodando, e qualquer método pode ser disparado pelo editor. Dá para testar `start_ping` sem gatilho, sem áudio e sem salvar o nível. Limite: um Composite *novo* só entra após salvar e recarregar, então o teste vai num Composite já existente (a raiz do nível).
2. **Servidor MCP oficial.** O OpenCAGE traz o `OpenCAGE.MCP.exe`. Um Claude Code *no seu Windows* pode abrir níveis, buscar exemplos, criar entidades, ligar pinos e ler o estado do jogo. Isso substitui a ideia do "Colab Worker" e boa parte dos screenshots.
3. **Mod Manager (`.omp`).** Já existe formato de distribuição, com instalar, remover e combinar mods. Mods feitos na Epic funcionam em Steam e GOG.
4. **"Don't write saves" persiste.** A opção protege seus saves nos testes, mas continua valendo ao abrir o jogo pela Epic. Antes de jogar de verdade, inicie uma vez pelo OpenCAGE com ela desmarcada.
5. **"Verify" da Epic** restaura arquivos originais: serve como reversão, mas também desfaz o mod.
6. **Tensão de design.** O jogador usa o radar para decidir se vive ou morre. Falsos positivos demais o ensinam a ignorá-lo, o que destrói o terror em vez de somar humor. E um meme só é ambíguo na primeira vez. Hipótese a testar: contatos falsos raros, som plausível primeiro e o absurdo como desfecho.

## 3. Arquitetura da V0.1

Um único Composite. Os nomes de entidades e pinos são confirmados; o comportamento em conjunto é PROVÁVEL.

```
PlayerTriggerBox.on_entered ─► LogicOnce.trigger
LogicOnce.on_success ─┬─► Sound.start
                      ├─► MotionTrackerPing.start_ping
                      └─► TriggerDelay.trigger          (Sec = duração)
TriggerDelay.delayed_trigger ─► MotionTrackerPing.stop_ping

no carregamento: VariableString ─► SoundLoadBank.sound_bank   (trigger_via_pin = false)
posição do ping: MotionTrackerPing.FakePosition
```

- `LogicOnce` já impede repetição. Cooldown (fase posterior): um segundo `TriggerDelay` ligado a `LogicOnce.reset`.
- Pinos aceitam atraso próprio (F1 sobre o pino), o que pode dispensar entidades de atraso.
- Pesos aleatórios: usar **`TriggerWeightedRandom`** (10 saídas, `Weighting_01..10`, `allow_same_pin_in_succession`), não `TriggerSwitch.Random`, que não tem pesos. Atende quase toda a seção 6 do brief: pesos num só lugar e sem repetição imediata. O "nada acontece" precisa de link para a espera, senão a trava não reabre. Desenho completo em `mods/false-contact/RITMO.md`.

## 4. Matriz de viabilidade

| Recurso | Evidência | Risco | Próximo teste |
|---|---|---|---|
| OpenCAGE + Epic | Documentação e código | Baixo | Registrar a instalação |
| Ping falso | Visto no radar do jogo | Médio | Morrer e recarregar com o contato ativo |
| Soundbank próprio | Passo a passo oficial | Baixo | Um WAV mono curto |
| Áudio 3D | Herdado do som de referência | Baixo/Médio | Ouvir de 3 distâncias e 2 lados |
| Gatilho e repetição | Entidades documentadas | Baixo | Entrar, sair e reentrar |
| Pesos aleatórios | `TriggerWeightedRandom` | Baixo | Só após a V0.1 |
| Aparição visual | O jogo já cria Aliens de cena; desenho em `mods/false-contact/CENAS.md` | Médio: aparecer, sumir e matar confirmados no evento Dexter; correr de um ponto a outro é hipótese | Cena `passagem` |
| Doppler dinâmico | Nenhuma | Alto | Adiado |

## 5. Fases

O brief testa áudio antes do radar. **Inverti**: áudio tem receita oficial, o ping não. Se o ping não funcionar, o conceito muda, e é melhor saber antes de produzir sons.

| Fase | Trabalho | Passa quando |
|---|---|---|
| **0. Ambiente** | Jogo limpo abre; registrar no OpenCAGE; cópia externa de `AI.exe`, saves e nível; backup do nível; conectar o MCP | Um nível abre no editor **e** no jogo pelo Launch Game, e uma restauração foi testada |
| **1. Ping** | Procurar usos reais de `MotionTrackerPing` em todos os níveis; criar um por Live Link num nível em que o jogador já tenha o radar | Sabemos se aparece, onde, por quanto tempo, e se `stop_ping` o remove |
| **2. Áudio** | Soundbank com um evento `FC_TEST_01`, `SoundLoadBank`, `Sound` | Toca na posição certa, também após recarregar |
| **3. Integração** | O grafo da seção 3 | 10 execuções, incluindo morte, checkpoint e recarga, sem ping preso nem disparo duplo |
| **4. Pacote** | Exportar `.omp`, remover, reinstalar | O jogo volta ao original e o mod volta a funcionar |
| **5. Ritmo** | Cooldown, pesos, 3 a 5 eventos | Teste com alguém que não conhece o mod |

**Se a fase 1 falhar:** investigar `CHR_SetShowInMotionTracker` (exige um personagem real, portanto muda o escopo) ou seguir só com áudio posicional.

Perguntas da fase 1: posição fixa no mundo ou relativa? Aparece fora do alcance do radar? Emite o bipe? O Alien reage? Sobrevive a checkpoint? Dois pings coexistem?

## 6. Organização

A árvore do brief tem mais de 20 pastas para zero mods. `shared/` só faz sentido quando um segundo mod precisar de algo.

```
sevastopol-shenanigans/
├── PLANO.md            este documento
├── mod.cmd / mod.ps1   automação (seção 8)
├── Find-Game.ps1       busca do jogo, uma só para todos os mods
├── install.cmd         instala um ou mais mods, escolhidos numa lista (e uninstall.cmd)
├── tests/              testes da automação
└── mods/false-contact/
    ├── mod.json        nome, autor e níveis que entram no pacote
    ├── install.cmd     instala só este mod (e uninstall.cmd); igual em todos
    ├── audio/          originais/ (escolhidos), prontos/ (gerados, fora do Git), provisorios/ (sintéticos)
    └── releases/       false-contact-X.Y.Z.omp
```

Por isso um documento em vez de quatro: revisão, roadmap e arquitetura compartilham as mesmas evidências e sairiam de sincronia. O checklist manual é dado um passo por vez.
Nunca versionar arquivos do jogo. Memes escolhidos pelo Gabryel entram em `audio/originais`, por decisão dele em 31/12/2026.

## 7. Dúvidas que bloqueiam

1. O seu `AI.exe` é reconhecido como `EPIC_GAMES_STORE`? (fase 0)
2. O que `FakePosition` faz de fato? (fase 1)
3. Você pode usar o Claude Code no mesmo Windows do jogo? Não bloqueia, mas define quanto trabalho será manual.

## 8. Automação

Baseada no `Install-TurboTrafficIV.ps1`.

| Comando | Faz |
|---|---|
| `mod setup` | Acha o jogo, faz o primeiro backup e registra o jogo no OpenCAGE (`OpenCAGE Settings.json`, com cópia `.bak`) |
| `mod find` | Procura o jogo de novo e mostra onde está. Não altera o jogo. |
| `mod status` | Mostra jogo, loja, OpenCAGE, saves e backups. Não altera o jogo. |
| `mod backup [-Level X]` | Copia `AI.exe`, saves e, se pedido, um nível para `%USERPROFILE%\AlienIsolationMods\backups` |
| `mod restore -Item Exe\|Saves\|Level` | Devolve do backup, guardando antes o estado atual |
| `mod export -Version X.Y.Z` | Gera o `.omp` a partir do que foi salvo no editor |
| `mod install [-Mod a,b\|todos]` | Instala o pacote mais novo no lugar do anterior. Sem `-Mod` e com mais de um mod, pergunta quais |
| `mod update` | `git pull` e depois `install` |
| `mod uninstall [-Mod a,b\|todos]` | Remove os mods escolhidos; os outros continuam |

**Diferença para o GTA IV.** Lá o mod são arquivos soltos: instalar é copiar. Aqui o mod são mudanças *dentro* dos arquivos do nível; copiar por cima apagaria outros mods e edições. Por isso o script entrega o `.omp` ao Mod Manager do OpenCAGE, via `OpenCAGE.MCP.exe`. Vários mods entram numa aplicação só: ou entram todos, ou o jogo continua como estava.

**Dois ciclos distintos.** Desenvolvendo: editar no OpenCAGE, salvar, testar, sem `install`. Distribuindo: `export`, commit, e nas outras máquinas `update`.

**IDs.** O OpenCAGE dá um ID novo a cada exportação. O `install` reconhece a versão anterior por nome e autor, aplica a nova e só então remove a velha. Por isso, não mudar `name`/`author` do `mod.json` depois da primeira versão.

**Verificação.** 21 testes em Linux (PowerShell 7) com jogo e OpenCAGE simulados. No Windows 11, com PowerShell 5.1, jogo da Epic e OpenCAGE reais, rodaram `setup` e `backup` (com e sem nível), antes da troca da busca em 02/01/2027; os outros comandos, a busca nova e os `install.cmd`, não. O caminho dos saves na Epic foi confirmado: o jogo criou `%LOCALAPPDATA%\The Creative Assembly\Alien Isolation` na primeira abertura.

**Busca do jogo.** `Find-Game.ps1`, com o mesmo algoritmo do TurboTraffic-IV. Em três etapas, parando na primeira que acha: registros das lojas e do Windows, pastas típicas de cada loja em todos os discos e na pasta do usuário, e varredura por `AI.exe` até 8 pastas de profundidade, com barra de progresso. Só vale se houver `DATA\ENV` ao lado. Na versão anterior, no PC do Gabryel, cada etapa achou o jogo sozinha; a atual ainda não rodou lá. As pastas da GOG e da Xbox não foram testadas com o jogo.

**Pasta dos backups.** Fica em `%USERPROFILE%`, não em `%LOCALAPPDATA%`: o que o app do Claude grava ali vai para uma pasta só dele, apagada junto com o app.
