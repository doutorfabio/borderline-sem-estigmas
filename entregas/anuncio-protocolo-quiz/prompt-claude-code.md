# Anúncio Protocolo 7 Dias: O que você faz? (prompt para o Claude Code, completo)

01/12/2026. Mesmo filme de `prompt-motion.md`, com caminhos do repositório, som, conferência e entrega. Colar numa sessão nova do Claude Code neste repositório.

## Prompt

Monte aqui, neste repositório, um anúncio em motion graphics de 20,0 s do Protocolo 7 Dias. A tese e o texto já estão aprovados por mim. Não mude nenhuma palavra do texto travado e não me faça perguntas: decida e faça.

ANTES DE COMEÇAR

Dê git fetch origin main e leia a memória pela versão do main: memoria/BRAIN.md, memoria/brain.json, memoria/efeitos-video-aprovados.md, memoria/sfx/README.md, memoria/ajustes-design.md e memoria/checklist-entrega.md.

Na primeira mensagem, diga quanto tempo vai levar. Em até 10 minutos, mande seis quadros parados em 1080x1920 (0,0 s; 3,9 s; 5,6 s; 10,0 s; 14,6 s; 19,0 s). Não espere minha resposta: siga para o filme.

ONDE E COM O QUÊ

Pasta: entregas/anuncio-protocolo-quiz/. Projeto em projeto/, finais na raiz da pasta. Trabalhe no branch da sessão e dê commit e push no fim, só com o projeto e os finais.

Ferramenta: HyperFrames (skills hyperframes e motion-graphics), numa composição só. Se o render travar, use um HTML com window.seek(t), Playwright e ffmpeg. O Chromium já está instalado: não rode playwright install.

Fontes: Anton está em reels-remotion/public/fonts/anton.woff2. Poppins 500 e 600 vêm do pacote npm @fontsource/poppins (arquivos woff2 latin). Embuta as três em base64 no arquivo. Não puxe fonte do Google pela rede.

Formato: 1080x1920 (9:16), 30 fps, 600 quadros, MP4 H.264 com AAC. Sem narração, sem foto, sem rosto, sem ilustração de pessoa, sem mão, sem celular. Só tipografia e interface desenhada em código.

IDEIA

Uma pergunta com opções de resposta, como num treino. Quem convive com borderline se reconhece em uma das três primeiras respostas. A quarta resposta aparece coberta, e é ela que abre a página do produto. Quem assiste tem que entender tudo sem som.

PRODUTO (fatos; não acrescente nenhum)

Protocolo 7 Dias, do Dr. Fabio Schmidt, médico, CRM-SP 183549. Curso para quem convive com alguém com borderline. Sete dias, um procedimento por dia, aplicado por quem convive. Quem tem borderline não precisa assistir nem concordar. R$ 219 ou 12x de R$ 21,90. Garantia de 7 dias. Sem cupom: o BLACK26 acabou em 30/11.

LINGUAGEM DE MOVIMENTO

Referência: Food craving launch film, de @ultimaxbt, da Biblioteca Motion PT. Plano contínuo do começo ao fim, sem corte e sem crossfade. Cada cena nasce de um elemento da cena anterior. Texto grande sobe de uma linha de máscara. Botão cresce até virar página. Um movimento de câmera por cena, com easing, e a câmera nunca vai e volta. Molas de assentamento curtas, com sobre-passo máximo de 4%: o público tem mais de 40 anos e precisa ler com calma.

VISUAL

Mundo claro (cenas 1 a 5): fundo creme #EDE4D3, cartões #F8F3EA com borda fina de tinta a 18%, tinta #1A1A1A, vermelho tijolo #A62B24. Página final (cena 6): fundo #0D0D0D, texto #F5F2EC, vermelho #CC0000. Cor chapada. Sem degradê, sem textura, sem brilho, sem sombra pesada.

Anton, sempre em caixa alta, para títulos e carimbos, com linhas juntas (entrelinha 1,12; meça por código a folga de tinta entre linhas, para acento não encostar na linha de cima). Poppins 600 para o texto das opções e das linhas menores. Poppins 500 só no rodapé. Nenhum texto com menos de 40 px, fora o rodapé (28 px). Nunca estique letra para caber: se não couber, diminua o corpo.

Toque na tela: um círculo de 72 px, tinta a 25% de opacidade, que aperta e solta. Nada de seta de cursor.

Passe pelos 10 ajustes de memoria/ajustes-design.md e anote os que não se aplicam.

TEXTO TRAVADO

Use exatamente as palavras marcadas como texto, nesta ordem. A barra ( / ) marca quebra de linha. Nada além disso aparece na tela.

Cena 1, de 0,0 a 3,0 s. Gancho. O quadro 0 já nasce com o título inteiro, parado e legível; nada de tela vazia no começo. Texto do título, em três linhas: O BORDERLINE / GRITA QUE VOCÊ / NUNCA TEM TEMPO. A linha O BORDERLINE ocupa a largura segura inteira, e BORDERLINE é a maior palavra do filme, em vermelho. As duas linhas de baixo têm 70% do corpo da primeira, em tinta. Em 0,4 s sobe de uma linha de máscara, logo abaixo, uma faixa de tinta com letra creme. Texto da faixa: O QUE VOCÊ FAZ? Câmera: aproximação lenta de 1,00 para 1,03, sem tirar nada da área segura.

Cena 2, de 3,0 a 4,0 s. O título vira cabeçalho. O bloco do título encolhe para 55%, com as mesmas quebras de linha, e sobe para o alto da área segura, onde fica até a cena 4. A faixa O QUE VOCÊ FAZ? se divide em três cartões empilhados, um a cada 0,15 s. Cada cartão tem um círculo com a letra e o texto da opção na metade de cima; a metade de baixo fica vazia, reservada para o veredito. Texto do cartão A: Cede pra acabar com a gritaria. Texto do cartão B: Discute e corrige cada detalhe. Texto do cartão C: Sai de casa sem avisar.

Cena 3, de 4,0 a 10,6 s. Três toques, 2,2 s cada. Em 4,0 s, toque no cartão A: o cartão afunda 3% e volta, a borda engrossa, o círculo da letra enche de tinta, e na metade de baixo bate um carimbo vermelho, girado 5 graus, com moldura fina. Texto do carimbo A: BOMBEIRO. Ao lado do carimbo entra uma etiqueta em tinta com letra creme. Texto da etiqueta A: A gritaria tende a voltar. Em 6,2 s, toque no cartão B, mesmo gesto. Texto do carimbo B: JUIZ. Texto da etiqueta B: A crise tende a aumentar. Em 8,4 s, toque no cartão C, mesmo gesto. Texto do carimbo C: SUMIDO. Texto da etiqueta C: Confirma o medo de abandono. O carimbo entra em 4 quadros, de 1,6 para 1,0 de escala, e assenta. Depois de cada carimbo, pelo menos 1,2 s sem nada se mexer naquele cartão. Os cartões já tocados continuam com carimbo e etiqueta à vista.

Cena 4, de 10,6 a 13,3 s. A câmera desce. De 10,6 a 11,3 s a câmera desce uma tela inteira, num movimento só; o cabeçalho e os três cartões saem por cima. Em 11,3 s sobe de uma linha de máscara, grande, em tinta, o texto em duas linhas: É O CANSAÇO / DECIDINDO POR VOCÊ. Fica parado até 13,1 s e sai por cima, de volta para a máscara.

Cena 5, de 13,3 a 16,0 s. A quarta resposta. Em 13,3 s sobe de uma linha de máscara o texto em duas linhas: EXISTE UMA / QUARTA RESPOSTA. Em 13,7 s cresce logo abaixo o cartão D, o único escuro do mundo claro (#0D0D0D, círculo creme com a letra D). No lugar do texto da opção há uma barra creme sólida e lisa: o texto está coberto e não aparece em nenhum quadro. Ao lado entra uma etiqueta verde (#2A6A43). Texto da etiqueta D: Melhor caminho. Em 15,1 s, toque no cartão D. De 15,2 a 16,0 s o cartão D cresce até cobrir o quadro inteiro, mantendo os cantos arredondados até encostar nas bordas, e a câmera avança junto. A barra creme vai com ele e, no fim, se parte em sete abas pequenas numeradas de 1 a 7.

Cena 6, de 16,0 a 20,0 s. Página final, fundo #0D0D0D, tudo centralizado na área segura. Em 16,0 s, texto do título, em duas linhas: PROTOCOLO / 7 DIAS. Em 16,4 s, texto da linha 1: Um procedimento por dia. Texto da linha 2: Para quem convive com borderline. De 16,8 a 17,4 s as sete abas numeradas acendem em sequência, uma a cada 0,1 s, e a aba 1 fica vermelha. Em 17,4 s, texto do preço: R$ 219 ou 12x de R$ 21,90. Em 17,6 s, texto da garantia: Garantia de 7 dias. Em 17,8 s entra o botão em pílula vermelha com letra branca; texto do botão: Toque em Saiba mais. Em 18,0 s, rodapé pequeno, com a base no máximo em 79% da altura; texto do rodapé: Conteúdo educativo. Não substitui avaliação nem tratamento. Dr. Fabio Schmidt, médico, CRM-SP 183549. PROTOCOLO 7 DIAS é o maior elemento da página. O valor aparece escrito normal, sem risco por cima. De 18,8 a 20,0 s nada se move.

REGRAS DE TEXTO

- Use as quebras de linha dadas. Nenhuma palavra curta sozinha numa linha.
- Nenhuma frase entre aspas. Sem travessão. Sem emoji.
- Nenhuma frase começa com ele ou ela.
- Nunca usar: cura, transforme, manipuladora, narcisista, tóxico, pisar em ovos.
- Nenhum resultado inventado: sem porcentagem, sem número de alunos, sem depoimento, sem preço riscado, sem contagem regressiva, sem últimas vagas.
- Nada de interface de player. Nenhuma moldura de canto nem rótulo decorativo além dos descritos. Sem logotipo: a assinatura é o rodapé.

ÁREA SEGURA

Todo texto, inclusive durante as entradas e os movimentos de câmera, fica a pelo menos 5% da borda esquerda, 12% da borda direita, 8% do topo e 20% da base. Meça por código nos 600 quadros (caixa de cada elemento de texto depois da transformação da câmera) e me diga as margens mínimas encontradas.

ENGENHARIA

1. Tudo calculado a partir do tempo, com seek determinístico. Sem transição CSS solta, sem timer, sem estado guardado entre quadros. Todo estado inicial definido em t = 0.
2. Um mundo só, com duas telas de altura (cenas 1 a 3 em cima, cenas 4 e 5 embaixo), e uma única transformação de câmera.
3. Toda passagem leva um elemento junto: a faixa vira os cartões, o cartão D vira a página, a barra coberta vira as sete abas.
4. Nos movimentos rápidos (câmera descendo, cartão D crescendo), 8 subquadros por quadro misturados com ffmpeg tmix. Nos trechos de leitura, sem mistura, para a letra ficar nítida.

SOM

Só efeitos da biblioteca memoria/sfx/, baixos, sem grave, sem impacto. Alinhe cada um pelo pico medido do arquivo, com erro de no máximo 1 quadro.

- 0,40 s, faixa O QUE VOCÊ FAZ?: editorpro/HUD_Pop-Up2.mp3, pico em -27 dBFS.
- 3,00 s, título encolhe: editorpro/Whoosh_Swipe9.mp3, pico em -27.
- 4,00 s, 6,20 s e 8,40 s, toques: editorpro/Futurista_Click7.mp3, pico em -28.
- 4,13 s, 6,33 s e 8,53 s, carimbos: gerados/Carimbo_tipografico_papel.mp3, uma batida diferente por carimbo (as de 0,25 s, 1,45 s e 2,65 s do arquivo), com passa-alta em 150 Hz, pico em -17.
- 10,60 s, câmera desce: editorpro/Whoosh_Fino6.mp3, pico em -27.
- 12,20 s: editorpro/Riser_Whoosh_Perfeito.mp3, começando aqui para o auge do arquivo (2,9 s) cair em 15,10 s, no toque do cartão D; pico em -24; corte a cauda com fade até 16,0 s.
- 15,10 s, toque no D: editorpro/Futurista_Click7.mp3, pico em -28.
- 15,20 s, cartão D cresce: editorpro/Whoosh_Swipe9.mp3, pico em -27.
- 16,00 s, título da página final: editorpro/HUD_Pop-Up2.mp3, pico em -27.
- 17,80 s, botão: editorpro/Futurista_Click4.mp3, pico em -28.

Os cartões nascendo e as abas acendendo ficam sem som, para não virar clique em série. Menos de 10% da energia dos efeitos abaixo de 120 Hz.

Trilha: se existir entregas/anuncio-protocolo-quiz/trilha.mp3 (ou .wav), use por baixo, com os efeitos por cima, e feche o mix em -14 LUFS por ganho linear medido, pico até -1 dBTP, sem loudnorm dinâmico. Se não existir, entregue só com os efeitos nos picos acima, sem normalizar para -14, e me mande um prompt para o Suno de até 400 caracteres, com marcação de tempo, volume estável, nem triste nem pesado.

CONFERÊNCIA ANTES DE ENTREGAR

Abra em tamanho real o primeiro quadro, o último e os seis quadros de conferência. Confira: BORDERLINE é a maior palavra do quadro 0; os três carimbos não cobrem o texto das opções; o texto do cartão D não aparece em nenhum quadro; nenhuma linha some antes de dar tempo de ler; não há quadro solto piscando entre as cenas; cada texto está escrito letra por letra como no texto travado; todo texto está na área segura. Rode a seção de vídeo do checklist-entrega.

ENTREGA, TUDO NA MESMA MENSAGEM FINAL

1. O MP4 em 1080x1920, enviado aqui no chat (tem que ficar abaixo de 30 MB).
2. A capa: o quadro de 2,0 s em PNG 1080x1920.
3. O texto do anúncio abaixo, em texto puro, fora de bloco de código, sem mudar nada.
4. O veredito, uma vez: feed ou teste, com o risco principal em uma linha.
5. O prompt do Suno, se não houver trilha.

Texto principal do anúncio: Você cede pra acabar com a gritaria. Ou discute cada detalhe. Ou sai de casa sem avisar. Quem convive com borderline costuma cair em um desses três papéis, muitas vezes por cansaço. O Protocolo 7 Dias ensina a quarta resposta. Um procedimento por dia, aplicado por você. Quem tem borderline não precisa assistir nem concordar. Garantia de 7 dias. Conteúdo educativo. Não substitui avaliação nem tratamento.

Título do anúncio: Protocolo 7 Dias, um procedimento por dia

Depois de entregar, registre a peça em memoria/correcoes.md no main, como manda o CLAUDE.md.
