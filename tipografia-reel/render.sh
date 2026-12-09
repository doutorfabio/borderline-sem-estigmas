#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out/stills
npx remotion render src/index.ts TudoNada out/tudo-nada.mp4 --codec=h264 --crf=18 --muted --log=error
npx remotion render src/index.ts NaoECulpaSua out/nao-e-culpa-sua.mp4 --codec=h264 --crf=18 --muted --log=error
for f in 20 60; do
  npx remotion still src/index.ts TudoNada "out/stills/tudo-nada-f$f.png" --frame=$f --log=error
  npx remotion still src/index.ts NaoECulpaSua "out/stills/nao-e-culpa-sua-f$f.png" --frame=$f --log=error
done
