# Fontes de animação para o Alien dançar

Pesquisa de 01/01/2027: partes 3, 4 e B do plano de danças. A arquitetura e o OpenCAGE ficam no `PLANO.md` desta pasta. **Nada aqui foi testado no jogo nem importado no OpenCAGE.** Nenhum arquivo de animação foi colocado no repositório.

Como ler: **[oficial]** está na página do próprio serviço; **[terceiro]** veio de outro site; **[código]** foi lido no OpenCAGE; **[arquivo]** foi conferido abrindo o arquivo baixado; **[inferência]** é conclusão minha; **[não achei]** ficou em aberto. Preços e termos mudam: reler a página antes de publicar o mod. Isto não é parecer jurídico.

## Resumo

1. **Primeiro protótipo:** `Dance_Loop`, da Universal Animation Library (versão Standard, gratuita) do Quaternius. Licença CC0, sem custo, e é a única opção achada com permissão clara para ser redistribuída. O arquivo foi baixado e conferido: os ossos têm os nomes certos, os pés não deslizam e o fim emenda no começo. Ressalva: é uma dança curta (1 s, em ciclo) e discreta. Serve para provar o caminho, não para ser a piada final.
2. **Plano B, e próxima etapa se quiser algo mais engraçado:** uma dança do Mixamo com "In Place". O OpenCAGE reconhece o esqueleto sozinho, mas exige conta Adobe e o arquivo não pode ir para o repositório.
3. **Não começar pela Orange Justice** que aparece na documentação do OpenCAGE. A licença dela é duvidosa (explicação abaixo).
4. **Vídeo de dança para animação:** começar pelo Rokoko Vision grátis (30 s por mês, FBX com esqueleto do Mixamo).

## O que decide se um arquivo serve

O que pesa não é o site, e sim o arquivo que sai dele **[código]** (`AnimationRetarget.cs` e `AnimationImport.cs`, OpenCAGE `b8c8ea9`):

- **Nomes dos ossos.** Para converter sozinho, o arquivo precisa ter pelo menos 15 das 20 juntas principais com nomes do mannequin da Unreal (`pelvis`, `upperarm_l`) ou do Mixamo/HumanIK (`Hips`, `LeftArm`). Outro nome, mesmo no corpo certo, não é reconhecido.
- **Formato.** A documentação lista FBX, glTF, GLB e COLLADA. BVH precisa passar antes pelo Blender.
- **Dedos não contam.** Mãos, dedos e ossos de torção são descartados. Só 20 dos 127 ossos do Alien se mexem; cauda e mandíbula ficam paradas em relação ao corpo. Vale procurar dança de quadril, pernas e braços, e não pagar por captura de dedos.
- **No lugar e em ciclo.** Preferir animação sem deslocamento e cujo fim emende no começo.

## Bibliotecas prontas

| Fonte | Preço | Formato e esqueleto | Danças | Uso num mod | Arquivo no repo público? |
|---|---|---|---|---|---|
| [Quaternius UAL](https://quaternius.itch.io/universal-animation-library) | Standard grátis; Pro US$ 9,99; Source US$ 14,99 [oficial] | FBX e GLB; o FBX da pasta `Unreal Engine` tem os ossos do mannequin, os outros não [arquivo] | `Dance_Loop` [arquivo] | CC0: livre [oficial] | **Sim** |
| [Mixamo](https://helpx.adobe.com/ca/creative-cloud/faq/mixamo-faq.html) | Grátis, com conta Adobe [oficial] | FBX; o OpenCAGE reconhece [código] | Muitas [inferência] | Jogos, sem royalties [oficial]; mod não é citado | **Não**: a Adobe proíbe distribuir o arquivo bruto ([FAQ no fórum oficial](https://community.adobe.com/questions-696/mixamo-faq-licensing-royalties-ownership-eula-and-tos-589400)) |
| [Rokoko, 13 danças grátis](https://rokoko.com/resources/rokoko-mocap-13-free-dance-animations) | Grátis [oficial]; o [pacote de 263](https://www.rokoko.com/resources/download-263-rokoko-motion-capture-assets) pede e-mail e aceite de marketing, e este deve pedir o mesmo [inferência] | FBX a 30 fps, esqueleto Mixamo [oficial] | 13 [oficial] | "Qualquer projeto", inclusive comercial [oficial] | Não: redistribuição não é mencionada |
| [Rokoko Motion Library](https://support.rokoko.com/hc/en-us/articles/4410021327121-Getting-Started-Rokoko-Studio-Motion-Library) | Parte grátis; o resto, US$ 3 a 20 cada [oficial] | FBX só com esqueleto [oficial] | [não achei] | Comercial permitido [oficial] | Não: termos não esclarecem |
| [ActorCore](https://actorcore.reallusion.com/3d-motion/free) | Tem movimentos grátis; preço dos pacotes [não achei], a página não abriu para leitura | FBX a 24, 30 ou 60 fps, com presets ([CG Channel, 2022](https://www.cgchannel.com/2022/01/download-28-free-mocap-moves-from-actorcore/)) | Há dança entre os grátis, segundo a mesma matéria | **Ruim:** o [contrato de 01/11/2026](https://www.reallusion.com/Content/EULA/EULA.htm) exige licença Enterprise para conteúdo adicional de jogo, "pago ou gratuito" [oficial] | **Não** |
| [KinemIQ](https://kinemiq.app/) | Grátis: 5 exportações por mês, até 15 s; € 5 avulso; € 15 ou € 39 por mês [oficial] | FBX, GLB, glTF e BVH; nomes dos ossos [não achei] | Um "Dance" entre 460+ grátis [oficial] | Jogos, em todos os planos [oficial] | Não como arquivo solto, pelos [termos](https://kinemiq.app/terms/); os clipes grátis são CC0 ou CC BY, a conferir um a um |
| [Xstage](https://www.xstage.co/en/animations/3d-dance-animation) | 25 grátis com conta [oficial]; preço dos passes [não achei] | FBX e ANIM; BVH ou VMD na maioria; nomes dos ossos [não achei] | **A melhor em danças virais e K-pop** | Licença Standard não cobre jogos; a [Commercial](https://www.xstage.co/terms/DATA_TERMS_OF_USE) cobre jogos pagos. Mod não é citado [oficial] | **Não** |
| [ArtStation](https://www.artstation.com/marketplace) | Cada vendedor define; ex.: [pacote de poses](https://www.artstation.com/marketplace/p/l9nKj/idle-animations-pack-02-motion-capture) a US$ 28,99 [oficial] | Varia; esse exemplo é FBX no UE5 Manny | Varia; não achei pacote de dança que valha indicar | Um projeto comercial na [licença Standard](https://www.artstation.com/marketplace-product-eula) [oficial] | **Não** |
| [Sketchfab](https://sketchfab.com/) | Muitos grátis | Varia por arquivo | Muitas de Fortnite | Depende do item **e** de quem enviou ter o direito | Só CC0 ou CC BY de autor legítimo |
| [CMU Mocap](https://mocap.cs.cmu.edu/) | Grátis | Conversão em [FBX](https://data.4tu.nl/datasets/0448aab2-3332-449f-a8e2-d208cb58c7df/1); nomes dos ossos [não achei] | Não confirmei | Pode ir em produto vendido, mas não revender os dados, mesmo convertidos | Evitar |

Qualidade: só examinei o `Dance_Loop`; dos outros não vi nem importei nenhum clipe, então não dou nota. Captura com traje (Rokoko, CMU) costuma ter pés mais firmes que captura por vídeo, mas isso é expectativa, não medição.

## Por que não a Orange Justice da documentação

A [documentação do OpenCAGE](https://opencage.co.uk/docs/animation-editor/) usa [este arquivo do Coldary](https://sketchfab.com/3d-models/orange-justice-31b3596641af4e238c1491c450cc6df5), marcado como CC BY 4.0. Como prova técnica é a melhor pista que existe: mostra o importador lendo esse clipe para o conjunto ALIEN.

O problema é a origem. O [registro no Sketchfab](https://api.sketchfab.com/v3/models/31b3596641af4e238c1491c450cc6df5) traz as etiquetas `fortnite-br`, `fortnite-animation` e `lynx` (uma skin do Fortnite). Isso sugere que foi extraída do jogo **[inferência]**. Se foi, o Coldary não podia licenciá-la: **uma licença Creative Commons só vale se quem a deu tinha o direito**. Não usar no mod publicado.

## São três direitos diferentes

"Posso baixar" não quer dizer "posso publicar". Cada dança junta:

1. **O arquivo:** licença do site.
2. **A coreografia:** pode ter dono, mesmo que você mesmo capture o movimento. No caso [Hanagami contra Epic](https://news.justia.com/choreographer-settles-copyright-lawsuit-concerning-fortnite-dance-emote), sobre um emote do Fortnite, o tribunal de apelação dos EUA reabriu o processo por 4 tempos copiados de uma coreografia de 16. Terminou em acordo em fevereiro de 2024, sem decisão final.
3. **A música:** outra licença, fora desta pesquisa.

Converter um vídeo do TikTok resolve só o item 1. Passos genéricos ou uma dança inventada e gravada por você são o caminho mais limpo.

O pacote `.omp` leva a animação convertida dentro dele. Nenhum dos termos lidos fala de mod; tratar `.omp` como "jogo pronto" é **[inferência]**, e a mais frágil deste documento. Só com CC0 a dúvida desaparece.

## De vídeo para animação

| Ferramenta | Grátis | Saída | Direitos | Limites |
|---|---|---|---|---|
| [Rokoko Vision](https://rokoko.com/products/video) | 30 s por mês; Basic a US$ 12/mês (US$ 10 no anual), 600 s [oficial] | FBX, com presets Mixamo, HumanIK e Unreal; BVH só pago [oficial] | Uso comercial no plano grátis [não achei] | Uma câmera; parte do corpo escondida sai pior; sem dedos [oficial] |
| [KinemIQ](https://kinemiq.app/) | 5 exportações por mês, até 15 s [oficial] | FBX, GLB, glTF, BVH; no lugar ou com deslocamento [oficial] | Comercial em todos os planos [oficial] | Uma pessoa; nomes dos ossos a conferir |
| [DeepMotion](https://deepmotion.com/faq) | Até 60 s por mês [oficial] | FBX e BVH; GLB só com personagem próprio [oficial] | Grátis é **só pessoal e não comercial** [oficial] | Plano pago a partir de US$ 9/mês no anual, com trava de pés ([análise de 10/2026](https://wavespeed.ai/blog/3d-model-access/deepmotion-review/)) [terceiro] |
| [Move One](https://www.move.ai/pricing) | Não vi plano grátis; US$ 15/mês [oficial] | FBX e USD | [não achei] | Só iPhone, 60 s por captura |
| [Motion2MixamoRig](https://github.com/MaxLiu22/Motion2MixamoRig) | Código aberto, roda no PC | GLB no esqueleto Mixamo | Código Apache 2.0, mas o modelo de corpo SMPL-X é **não comercial** | Experimental, testado só em macOS; cerca de 5 GB; 8 a 15 min por clipe de 30 s na CPU |

**Recomendação:** Rokoko Vision primeiro, porque é o único gratuito que declara exportar com o esqueleto Mixamo. Os 30 s dão para dois ou três clipes de 10 s. O KinemIQ é a segunda opção, com direitos mais claros. O Motion2MixamoRig evita enviar o vídeo a um site, mas não deve rodar enquanto o PC treina o modelo de IA.

Nenhuma fonte oficial traz teste de pés deslizando. Para medir, gravar um clipe próprio de 10 s e comparar. Como gravar: uma pessoa, corpo inteiro no quadro, câmera parada, roupa justa, sem giros com os braços cruzados na frente do corpo.

**O Blender** serve para renomear ossos, converter BVH, cortar, emendar o fim com o começo e fixar os pés. Ele não devolve a informação que o vídeo não mostrou, e animar a cauda ali exige trabalhar no esqueleto do próprio Alien.

## Primeiro protótipo: `Dance_Loop`

Baixado do [OpenGameArt](https://opengameart.org/content/universal-animation-library) em 01/01/2027, sem conta: `universal_animation_librarystandard.zip`, 14,5 MB, SHA-256 `18ff1a7215f4852b320203e8aaf02a1578b5c8eef9027fbaedfcedc7b85a3ac2`.

| Critério | Resultado [arquivo] |
|---|---|
| Licença | CC0 1.0, no `License.txt` dentro do zip |
| Esqueleto | `Unreal Engine/AL_Standard.fbx` tem as **20 de 20** juntas principais do mannequin. Não precisa renomear nada |
| Duração | 1 s, 31 quadros a 30 por segundo |
| No lugar | A raiz não se move; os pés se deslocam no máximo 1 mm |
| Ciclo | A pose do último quadro é igual à do primeiro |
| Movimento | Quadril balança 14 cm para os lados e os braços acompanham, com os pés plantados |

Duração, deslocamento e ciclo foram medidos no GLB da pasta `Godot`, que tem o mesmo clipe e é mais fácil de ler. O FBX deve ser igual, mas isso é **[inferência]**: conferir duração e quadros no `dry_run`.

**Cuidado com a importação.** O FBX traz dezenas de clipes, e a janela de importação do OpenCAGE pega sempre o primeiro, sem perguntar **[código]**. Usar `import_animation` pelo servidor MCP:

1. Usar o arquivo da pasta `Unreal Engine`. Os de `Unity` e `Godot` têm ossos `DEF-`, que o OpenCAGE não reconhece.
2. Rodar com `dry_run: true` e `clip_index: "all"`, e achar na resposta o número do `Dance_Loop`.
3. Rodar com esse número, `name: ss_dance_loop`, `dry_run: true` e `preview: true`. Conferir 20 ossos movidos e cerca de 31 quadros.
4. Seguir os testes do [`PLANO.md`](PLANO.md). Como o clipe dura 1 s, usar `PlayCount` de 8 a 10 no teste 3; com 1, a dança passaria quase sem ser vista.

**Se a prévia sair torta,** testar uma dança do Mixamo antes de mexer em outra coisa. Mixamo certo e Quaternius torto: o problema é este arquivo. Os dois tortos: o problema é a conversão para o Alien, e trocar de site não adianta.

Para o Mixamo, só o Gabryel pode entrar na conta Adobe e aceitar os termos: escolher uma dança, marcar "In Place" se a opção aparecer, baixar em FBX a 30 fps e guardar fora do repositório.

## O que não consegui confirmar

- Preço atual do ActorCore, da Xstage e do DeepMotion nas páginas oficiais: as tabelas não apareceram na leitura.
- Lista de fontes da biblioteca do KinemIQ: a página não abriu.
- Qualidade visual das animações, fora o `Dance_Loop`, e como qualquer uma fica no corpo do Alien.
