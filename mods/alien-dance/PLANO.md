# Alien dançante: plano para depois

**Só plano. Nada daqui foi montado nem rodou no jogo.** Não há `mod.json`, cena ou script, de propósito: o mod só nasce depois do teste 3. A prioridade continua sendo o False Contact ([`PROXIMOS.md`](../false-contact/PROXIMOS.md)).

**Meta:** o Xenomorfo do jogo faz uma dança vinda de fora, dentro do Alien: Isolation.

Escrito em 01/01/2027. Fontes: código do OpenCAGE (`b8c8ea9`) e do CathodeLib (`69ef3a8`), documentação oficial ([Animation Editor](https://opencage.co.uk/docs/animation-editor/), [Making Mods](https://opencage.co.uk/docs/making-mods/), [Animation Tree Editor](https://opencage.co.uk/docs/animation-tree-editor/)) e este repositório na `main` (`e084b82`). Fontes de animação e licenças: [`FONTES.md`](FONTES.md).

## Resumo

- **Parece viável, e sem criar ferramenta nossa.** O OpenCAGE já importa a animação, adapta ao esqueleto do Alien e monta o comando que a toca.
- **O que ninguém provou é o último passo:** ver a dança no jogo. Importar com sucesso não garante isso.
- **Só o corpo dança.** Dos 127 ossos do Alien, 20 se mexem. Mãos, dedos, cauda e mandíbula não. Escolher danças de quadril, pernas e braços; gesto com a mão se perde.
- **O `mod.ps1` de hoje faria um pacote sem a dança, e sem avisar** ([detalhe](#o-que-o-repositório-já-aguenta)).

## Correções ao plano original

| O plano dizia | O que encontramos |
|---|---|
| Usar o Alien "existente" | Vale para o modelo. Para o primeiro teste, criar **outra instância**, só de cena, como no evento Dexter. Fazer o Alien da campanha parar a caçada para dançar é mais incerto e fica para o teste 6 |
| Importar primeiro, tocar depois | Há duas incógnitas: se o comando funciona e se a nossa animação funciona. Testar antes o comando com uma animação **do próprio jogo**. Se a dança falhar depois, a culpa é da importação |
| Talvez mexer nas árvores de animação | Não mexer. O editor é experimental, não tem desfazer, e a documentação avisa que as árvores não carregam animações importadas |
| Sistema de perfis de animação | Não criar. O nome, o arquivo e a licença cabem em uma tabela. Rever se passar de umas dez danças |
| Os dois mods separados, sem conflito | Os pacotes combinam, mas **criar os dois no mesmo nível os mistura**. Cada mod precisa do seu nível de trabalho |

## Como a animação entra

Caminho: arquivo externo → conferência sem gravar → importação → comando no nível → jogo.

| Ponto | O que o código ou a documentação diz |
|---|---|
| Formatos | FBX, GLB, glTF e DAE. BVH não entra: converter antes no Blender |
| Esqueletos reconhecidos | Mannequin da Unreal e HumanIK (Mixamo). O arquivo precisa ter 15 de 20 juntas principais com esses nomes. Rokoko, DeepMotion e outros servem **se** exportarem nesses padrões |
| O que se mexe | Quadril, 3 ossos de coluna, pescoço, cabeça, ombros, braços, antebraços, coxas, pernas, pés e dedos dos pés |
| O que não se mexe | Mãos, dedos e torções do braço, descartados de propósito por virem com muito ruído. Espinhos e mandíbula acompanham o corpo. A cauda fica na posição de repouso e sobe só o bastante para não entrar no chão |
| Proporções | O Alien mantém o tamanho dos próprios ossos; só os ângulos passam. A altura é corrigida pelos pés |
| Velocidade | Calculada pelos tempos do arquivo. Dá para forçar os quadros por segundo |
| Onde fica | `DATA/GLOBAL/ANIMATION.PAK`, um arquivo só para o jogo inteiro. É gravado na hora, sem desfazer |
| Blender | Só se precisar: converter BVH, tirar deslocamento, emendar o fim no começo. Ao exportar FBX, `Simplify` em 0 |

**Deslocamento.** Se a dança anda pelo chão, o corpo sai do lugar e a cápsula (o corpo que o jogo usa para colisão e IA) fica para trás; no fim, o Alien volta de um salto. Conferimos no código: o deslocamento vai para o osso do quadril, não para a raiz, então a opção `root: engine` **não** o remove. A dança já precisa vir parada no lugar. A documentação também mostra uma opção "Travels at a marker", que leva a cápsula junto; ela não aparece no código que lemos, então depende da versão instalada no PC.

## Como ela toca no jogo

O servidor do OpenCAGE tem `play_character_animation`. Ele cria o que o jogo original usa:

```
gatilho ─► TriggerBindCharacter.trigger          (characters = o Alien)
TriggerBindCharacter.bound_trigger ─► CMD_PlayAnimation.apply_start
CMD_PlayAnimation.finished / Interrupted ─► o que vem depois
```

Parâmetros que importam, todos conferidos na tabela de entidades: `AnimationSet` = `ALIEN`, `Animation`, `PlayCount` (-1 repete), `override_all_ai`, `AllowInterruption`, `BlendInTime`, `BlendOutTime`. `apply_stop` interrompe.

- A animação precisa estar nas linhas próprias do conjunto `ALIEN`, que é o padrão da importação. Dentro de um "contexto", a documentação diz que o comando não a encontra.
- `CHR_PlaySecondaryAnimation` é para camadas por cima de outro movimento. Não serve para a dança de corpo inteiro.
- **Hipótese:** com `override_all_ai`, a IA não interrompe. No laboratório, a mesma opção no `CMD_Idle` segurou o Alien do evento Dexter, o que é bom sinal, mas é outro comando.

**Plano B:** importar com `replace` sobre uma animação do próprio Alien. Tudo que a usa passa a dançar, em todos os níveis, sem script. Perde-se o controle de quando acontece, e a original some enquanto o mod estiver ligado. Serve como prova, não como desenho final.

## Testes, em ordem

Regras do projeto: uma pergunta por teste, duas tentativas, depois plano B. Nos testes no jogo, lanterna cheia e radar disponível, como já é na `FC_TESTE`.

| # | Pergunta | Passa se | Se falhar |
|---|---|---|---|
| 1 | O comando funciona no Alien? Tocar uma animação **original** longa do conjunto `ALIEN` | O Alien de cena a faz até o fim, 3 de 3 | Trocar de animação; conferir com `check_animations` |
| 2 | A dança se adapta ao corpo? Importação com `dry_run` e `preview`, sem gravar | 20 ossos movidos, duração certa, de pé e de frente na imagem | Outro arquivo, de preferência em outro esqueleto |
| 3 | **Ele dança no jogo?** Importar e trocar o nome no comando do teste 1 | Dança inteira, sem deslizar nem saltar no fim, 3 de 3 | Com o teste 1 aprovado, o problema é a importação: plano B acima |
| 4 | Repete bem? `PlayCount` -1 e remoção aos 12 s | A emenda não aparece, e não sobra Alien | Dança de uma vez só |
| 5 | Aguenta o jogador? Encostar, atirar, usar fogo, morrer e recarregar | Nenhum Alien preso na pose ou sobrando | Encerrar a cena em qualquer interrupção |
| 6 | O Alien **da campanha** pode parar e dançar? | Dança e volta a caçar, 5 de 5 | Ficar só com o Alien de cena |
| 7 | Sorteio de 3 danças, com `TriggerWeightedRandom` | Todas aparecem | Uma dança por cena |
| 8 | Pacote: instalar, remover, reinstalar, com e sem o False Contact | Cada um funciona sozinho e com o outro | Ver a seção sobre o repositório |

Som sincronizado vem depois do 8. Há dois caminhos: disparar o som junto com o comando, ou marcar o som dentro da animação com `edit_animation_events`.

## Primeiro protótipo (testes 1 a 3)

**Animação candidata:** `Dance_Loop`, da Universal Animation Library do Quaternius (CC0), já baixada e conferida; motivos, arquivo certo e cuidados em [`FONTES.md`](FONTES.md#primeiro-protótipo-dance_loop). Dura 1 s e emenda em si mesma, então o teste 3 usa `PlayCount` de 8 a 10. A "Orange justice" do exemplo da documentação (196 quadros no conjunto `ALIEN`) continua sendo a prova de que a adaptação funciona, mas parece extraída do Fortnite, e por isso não entra no mod.

**Onde:** na `FC_TESTE`, fora da área do evento Dexter. É provisório: ela não entra no pacote do False Contact, e a cena sai no fim. Não criar nível novo antes do teste 3 passar (cada cópia pesa uns 730 MB).

1. Fechar o jogo. Com o OpenCAGE aberto, `montar.py conferir`, para saber que o laboratório está como a receita.
2. Backup, conferindo o tamanho das cópias:
   - `mod backup -Level` com o caminho da `FC_TESTE`;
   - **à mão**, `DATA\GLOBAL\ANIMATION.PAK` (cerca de 450 MB), porque o `mod backup` não o copia.
3. Ligar "Don't write saves".
4. `list_animations` com `set: ALIEN`. Escolher uma original, sem contexto, de mais de 3 s.
5. `query_navmesh` para o lugar. `spawn_npc` com um Alien, `spawn_on_reset: false` e uma zona do jogador como gatilho. Copiar da cena [`observador`](../false-contact/cenas/observador.json) a aliança, a calma, a remoção aos 12 s e a remoção ao restaurar checkpoint.
6. `play_character_animation`, com `start: on_spawn`, `override_ai: true` e `allow_interruption: false`. Primeiro com `dry_run`.
7. Save & Build e jogar: **teste 1**.
8. Fechar o jogo. `import_animation` com `set: ALIEN`, `name: ss_dance_loop`, `clip_index` do `Dance_Loop` (o arquivo tem vários clipes), `root: engine`, `dry_run: true`, `preview: true`: **teste 2**. Anotar ossos, quadros, duração e avisos.
9. O mesmo sem `dry_run`. Trocar `Animation` no comando, Save & Build e jogar: **teste 3**. Gravar a tela.

**Voltar atrás:** tirar a cena da `FC_TESTE`, rodar `remove_animation` (recusa enquanto algo no nível aberto usa a animação) e `montar.py conferir`. Se algo ficar estranho, devolver o `ANIMATION.PAK` copiado; em último caso, o "Verify" da Epic, que desfaz todos os mods. Enquanto a animação estiver importada, não rodar `mod install` nem `uninstall`: eles podem parar por causa da mudança ainda não empacotada.

## O que o repositório já aguenta

Auditoria lendo os scripts, não o README.

| Peça | Serve para um segundo mod? |
|---|---|
| `mod.ps1` | Em parte. Aceita `-Mod alien-dance`, e `install`, `update` e `uninstall` acham o mod por nome e autor |
| `mod export` | **Não.** Envia só `levels`. O `ANIMATION.PAK` é global e fica de fora; o OpenCAGE avisa disso na resposta, mas o script a descarta. Falta passar `include_shared: ['animation']` e mostrar os avisos |
| `mod backup` e `restore` | **Não.** Copiam `AI.exe`, saves e um nível; falta o `ANIMATION.PAK` |
| `audio.ps1` | Não é preciso. Cada mod tem a sua pasta de sons |
| `ambientes/montar.py` | Feito para a `FC_TESTE`. Reaproveitar só quando houver um segundo laboratório |
| Testes | Cobrem um mod. Com a mudança no `export`, acrescentar um caso com animação |

As duas mudanças no `mod.ps1` são pequenas, mas ficam para o teste 8: sem uma animação de verdade, o teste com OpenCAGE simulado só provaria que escrevemos o parâmetro.

## Independência do False Contact

- **Instalados juntos:** devem combinar. O False Contact não mexe no `ANIMATION.PAK`, e o Mod Manager une mudanças de nível peça por peça. Só há conflito se os dois mudarem a mesma coisa.
- **Na hora de empacotar:** o `export` leva todas as mudanças dos níveis listados. Se os dois mods forem montados no mesmo nível, um carrega o outro. A dança deve ter um nível próprio ou ser exportada com os outros mods removidos.
- **Integração opcional:** não existe barramento de eventos entre os mods, e não vamos criar um. O ponto de encaixe real é o comando `CMD_Idle` da cena da dúvida (`P01_Observa` e os iguais nos outros pontos), no lugar do qual a dança tocaria. O mais simples é uma segunda versão dessa cena que use a animação importada.
- **Mod-ponte separado:** decidir só depois do teste 8. Ele dependeria de peças que só existem nos outros dois, e não sabemos como o Mod Manager reage se um faltar.

Estrutura, quando o teste 3 passar: `mod.json`, `cenas/` e `releases/`, como no False Contact. Os arquivos de animação só entram no Git se a licença permitir redistribuir; senão, ficam o link e o nome. O `.omp` contém a animação convertida, então a mesma regra vale para publicá-lo.

## Riscos

| Recurso | Viabilidade | Esforço | Limite conhecido | Depende de |
|---|---|---|---|---|
| Importar e adaptar | Alta, documentada | Baixo | Sem mãos, dedos e cauda | Esqueleto reconhecido |
| Tocar em Alien de cena | Provável | Baixo | Ninguém viu no jogo | Teste 1 |
| Dança importada no jogo | Provável | Baixo | Carregada sob demanda; pode atrasar no início | Testes 1 a 3 |
| Repetição e sorteio | Provável | Baixo | A emenda depende do arquivo | Teste 3 |
| Parar o Alien da campanha | Incerta | Médio | A IA pode não retomar bem | Teste 6 |
| Dança que anda pelo chão | Incerta | Médio | A cápsula fica para trás | Versão do OpenCAGE |
| Som sincronizado | Provável | Médio | Som do jogo é por nível | False Contact não é necessário |
| Mudar árvores de animação | Possível | Alto | Editor experimental, sem desfazer | Evitar |
| Pacote independente | Provável | Médio | Exige mudar o `mod export` | Teste 8 |

## O que é fato e o que não é

- **Lido no código:** formatos, ossos, mãos descartadas, cauda, deslocamento no quadril, filtros do `export`, nomes de pinos.
- **Só na documentação:** exemplo da Orange Justice no conjunto `ALIEN`, regra dos contextos, opção "Travels at a marker".
- **Já visto no nosso jogo:** criar, segurar, soltar e remover um Alien de cena.
- **Não provado:** qualquer animação tocada por nós no Alien, importada ou não.
