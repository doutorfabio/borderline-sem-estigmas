---
name: earshot
description: Cria efeito sonoro por código a partir de um catálogo de 922 sons (porta, passos, papel, chave, chuva, clique, whoosh, ambiente). Use sem esperar o Dr. Fabio pedir sempre que um Reel, vídeo ou animação precisar de um som que não existe em memoria/sfx, e quando ele pedir efeito sonoro, SFX ou som ambiente. Não faz trilha musical (isso é Suno) nem voz.
---

# Earshot: 922 efeitos sonoros

1. **Primeiro a biblioteca dele.** Leia `memoria/sfx/README.md`. Se houver som que sirva, use e pare aqui.
2. Rode `sh "<pasta desta skill>/scripts/instalar.sh"`. A última linha traz `EARSHOT=<caminho>`.
3. Peça em inglês, com o objeto primeiro: `"$EARSHOT" make "a wooden door closing softly" -o porta.wav`. Para procurar: `"$EARSHOT" sounds --search door`.
4. Leia a resposta. Só `clean` serve. Se disser `makes no X`, o som é um substituto: tente outra palavra ou `build` (ver `MANUAL.md`).
5. Meça a energia abaixo de 120 Hz. Regra dele: sem grave, sem impacto, sem boom e sem glitch, salvo pedido. Passa-alta quando precisar.
6. Nível: o padrão de `memoria/efeitos-video-aprovados.md`, abaixo da voz, vídeo final em -14 LUFS. Poucos efeitos, cada um preso a algo que aparece na imagem.
7. Som usado em peça vai para `memoria/sfx/gerados/`, com o pedido, a duração e a medição no README de lá.

O catálogo escolhe o som, mas o Claude não ouve o resultado. `instalar.sh ouvir` acrescenta a escuta por modelo, com cerca de 1,1 GB de download só dos modelos. Só vale quando medir não bastar.

`MANUAL.md` é o manual completo, em inglês. As regras de `memoria/` prevalecem sobre ele.

Origem: github.com/Leonxlnx/earshot, licença MIT, commit 613c867.
