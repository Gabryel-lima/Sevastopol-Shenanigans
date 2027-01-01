# Padrões de situação

O jogo é grande demais para montar sala por sala. Aqui cada **situação** que se repete recebe uma ideia, um som e uma forma de testar. O que funcionar em um lugar é levado aos outros do mesmo tipo.

Lido no OpenCAGE 1.0.0.0, na cópia da Epic, em 31/12/2026. **Nenhuma ideia daqui rodou no jogo.** "Confirmado" quer dizer visto nos arquivos dos níveis.

## As três respostas principais

**Dá para ter um ambiente de teste separado?** Sim, pela ferramenta. O `duplicate_level` copia um nível inteiro com luz, eco, chão navegável e sons. A simulação com o hospital passou: 58 arquivos, 726 MB. A cópia ainda não foi criada nem aberta no jogo. Ela acrescenta um nível à lista do jogo (`MAIN.PKG`), então o backup vem antes.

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
| 1 | **Corredor reto e longo** | Vem correndo por trás, chega perto e desiste | `perseguicao` | Eco de corredor ou corredor longo, mais conferência do comprimento | Ele passa direto pelo jogador ou para e volta? | Passa direto e some na próxima porta |
| 2 | **Cruzamento ou curva** | Cruza correndo à frente, de um lado ao outro | `passagem` | À mão | Ele olha para o jogador no meio do caminho? | Não; só cruza |
| 3 | **Sala com duto no teto** | Barulho em cima, sem aparecer. Mais tarde, ele desce e foge | `acima`, `duto` | Peça `VentTraversalMarker` | O barulho já é engraçado ou só assusta? | Só assusta; a piada fica para a descida |
| 4 | **Jogador no armário** | Passa na frente da porta e vai embora | `passagem` | Peça `Hiding_Cupboard` | Ele para e encara o armário? | Para 1 s e sai, sem abrir |
| 5 | **Elevador** | Entra e desce sem motivo | `elevador` | Peça `Internal_Lift` | O jogador vê a porta fechar ou só escuta? | Vê de longe |
| 6 | **Área aberta** | Aparece parado ao longe e some | `fantasma` | Eco de sala grande | Ele some com o jogador olhando? | Some quando algo tapa a visão |
| 7 | **Sala pequena ou média** | Contato logo atrás; ao virar, não há nada | `atras` | Eco de sala pequena ou média | O som toca antes ou depois de virar? | Antes, para fazer virar |
| 8 | **Encontro de frente** | Bote falso e fuga | `falso-ataque/bote`, `/fuga` | À mão, em lugar com saída para ele | Ele encosta no jogador? | Não, até provar que ele não mata |
| 9 | **Reserva: lugar sem padrão** | Só ponto no radar, com ou sem som. Nada aparece | `radar/plausivel`, `radar/absurdo` | Qualquer lugar | Na dúvida, piada ou silêncio? | Silêncio na maioria das vezes |

O padrão 9 é o que já está montado, e o ponto dele já apareceu no radar. É a reserva certa porque não precisa de espaço, de caminho livre nem do Alien.

**O que é hipótese em todos os outros:** que o falso Alien apareça, corra e suma sob comando (teste 2) e que ele nunca mate (teste 3). No padrão 5, também que ele ande no elevador. No 3, o nome da animação de descer. No 4, que o jogador escondido possa disparar a cena.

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
