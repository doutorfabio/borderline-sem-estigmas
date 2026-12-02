# Reel Big Five: borderline e sem empatia

Montagem em HTML renderizada quadro a quadro (Playwright + ffmpeg), 1080x1920, 24 qps, 57 s.
Texto, fontes e tese: `memoria/wiki/ideias/big-five-borderline-e-sem-empatia.md`. Entrega: `entregas/reel-big-five-sem-empatia/`.

## Material de origem (Higgsfield, não fica no repositório)

- Clipes do Seedance 2.5 (480p, 20 s): borderline `de04b8e3-c6b3-402b-939a-4933d0f048e2`, fecho `ac59aa3f-230f-4817-8995-17ffc524d437`, sem empatia `a25c4dd1-0dd9-49d5-97f2-6ef9dfbdde9b`.
- Ampliados para 1080p (bytedance, preset aigc): `7a5f4d3a-9f1b-4f30-8b86-db913b745848` (a), `bb442ea2-68da-4065-919f-dee9189dbaca` (b), `5f336bff-ff2b-41b4-863a-8abda7974c33` (c).
- Narração: voz clonada Fabio (seed_audio, elemento `7cfd6a01-db67-4d1b-89fc-481330e72e8d`), take único `a219e5c5-0c8b-4aa3-bb52-f26cd58944f6`, 54,6 s. Cópia em `audio/narracao_take_a219e5c5.m4a`.

## Como refazer

1. `npm install` nesta pasta (fontes).
2. Baixar os três clipes ampliados para `up/a.mp4`, `up/b.mp4`, `up/c.mp4` e extrair os quadros:
   `ffmpeg -i up/a.mp4 -vf scale=1080:1920 -q:v 2 -start_number 1 frames/a/%04d.jpg` (idem b e c).
3. Narração: `audio/retime.py` ajusta as pausas dentro do silêncio (máximo de 0,36 s entre frases, 2,3 s e 2,2 s nos dois momentos só de texto) e escreve `timing.js` com o tempo de cada palavra. `words.json` veio do faster-whisper small rodado no sandbox do Higgsfield.
4. `node safe.js` mede a área segura de todo texto em todos os quadros (esquerda 54, direita 950, base 1536).
5. `node render.js all 4` grava os quadros em `out/` e o plano de efeitos em `plan.json`. `audio/mix.py` mixa voz e efeitos de `memoria/sfx/` em -14 LUFS.
6. `ffmpeg -framerate 24 -i out/%05d.jpg -i audio/mix.wav -c:v libx264 -crf 19 -maxrate 3500k -bufsize 7000k -pix_fmt yuv420p -c:a aac -b:a 192k saida.mp4`

Para trocar a narração (por exemplo, pela voz gravada por ele): transcrever com tempo por palavra, salvar em `audio/words.json`, rodar os passos 3 a 6. As cenas se ajustam sozinhas ao tempo das frases.
