# Reel De novo esse assunto?

1. `npm install`
2. `npm run studio` abre o vídeo para ajuste; `npm run render` exporta em `out/reel.mp4`.

- `src/dados.ts`: respiros tirados, cenas, legenda palavra por palavra com o estilo de cada ênfase, zooms e efeitos sonoros. Tudo escrito no tempo da gravação.
- `src/Cenas.tsx`: telas só de tipografia e colagens.
- `src/Legenda.tsx`: legenda cinética (normal, tarja vermelha, tarja mostarda, palavra grande).
- `src/Reel.tsx`: ordem das cenas, B-rolls e sons.
- `src/Papel.tsx`: tira rasgada, marca-texto, retícula e rasgo de transição.
- `public/`: cópias já tratadas (cor, voz limpa, recorte em papel). Os originais não foram alterados.
- `quadros.mjs`: exporta quadros soltos para conferência, por exemplo `node quadros.mjs 0 170 740`.

O arquivo final passou por mais uma compressão no ffmpeg, para caber em 30 MB.

A versão com música é montada à parte: `trilha.py` mostra em que segundo do vídeo entra cada trecho da faixa.

## Capa e TV falhada (29/12/2026)

`Capa` é um still do Remotion. A versão com TV troca os quadros 730 a 744 pelos gerados em `tv.py` e o som por `tv_som.py`; o rasgo antes dos homens foi retirado de `Reel.tsx` e `dados.ts`. A versão aprovada antes (`-trilha.mp4`) ainda tem o rasgo.
