# Reel Mesma queixa (30/11/2026)

Montagem a partir do clipe do Higgsfield (16,04 s, 480x854, 24 fps). Final: `reel-mesma-queixa.mp4`, 18,53 s, 1080x1920, 30 fps, H.264 CRF 18, AAC 192 kbps, -14 LUFS, pico real -2,2 dBTP.

## Cortes (linha do tempo final, 30 fps)

| Cena | Início | Fim |
|---|---|---|
| Visita 1, suéter verde | 0,00 | 3,37 |
| Visita 2, jaqueta jeans | 3,37 | 6,30 |
| Visita 3, casaco e chuva | 6,30 | 9,33 |
| Mãe de cardigã bege | 9,33 | 13,63 |
| Filha no sofá com o prato | 13,63 | 16,03 |
| Último quadro congelado | 16,03 | 18,53 |

## Textos

| Texto | Tipo | Entra | Sai |
|---|---|---|---|
| Três consultas com a mesma queixa. | grande, 89 px | 0,00 | 2,30 |
| Toma isso aqui. | legenda, 44 px | 2,30 | 3,08 |
| Você é muito sensível. | legenda | 4,12 | 5,38 |
| Toma isso aqui. | legenda | 5,44 | 6,12 |
| Você é muito sensível. | legenda | 7,12 | 8,22 |
| Toma isso aqui. | legenda | 8,22 | 9,10 |
| Doutora, parabéns. | legenda | 9,70 | 11,04 |
| Agora sim, ela está ótima. | legenda | 11,72 | 13,50 |
| Ela parou de reclamar. | grande, 70 px | 13,63 | 18,53 |
| O motivo continua em casa. | grande, 70 px | 14,43 | 18,53 |

Fonte Archivo Bold (largura 84), branca, sombra suave em duas passadas. Margens medidas por código: nenhuma camada a menos de 12,8% das laterais, 45% do topo e 37% da base. A primeira frase da visita 1 (1,12 a 2,24 s) fica sem legenda porque o texto grande está na tela; ela está no `legendas.srt`.

## SFX (Epidemic Sound, pela busca do Higgsfield)

| Faixa | Som | Tempo | Nível |
|---|---|---|---|
| relogio.wav | Clocks, Tick, Ticking Wall Clock | 0,00 a 9,33, um tique por segundo (0,09; 1,10; ... 9,10), para seco no corte da mãe | pico -28 dBFS; -34 sob a fala |
| papel.wav | Paper, Friction, Sheet, Laminated, Slide On Wooden Table | 1,07 a 1,67; 4,33 a 4,79; 7,24 a 7,83 (da descida do papel até ele parar, medido quadro a quadro) | pico -24 dBFS |
| chuva.wav | Rain, Interior, Rain, Office, Glass Windows 01 | 6,30 a 9,33, entra e sai no corte | -30 dBFS RMS; -36 sob a fala |
| zumbido.wav | Ambience, Room Tone, Hotel Corridor, Electrical Hum 01 | 13,63 a 18,53 | -27 dBFS RMS |
| impactos.wav | Designed, Boom, Low Hit (encurtado para 0,7 s, com uma oitava acima somada) | 13,63 e 14,43 | picos -14 e -12 dBFS |
| voz_original.wav | áudio do clipe, +5,2 dB, limitador | 0,00 a 15,97; passa-baixa de 600 Hz a partir de 13,63 | falas em -15 dBFS RMS |

Ducking de 6 dB no relógio e na chuva enquanto há fala (ataque 40 ms, volta 250 ms); o papel já entra 6 dB abaixo. Somando as seis faixas em 0 dB no CapCut, o resultado é o master.

## Projeto para o CapCut (`projeto/`)

- `video_limpo.mp4`: 1080x1920, 30 fps, sem texto e sem áudio (fica fora do Git).
- `sfx/`: as seis faixas, WAV 48 kHz, todas começando em 0 s (fica fora do Git).
- `legendas.srt` e `textos_grandes.srt`.
- `textos/`: cada texto em PNG transparente 1080x1920, já na posição.
- `scripts/`: Python e ffmpeg usados.

## Imagem

- 24 para 30 fps com quadros intermediários recriados cena a cena (não mistura quadros nos cortes).
- 480x854 para 1080x1920: lanczos (1080x1922, corte de 1 px em cima e embaixo, sem esticar) e unsharp 5:5:0,55.
- Cor só nas três visitas: visita 1 saturação +10%; visita 2 saturação -12% e 12% menos dominante laranja; visita 3 gama 0,93 nos meios-tons. Mãe e sofá sem alteração.
