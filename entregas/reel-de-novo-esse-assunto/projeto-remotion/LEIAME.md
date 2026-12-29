# Reel De novo esse assunto?

1. `npm install`
2. `npm run studio` abre o vídeo para ajuste; `npm run render` exporta em `out/reel.mp4`.

- `src/dados.ts`: legenda palavra por palavra, tempos dos B-rolls, zooms e cores.
- `src/Reel.tsx`: os quatro momentos de texto grande, enquadramento dos B-rolls e sons.
- `src/Papel.tsx`: tira rasgada, marca-texto, retícula e rasgo de transição.
- `public/`: cópias já tratadas (cor, voz limpa, recorte em papel). Os originais não foram alterados.
- `quadros.mjs`: exporta quadros soltos para conferência, por exemplo `node quadros.mjs 0 170 740`.

O arquivo final passou por mais uma compressão no ffmpeg, para caber em 30 MB.
