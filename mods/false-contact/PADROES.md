# Padrões de situação

O jogo é grande demais para montar sala por sala. Aqui cada **situação** que se repete recebe uma ideia, um som e uma forma de testar. O que funcionar em um lugar é levado aos outros do mesmo tipo.

Lido no OpenCAGE 1.0.0.0, na cópia da Epic, em 31/12/2026. **Só o padrão 2b rodou no jogo, na cópia de teste.** "Confirmado" quer dizer visto nos arquivos dos níveis.

## As três respostas principais

**Dá para ter um ambiente de teste separado?** Sim, pela ferramenta. O `duplicate_level` copia um nível inteiro com luz, eco, chão navegável e sons. A simulação com o hospital passou: 58 arquivos, 726 MB. A cópia `FC_TESTE` foi criada em 31/12/2026 e abre no jogo. Ela acrescenta um nível à lista do jogo (`MAIN.PKG`), então o backup vem antes.

**As salas seguem um padrão?** Em boa parte. Os criadores do jogo já marcaram os ambientes com um tipo de eco (`SoundEnvironmentMarker`, 682 marcações com esse campo em 21 mapas lidos). E armários, elevadores e saídas de duto são peças prontas, repetidas em vários níveis.

**O jogo percebe sozinho que o jogador está em um corredor?** Não achamos como. A marcação de eco não avisa nada aos scripts: não tem nenhuma saída. Sobram dois caminhos:

| Caminho | Serve para | Situação |
|---|---|---|
| **Ponto marcado à mão**, usando as marcações de eco como lista de candidatos | Corredores, curvas, salas, áreas abertas | O gatilho de zona já funcionou no jogo. A lista é lida fora do jogo |
| **Gatilho dentro da peça pronta** | Armário, elevador, duto | Hipótese: editar a peça uma vez vale para todas as cópias dela naquele nível. Repetir em cada nível. Pode interferir no uso normal da peça |

Ou seja: generalizar é reaproveitar a mesma cena e escolher os pontos com ajuda de uma lista, não deixar o jogo decidir.

## Quanto cada tipo se repete

Foram lidas 622 das 682 marcações; o resto foi cortado pelo limite da ferramenta, então os números são mínimos.

| Tipo marcado pelo jogo | Campanha e desafio | No hospital |
|---|---|---|
| Sala pequena | 154 | 12 |
| Corredor (comum e acolchoado) | 118 | 9 |
| Sala média | 97 | 5 |
| Duto | 81 | 4 |
| Sala grande, de vários andares ou enorme | 71 | 4 |
| Corredor longo | 44 | 1 |
| Banheiro | 33 | 3 |

| Peça pronta | Mapas que usam (de 21) | No hospital |
|---|---|---|
| Armário de esconder (`Hiding_Cupboard`) | 14 | 35 |
| Carrinho de esconder (`Hiding_Trolley`) | 10 | 5 |
| Saída de duto no teto (`VentTraversalMarker`) | 15 | 34 |
| Elevador pequeno (`Internal_Lift`) | 10 | 6 |

"Cruzamento" e "curva" não têm marcação própria: precisam ser escolhidos olhando o mapa.

## Os padrões

As perguntas sem resposta usam a sugestão. Nenhuma trava o teste 1.

| # | Situação | Ideia que cabe | Som (pasta) | Como reconhecer | Pergunta para o Gabryel | Sugestão |
|---|---|---|---|---|---|---|
| 1 | **Corredor reto e longo** | Vem correndo por trás, chega perto e desiste | `perseguicao` | Eco de corredor ou corredor longo, mais conferência do comprimento | Respondido pelo Gabryel em 02/01/2027: chega bem perto e some, ou o áudio para e ele foge | Ver a seção "Perseguição no corredor" |
| 2 | **Cruzamento ou curva** | Cruza correndo à frente, de um lado ao outro | `passagem` | À mão | Ele olha para o jogador no meio do caminho? | Não; só cruza |
| 2b | **Curva que abre para um lugar maior** | Parado ao fundo, observando. A música só toca quando o jogador o vê ou chega perto (ideia do Gabryel) | `observador` (Dexter) | À mão | Respondido: olhar através de parede não dispara | **Aprovado pelo Gabryel jogando**: some um pouco depois da música. Grafo em [`cenas/observador.json`](cenas/observador.json) |
| 2c | **Ele surge nas costas** | Num momento sorteado, aparece parado a 4 a 15 m, fora da câmera; o jogador se vira e ele está ali | `observador` | Vários pontos à mão em cada área | Respondido: não some quando o jogador chega perto | Ver abaixo |
| 3 | **Sala com duto no teto** | Barulho em cima, sem aparecer. Mais tarde, ele desce e foge | `acima`, `duto` | Peça `VentTraversalMarker` | O barulho já é engraçado ou só assusta? | Só assusta; a piada fica para a descida |
| 4 | **Jogador no armário** | Passa na frente da porta e vai embora | `passagem` | Peça `Hiding_Cupboard` | Ele para e encara o armário? | Para 1 s e sai, sem abrir |
| 5 | **Elevador** | Entra e desce sem motivo | `elevador` | Peça `Internal_Lift` | O jogador vê a porta fechar ou só escuta? | Vê de longe |
| 6 | **Área aberta** | Aparece parado ao longe e some | `fantasma` | Eco de sala grande | Ele some com o jogador olhando? | Some quando algo tapa a visão |
| 7 | **Sala pequena ou média** | Contato logo atrás; ao virar, não há nada | `atras` | Eco de sala pequena ou média | O som toca antes ou depois de virar? | Antes, para fazer virar |
| 8 | **Encontro de frente** | Bote falso e fuga | `falso-ataque/bote`, `/fuga` | À mão, em lugar com saída para ele | Ele encosta no jogador? | Ver a seção "Evento Dexter": ele pode atacar |
| 9 | **Reserva: lugar sem padrão** | Só ponto no radar, com ou sem som. Nada aparece | `radar/plausivel`, `radar/absurdo` | Qualquer lugar | Na dúvida, piada ou silêncio? | Silêncio na maioria das vezes |

O padrão 9 é o que já está montado, e o ponto dele já apareceu no radar. É a reserva certa porque não precisa de espaço, de caminho livre nem do Alien.

**O que é hipótese nos outros, fora o 2b e o 2c:** que o falso Alien corra de um ponto a outro sob comando (teste 2). Atacar e matar já foi confirmado no evento Dexter. No padrão 5, também que ele ande no elevador. No 3, o nome da animação de descer. No 4, que o jogador escondido possa disparar a cena.

## Surgir nas costas

Grafos: [`cenas/surpresa-ponto.json`](cenas/surpresa-ponto.json) (um ponto) e [`cenas/surpresa.json`](cenas/surpresa.json) (sorteio de tempo e de ponto no saguão). Montado na `FC_TESTE`, **ainda não testado no jogo**.

- Ao entrar na área, sorteia uma espera (6, 12 ou 20 s no teste) e depois um entre 10 pontos.
- O ponto só vale se o jogador não estiver a menos de 4 m, estiver até cerca de 11 a 15 m (a área é quadrada) e não o tiver na tela, com folga. Se não valer, tenta outro em 0,5 s.
- A música começa quando ele é visto sem parede no meio, ou quando o jogador chega a 3 m. Ele some 12 s depois. Se ninguém o vir em 25 s, some em silêncio.
- Só um de cada vez.

| | Confirmado nos níveis originais | Falta testar |
|---|---|---|
| Como o verdadeiro surge | Em 34 das 35 vezes em que `spawns_backstage` está definido, nasce escondido nos dutos | Que o nosso surja sem atraso nem barulho |
| Radar | O jogo esconde Aliens de cena com `CHR_SetShowInMotionTracker` em alguns casos. Não usamos | Que ele, parado, não apareça |
| O verdadeiro | `CHR_IsWithinRange` mede a distância de um personagem ao jogador | Só surgir com ele longe. Não está no grafo, e a cópia não o tem presente |

Antes de ir para a campanha: esperas bem mais longas, limite por nível e a trava do Alien verdadeiro.

## Evento Dexter: ele pode atacar

Nome dado pelo Gabryel. Junta a surpresa nas costas, a música do Dexter e a dúvida entre sumir e atacar. Ambiente de teste: [`ambientes/fc_teste.json`](ambientes/fc_teste.json).

Pedido do Gabryel em 31/12/2026. Substitui a regra de que o falso nunca mata. Grafo: [`cenas/duvida.json`](cenas/duvida.json), que já inclui a surpresa nas costas. **Testado no jogo pelo Gabryel em 31/12/2026:** surge, toca, corre 10 s depois de visto e mata.

Quando o jogador o vê:

| Sorteio | Resultado |
|---|---|
| Música | 75% toca, 25% silêncio |
| Final, 10 a 12 s depois | 50% corre atrás do jogador, 50% some |
| Jogador a 3 m | 50% de bote na hora, a cada vez que ele entra nessa distância |

Depois de 40 s de caçada, ele some assim que estiver a mais de 6 m do jogador. Eram 20 s; o Gabryel pediu 20 s a mais depois de jogar, e **os 40 s ainda não foram testados**. As chances são um ponto de partida, para ajustar jogando. **Decidido pelo Gabryel:** os 10 s antes de correr ficam, e nesta cena ele some de repente, como fantasma.

- **Confirmado nos níveis originais:** `NPC_ForceCombatTarget` com o jogador como alvo é usado em um Alien de cena no `SCI_HOSPITALUPPER`.
- **Confirmado no jogo:** soltar os comandos (`CMD_Idle`, `NEVER_AGGRESSIVE`, aliança) devolve a caçada. Nas duas mortes registradas, o jogador morreu cerca de 6 s depois da ordem de ataque.
- **Confirmado no jogo:** com um `Checkpoint` no começo da `FC_TESTE`, a morte devolve o jogador ao saguão sem nenhum Alien, mesmo com a gravação de saves bloqueada.
- **Confirmado no jogo:** um só por vez, também depois da morte (5 aparições, nunca 2 juntas). Antes surgiam 2 na volta, porque os 10 pontos pediam sorteio ao mesmo tempo; a `FR_Vez` deixa passar um sorteio por vez.
- **Sem teste:** o radar e a convivência com o Alien verdadeiro.

**Teste de 31/12/2026:** na primeira tentativa o Alien não apareceu. O jogador começava dentro da `FR_Zona`, e a caixa só dispara quando alguém entra nela. Confirmado no jogo: sair e voltar iniciou o sorteio. O começo do teste foi para fora da área (`[78.4, 0.52, -46.1]`), a zona ficou menor e a espera caiu para 3, 6 ou 9 s. Para a campanha, falta cobrir quem carrega o jogo já dentro da área.

O que mais saiu desses testes:

- `TriggerWeightedRandom` com os 10 pesos acima de zero não escolheu nada. Dividido em grupos de 5, escolheu. Os níveis originais nunca usam mais de 5 pesos acima de zero.
- Os pinos de saída `Surgiu` e `Falhou` do ponto não chegaram à cena de cima, e `Acabou` chegou. A causa não foi achada. Sem eles, a trava de um por vez falhou e surgiram até 4 Aliens juntos. A cena agora é uma peça só, sem esses pinos.
- A ordem de ataque disparou 14 vezes em uma partida, mas com a proteção contra morte ligada. Não prova que ele mata.
- A lanterna começa descarregada quando se abre o nível direto. Só na `FC_TESTE`, o evento `DEBUG_Torch` põe uma bateria 4 s depois do começo, e `Battery_life_SECONDS` foi para 100000.

## Perseguição no corredor

Padrão 1. Pedido do Gabryel em 02/01/2027, com o áudio do Lula (`lula-vida-dura.mp3`, em -11,5 LUFS com pico de -1 dBFS, feito com `ambientes/volume.py`; em -24,5 LUFS o Gabryel achou baixo demais, e em -13,6 os passos ainda cobriam um pouco). Grafo: [`cenas/perseguicao.json`](cenas/perseguicao.json). Montada na `FC_TESTE`. **Aprovada pelo Gabryel jogando, em 02/01/2027.** Só o último ajuste, o volume de perto, ainda não foi ouvido.

O jogador anda pelo corredor de 36 m (`z = -31,3`, de `x = 46` a `x = 10`). Ao passar de `x = 27,5`, ele nasce 18 m atrás, fora da câmera, e corre até a outra ponta com o áudio preso nele. A cena mede a distância a cada 0,25 s; a 2,2 m, espera 1 s e sorteia o final:

| Final | Chance | Como |
|---|---|---|
| Some | 50% | Áudio para e ele desaparece |
| Foge | 50% | Áudio para e ele se retira pelo `NPC_WithdrawAlien`, o comando que o jogo usa com o original. Some ao chegar aos bastidores ou em 20 s |

Na versão montada ele não ataca. **Decidido pelo Gabryel em 02/01/2027:** ele às vezes vem para matar de verdade, e isso entra depois do teste da aproximação. Se não alcançar o jogador em 15 s, encerra do mesmo jeito.

**Como deve ficar**, descrito pelo Gabryel em 02/01/2027:

1. Ele nasce num lugar com caminho livre até o jogador.
2. O som já se ouve de longe e fica mais alto conforme ele chega. A distância de saída é calculada com a velocidade dele, para que ele encoste no fim do áudio.
3. Até o último instante, o jogador não sabe se vai morrer.
4. **Se for matar:** mata ali, sem tempo de reação.
5. **Se não for:** para na frente do jogador, muda de rota como se ele não estivesse ali, entra na saída mais próxima e some. O ritmo do jogo continua.

**Medido no jogo em 02/01/2027, com ele correndo desde o início:** uns 7 m/s e cerca de 4 s entre o primeiro som e a chegada, com o jogador parado. É pouco para reagir. No final de ataque, ele seguiu o jogador pelas curvas; a partida parou antes de dar para ver se mata.

**Testado em 02/01/2027:** ele vem andando e dispara a 12 m do jogador ou depois de 5 s, o que vier primeiro. Alvo: pelo menos 6 s do primeiro som até encostar; no jogo deu 9,4 s e 8,5 s. Os dois finais funcionaram: matou uma vez, e na outra parou na frente e foi embora. **Armário:** com `NPC_ForceCombatTarget`, ele achou o jogador mesmo escondido; nas 3 vezes em que atacou, matou. O nó saiu desta cena, e ele caça com os próprios sentidos. Testado sem ele em 02/01/2027, com o jogador no armário uns 3 s antes da chegada: em 5 ataques, escapou de 2 (40 s de busca e ele sumiu) e morreu em 3 (10, 17 e 30 s depois da chegada). Ou seja, ele ainda mata, e se esconder vale a pena. Há 4 armários junto do corredor do laboratório, entre x 21 e 25.

Conta antiga, antes de medir a corrida: o áudio tem 15 s. A 3,6 m/s, ele correria uns 54 m, e o corredor tem 36 m. **Decidido pelo Gabryel em 02/01/2027:** não cortar o áudio. Primeiro testar com os 36 m. Se não couber, o áudio começa antes da corrida e esse tempo é descontado; ele nasce longe, o som toca e só depois ele corre.

- **Confirmado nos níveis originais:** `CMD_Follow` correndo até o jogador (`ENG_TOWPLATFORM`) e `NPC_WithdrawAlien` (72 usos).
- **Confirmado no jogo:** o `NPC_WithdrawAlien` funciona com ele como aliado. Nas 2 fugas, correu uns 15 m até a saída mais próxima, a cerca de 3,6 m/s, e sumiu ao chegar aos bastidores.
- **Confirmado no jogo:** `CMD_Follow.entered_inner_radius` disparou logo no nascimento, com o jogador a mais de 20 m, e ficou alternando com `exitted_outer_radius`. A cena acabava em pouco mais de 1 s. Trocado pela medida de distância (`CHR_IsWithinRange`).
- **Confirmado no jogo:** `CMD_Follow` não serviu para levá-lo até o jogador. Com o jogador longe, em 2 aparições ele ficou parado 15 s onde nasceu e, em 1, saiu correndo mas entrou por uma passagem. Trocado por `CMD_GoTo` correndo até um ponto no fim do corredor, sem passagens.
- **Confirmado nos níveis originais:** `CMD_GoTo` até um `PositionMarker` (448 usos) e correndo (106 usos).
- **Corrigido, falta conferir:** em 3 aparições ele nasceu ao lado do jogador, que voltava pelo corredor. Agora não nasce com o jogador a menos de uns 15 m do ponto.
- **Hipótese:** que ele chegue ao jogador com o `CMD_GoTo`, e que `NPC_SetLocomotionTargetSpeed` em `FASTEST` o deixe mais rápido.
- **Falta medir:** a velocidade na perseguição, para acertar a distância de saída com o tempo do áudio.

## Falso ou verdadeiro?

Rumo dado pelo Gabryel em 02/01/2027. Ainda não montado.

- O jogador não deve ter certeza de qual dos dois está vendo. Qualquer um pode vir para matar.
- O verdadeiro continua sorrateiro e **sem música**. Dar para desconfiar pela música não é problema.
- **Troca de lugar:** um pode sair de cena e o outro voltar no lugar dele.
- **Hipótese para a troca:** o falso foge para os bastidores, e o verdadeiro é liberado perto da mesma saída. Falta ver como o jogo escolhe por onde o verdadeiro volta.

## Regras de ritmo

Decididas pelo Gabryel em 31/12/2026, para a campanha. O teste atual não as segue: ele repete rápido de propósito.

- Surgir **nas costas** é raro, mas possível. Nunca vira rotina.
- As **outras situações** têm certa regularidade e alternam entre o falso, o verdadeiro e, às vezes, os dois.
- O momento é sorteado, e o jogador não deve saber se quem apareceu é o falso ou o verdadeiro.
- Fora a cena das costas, o falso aparece mais ou menos tanto quanto o original.
- Nada de surgir enquanto o jogador foge ou se esconde do verdadeiro.
- Radar como o original: marca quando ele se move, não quando está parado.

Como cumprir (sugestão): para a cena das costas, chance baixa a cada entrada na área, espera mínima sorteada, para não virar um aviso, e teto por nível. Para todas, a trava de perigo do [`RITMO.md`](RITMO.md). **Falta descobrir** com que frequência o original aparece. Isso se mede jogando com o verdadeiro; os níveis não trazem um número pronto que tenhamos achado.

## Regras de som

- **Volume:** ver a regra no `CLAUDE.md`. Medido neste PC: os sons originais dos nossos eventos ficam entre -35 e -26 LUFS. O `audio.ps1` ainda usa -20, que é alto demais para a regra; falta trocar e testar.
- **Som de quem se move** (`passagem`, `perseguicao`), regra do Gabryel: começa baixo, cresce quando ele chega perto e cai quando se afasta, em todos os áudios. São duas condições, e as duas precisam ser conferidas:
  1. `Sound.object_position` ligado ao Alien. Isso só dá a direção certa.
  2. Um evento cuja atenuação muda com a distância. A curva está no banco de som (objeto tipo 14) e deve ser lida antes de escolher o evento.
  - **Não serve:** `play_m11_alienattack01` e o evento do Dexter herdam a mesma curva plana, com volume fixo de 0 a 50 m. No Dexter funciona porque ele fica parado.
  - **Em uso na perseguição:** `play_android_electrocuted`. Pela curva lida no banco, volume cheio até 1,7 m, silêncio aos 30 m e som mais abafado de longe. Ouvido no jogo em 02/01/2027: baixo demais com o arquivo em -24,5 LUFS. Com -11,5 LUFS, aprovado: **é a referência de volume para os outros áudios de quem se move**. A pedido dele, a curva foi reduzida só de perto, com `ambientes/curva.py`: -3 dB encostado, uns -2 dB a 2 m e igual a partir de 5 m. Exceção dele: memes estourados podem manter a distorção, mas com o volume limitado, para não machucar o ouvido.
  - Na fuga, o som continua tocando e some com a distância.
- **Distância de referência:** regra do Gabryel. O áudio começa a ser ouvido à mesma distância dos passos do Alien. Lido no banco `ALIEN.BNK`: os passos (`play_alien_footstep`) vão até 35 m, caindo rápido nos primeiros 10 m, e os ruídos do corpo (`play_alien_foley_*`) até 15 m. São números dos dados, não medidos de ouvido. Os arquivos dos passos ficam perto de -19 LUFS.
- **Doppler:** fica para outro mod, em que ele corra acelerado.

Banheiros contam como sala pequena. Dentro do duto, o jogador não tem para onde fugir: usar só som por enquanto.

## O menor ambiente de teste

**Uma cópia do hospital chamada `FC_TESTE`**, começando no mesmo lugar de hoje. Não um nível vazio: ele nasce sem salas, luz e eco, e teríamos de construir tudo para testar um som.

Vantagens: a campanha fica fora dos testes, o contato e o áudio trocado vêm junto na cópia, e apagar a cópia desfaz tudo.

Perto do ponto inicial já existe um exemplo de quase tudo. Pelo chão navegável, dá para ir andando do início até os lugares com distância de caminhada abaixo; falta conferir no jogo se alguma porta está trancada.

| Padrão | Exemplo mais próximo do início | Distância |
|---|---|---|
| 9, reserva | Recepção, onde o contato está montado | 6 m andando |
| 7, sala média | A própria recepção | 6 m andando |
| 5, elevador | O jogador começa ao lado de um | 1 m em linha reta |
| 4, armário | `[53.5, 0, -15.8]` | 13 m em linha reta |
| 3, duto no teto | `[51.5, 4.7, -12.5]` | 14 m em linha reta |
| 1 e 2, corredor | `CORRIDOR_4` `[61.4, 1.1, -29.3]`. Curto: cerca de 12 m livres no eixo medido. Serve mais para o 2 | 21 m andando |
| 6, área aberta | `LOBBY` `[67.2, 1.3, -44.7]` | 39 m andando |
| 1, corredor mais longo medido | `CORRIDOR_5` `[45, 1.2, 6.5]`, com 19 m livres para um lado | 75 m andando |

### Ordem

1. **Teste 1 do roteiro: o som toca?** Na recepção, sem montar nada. O Gabryel ouve a batida no duto e a buzina, e vê se o lado muda ao girar a câmera. Anotar também se há eco.
2. **Trocar um som provisório por um escolhido** e ouvir de novo no mesmo lugar.
3. **Mesmo som em três ambientes:** recepção, `CORRIDOR_4` e `LOBBY`. Mostra se o eco muda sozinho. Se mudar, um áudio só serve para todos os lugares.
4. **Teste 2 do roteiro** (o Alien aparece e some) e, se passar, o padrão 2 no `CORRIDOR_4`.
5. Os outros padrões, um por vez, na ordem da tabela de exemplos.

Um padrão aprovado na cópia vai para o hospital de verdade e depois para outro nível. Só aí dá para dizer que ele generaliza.

### Antes de criar a cópia

- Jogo fechado e backup feito, incluindo `DATA/PACKAGES/MAIN.PKG`.
- Conferir que o nível copiado abre pelo OpenCAGE com o contato e o som.
- O `dry_run` só garante espaço e nome. Se a cópia não abrir, o plano B é testar no próprio hospital, com o backup que já existe.
