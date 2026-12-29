# Biblioteca de efeitos sonoros do Dr. Fabio

Pedido dele em 07/11/2026: "Faz uma pasta com esses pra usar sempre esses e os anteriores / Quando houver necessidade".
Esta é a biblioteca padrão de Sfx. Use estes arquivos primeiro; sintetizar ou baixar outro só quando nenhum daqui servir.

## editorpro/ (pacote EditorPro enviado por ele em 07/11/2026)

Uso livre, no nível baixo de sempre (efeito abaixo da voz, com ducking):
- Whoosh_Swipe9.mp3 (0,6 s): troca de cena, entrada de b-roll. Curto e limpo. Usado no Reel Quantas ele já atendeu.
- Whoosh_Fino6.mp3 (1,4 s): troca de cena mais suave, alternar com o Swipe9.
- Whoosh_Gelo.mp3 (2,5 s), Whoosh_Reverso.mp3 (2,3 s), Whoosh_Abafado.mp3 (3,2 s), Whoosh_Metal_Curto.mp3 (4,9 s): variações de whoosh; cortar o trecho útil.
- Futurista_Click4.mp3, Futurista_Click7.mp3 (0,8 s): clique de legenda-chave, zoom, marcação.
- HUD_Pop-Up2.mp3 (0,7 s): entrada de cartão, etiqueta, CTA.
- UI_Interface6.mp3 (2,1 s): tela, celular, notificação, interface.
- Shutter_Camera.mp3, Shutter_Camera2.mp3 (0,8 a 0,9 s), Shutter_Vintage4.mp3 (3,5 s), Digital_Camera2.mp3 (1,1 s): foto, recorte que aparece, colagem que se fixa.
- Riser_Ouro_Curto.mp3 (2,8 s): subida curta antes de uma revelação.
- Riser_Whoosh_Perfeito.mp3 (7,8 s; sobe de 0 a 2,9 s, auge em 2,9 s, cauda até 5 s; sem grave): subida de ar por baixo de uma sequência que cresce. Veio do Drive em 19/11/2026 (arquivo solto do pacote EditorPro) para o filme tipográfico do Protocolo 7 Dias. Medição: o Riser_Ouro_Curto tem 41% da energia abaixo de 120 Hz e o auge logo em 0,4 s; para subida longa, usar este.

Ambiente (cama baixa, só quando a cena pedir lugar):
- Ambiente_Sala_de_Espera2.mp3 (12 s): consultório, espera, serviço de saúde.
- Ambiente_Escola.mp3 (10 s): escola, adolescente.
- Ambiente_Chuva_Forte_Abafado.mp3 (14 s): noite, isolamento, casa.

Só com pedido dele (regra: sem grave, sem impacto, sem boom):
- Whoosh_Abafado_Grave.mp3, Whoosh_Trovao.mp3, Impacto_Hit6.mp3, Suspense_Intenso.mp3.

## Anteriores
- Biblioteca da skill media-use: `.claude/skills/media-use/audio/assets/sfx/` (whoosh-short, click-soft, pop, typing, key-press etc.).
- Os whooshes EditorPro de 30/10 nunca foram salvos no repositório; se ele mandar de novo, colocar aqui em editorpro/.
- Sons de papel e de porta de madeira sintetizados por código: `videos/profissionais-colagem/renders/narrado/sfx.py` (branch claude/stoic-babbage-8vvmqz).

## gerados/ (efeitos que ele gerou por prompt em 16/11/2026 para o Reel dos cinco itens)

Escolhidos por medição entre duas versões de cada. Secos, sem grave. Usar no nível de sempre (pico abaixo da média da voz, com ducking).
- Fio_de_aco_esticando.m4a (2,6 s; som útil de 0,17 a 1,5 s): algo pendurado, tensão, afastamento.
- Moeda_girando_ate_parar.m4a (4,0 s; gira até 1,3 s, batidas em 1,37, 1,63, 1,94 e 2,41 s, clique final em 2,96 s): repetição, volta, espera que assenta.
- Letreiro_de_aeroporto.m4a (4,4 s; corrida de 0,05 a 3,75 s, batida final em 4,10 s): lista, troca de palavra, letreiro correndo.
- Ficha_deslizando_e_carimbo.m4a (11,5 s; deslize em 1,55 s, carimbo limpo em 3,24 s; o resto são batidas repetidas): ficha, papel, registro.
- Rising Ticks não foi guardado: as duas versões vieram graves.

## gerados/ em 30/11/2026 (Reel injustiça, por prompt do Claude)

- Carimbo_tipografico_papel.mp3 (8,0 s; cinco batidas secas de 0,1 a 0,15 s em 0,25, 1,45, 2,65, 4,8 e 7,0 s; 28% abaixo de 120 Hz, usar com passa-alta em 150 Hz): palavra que assenta, card de tipografia, carimbo. Usado uma batida diferente por card, no quadro de impacto, pico em -17 dBFS.
- Batida_na_mesa_e_copos.mp3 (8,0 s; pancada grave de 0,3 a 0,9 s, 58% abaixo de 120 Hz, não usar sem pedido; tilintar de copos e talheres de 5,5 a 6,9 s, quase tudo acima de 4 kHz): depois de batida na mesa, susto à mesa. Usado o tilintar de 5,46 a 6,42 s logo depois da batida, pico em -20 dBFS. Conferir o espectro por evento: o arquivo tem dois sons diferentes.

## gerados/ em 07/12/2026 (Reel Vergonha mora, um prompt só com seis sons em fila)

Pedido dele: "um prompt com todos os Sfx seguidos no msm áudio que vc quer com um segundo de diferença entre eles pra vc poder cortar e usar". O gerador não respeitou a fila de seis sons com 1 s entre eles: cada arquivo veio com cinco eventos em tempos soltos. Identificados por medição (o Claude não ouve o áudio), cortados por evento.

- Foley_casa_A.mp3 (24,0 s; zumbido baixo o arquivo inteiro, tirar com passa-alta):
  - 2,37 a 3,08 s: porta fechando com trinco (estalos em 2,50 e 2,57, o forte em 2,81 s; pico -21 dBFS; 24% abaixo de 120 Hz, usar passa-alta em 150 Hz). Usado quando a porta do quarto fecha na imagem.
  - 7,54 a 10,23 s: 27 estalos finos seguidos, tudo acima de 2,7 kHz, muito baixos (pico -45 dBFS; usar com passa-alta em 2 kHz e cerca de +28 dB): elástico esticando, letra que estica. Usado de 8,18 a 9,75 s enquanto a palavra cresce.
  - 10,72 s: um estalo seco isolado (pico -46 dBFS): palavra que assenta.
  - 14,26 a 14,98 s: sete cliques com corpo entre 3 e 4 kHz. Não usado.
  - 16,43 a 18,17 s: estalos finos. Não usado.
  - 22,7 a 23,1 s: pancada grave (73% abaixo de 120 Hz). Não usar sem pedido.
- Foley_casa_B.mp3 (24,0 s; ronco abaixo de 175 Hz o arquivo inteiro, usar passa-alta em 200 Hz):
  - 0,06 a 0,66 s: pancada grave (85% abaixo de 120 Hz). Não usar sem pedido.
  - 7,77 a 8,37 s: porta fechando (estalos em 7,79 e 8,10, o forte em 8,165 s; pico -15 dBFS). Usado quando a porta de casa fecha na imagem.
  - 18,70 a 19,35 s: três batidas metálicas claras (18,875, 19,005 e a forte em 19,17 s; pico -9,5 dBFS; 2% abaixo de 120 Hz): chave, fechadura. Usado na entrada da imagem da chegada em casa.
  - 21,89 a 23,16 s: estalos finos em torno de 8 kHz, o mais forte em 22,60 s (pico -40 dBFS): risco de caneta, linha sendo traçada. Usado de 22,45 a 22,95 s.
  - 12,8 a 16,3 s: quase inaudível. Não usado.
- Lição: pedir os sons em fila num prompt só não garante a fila. Medir os eventos de cada arquivo antes de cortar, e sincronizar som de porta com o quadro em que a porta fecha na imagem.

## No Drive dele (conferido em 19/11/2026)

Fala dele: "Drive tem Swoosh, huds, clicks etc".
- O pacote EditorPro completo está no Drive como arquivos soltos compartilhados por assetseditorpro (nome termina em `_byEditorPro.mp3`): Futurista Click 1 a 10, HUD Pop-Up 1 a 6, HUD Sound 1 a 15, HUD Rise Fino Crescente (tom fino de 2 kHz que cresce por 5 s), HUD Pulso Relógio, HUD Alerta, HUD Acerto e Erro Pop-Up, Riser Whoosh Perfeito, entre outros. Achar pelo conector com `mimeType contains 'audio/' and title contains 'HUD'` (ou Click, Whoosh, Riser), com página pequena: cada página grande custa muito contexto.
- Pastas: `SFX_PunchRole` (glitch) e `SFX_OVERLAYS` (warp), também do EditorPro; `Efeitos – padrão Dr. Fabio` (clique e whoosh do padrão de 06/10).
- Como baixar sem gastar contexto: `curl -L "https://drive.google.com/uc?export=download&id=<id>" -o arquivo.mp3`. Funciona para os arquivos do EditorPro (link aberto). Não usar `download_file_content` para áudio: devolve o arquivo em base64 dentro da conversa.
- O que for usado numa peça entra aqui em `editorpro/`, com duração e medição.

## Vindos do Drive em 20/11/2026 (Reel dissociação)

- Riser_Reverso.mp3 (5,1 s; pico em 0,9 s e cauda longa; 0% abaixo de 120 Hz): chegada, volta, corte que traz de volta. Pico posto no corte.
- Ambiente_Abafado.mp3 (10,1 s; muito baixo, -49 dB RMS; centroide 333 Hz): som de debaixo d'água, trecho dissociado, isolamento.
- WARP_SFX_02.wav (1,0 s; 67% abaixo de 120 Hz): distorção de imagem, troca de estado. Usar só com passa-alta em 180 Hz (regra sem grave).
- Glitch_01.wav (0,8 s; 69% abaixo de 120 Hz): falha, apagão, texto se desfazendo. Usar só com passa-alta em 250 Hz.

## gerados/ em 03/12/2026 (Reel Foge de elogio, por prompt do Claude, gerados por ele no Venice)

- Relogio_tique_seco.mp3 (8,0 s; tiques em 0,12, 1,10, 2,09, 3,06, 4,05 s e depois a cada ~1 s; 47% abaixo de 120 Hz por zumbido de fundo, usar só com passa-alta em 300 Hz): espera, tempo passando, quanto tempo falta. Usados quatro tiques, o primeiro no corte de 13,03 s.
- Ding_suave_1500Hz.mp3 (8,0 s; tom de 1500 Hz, pico em 0,27 s, cai até ~3 s; 0% abaixo de 120 Hz): frase final, palavra que fecha. Usado só 1,6 s, com fade, no respiro antes de Só obrigado.
- O terceiro arquivo (pedido como tape stop) veio como chiado agudo de 1,9 s, sem queda de tom. Não guardado.

## gerados/ em 09/12/2026 (Reel 5 coisas que o borderline aprendeu em casa, por prompt do Claude)

Identificados por medição (o Claude não ouve o áudio). Níveis finais citados são picos no vídeo a -14 LUFS.
- Clique_numero_rimshot.mp3 (2,0 s; um evento de 0 a 0,12 s; 87% abaixo de 120 Hz): usar só 0 a 0,35 s com passa-alta duplo em 150 Hz, fica um toque seco. Usado na entrada de cada número 1 a 5, com o tom variando levemente (velocidade 0,94 a 1,05), pico -19 dBFS.
- Chaves_e_fechadura.mp3 (4,0 s; molho de chaves de 0,64 a 1,39 s e em 2,1 s, tudo acima de 10 kHz; fechadura de 2,63 a 2,96 s; giro forte de 3,09 a 3,67 s): passa-alta em 180 Hz. Usado na porta, chaves quando ele fala barulho da chave, giro antes do corte, pico -23 dBFS.
- Cobertor_no_sofa.mp3 (3,0 s; contínuo; 73% abaixo de 120 Hz): só com passa-alta duplo em 200 Hz. Usado na entrada da cena da mãe no sofá, pico -27 dBFS.
- TV_CRT_desligando.mp3 (2,0 s; estalo em 0,05 s, chiado de 15,6 kHz e zumbido de 600 Hz caindo até 2 s): passa-baixa em 13 kHz. Usado na troca de TUDO para NADA, pico -21 dBFS.
- Papel_na_mesa_grave.mp3 (1,0 s; 99% abaixo de 120 Hz, quase só baque grave): fraco sozinho; usado com passa-alta em 130 Hz e somado a uma batida do Carimbo_tipografico_papel no encaixe do cartão NÃO É CULPA SUA, pico somado -19 dBFS.

## gerados/ em 29/12/2026 (Reel De novo esse assunto, por código na skill earshot)

O Claude não ouviu o áudio; dados por medição.
- Papel_rasgando_curto.wav (0,55 s; pico em 0,15 s; 0% abaixo de 120 Hz) e Papel_rasgando.wav (0,86 s; pico em 0,18 s; 0% abaixo de 120 Hz): pedido "a sheet of paper being torn in two". Transição de papel rasgado, pico em -25 dBFS no vídeo.
- Papel_batendo_na_mesa.wav (0,36 s; pico em 0,11 s; 7% abaixo de 120 Hz): pedido "a playing card dealt onto a table". Tira de papel que entra, pico em -27 dBFS.
