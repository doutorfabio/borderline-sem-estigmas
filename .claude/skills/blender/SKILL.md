---
name: blender
description: Cena, objeto, ambiente ou animação em 3D feitos no Blender por código, com 95 guias de especialista (modelagem, luz, câmera, materiais, render, animação, estilos). Use sem esperar o Dr. Fabio citar Blender quando a peça pedir 3D de verdade, como câmera que atravessa um ambiente, objeto que gira ou se desmonta, miniatura, letra com volume ou profundidade que imagem plana não dá, e também quando ele pedir 3D, Blender, maquete ou diorama. Não serve para gente realista nem para rosto (isso é Muse ou gravação real), nem para texto e gráfico planos (Remotion ou HyperFrames).
---

# Blender: 95 guias de 3D

1. Rode `sh "<pasta desta skill>/scripts/instalar.sh"` (menos de um minuto na primeira vez). A última linha traz `PYTHON=<caminho>`.
2. Leia `guias/blender-director/GUIA.md`, que indica os guias certos. Abra só os que a cena pede, em geral de dois a quatro: `guias/<nome>/GUIA.md`. `ls guias` mostra todos.
3. Escreva o script com `import bpy` e rode com esse `PYTHON`. Não há janela nem Blender MCP aqui: onde o guia mandar usar MCP, `execute_blender_code` ou captura da tela, use script e render de quadro parado.
4. Não há placa de vídeo. Use Cycles na CPU, comece com 16 a 64 amostras e redução de ruído. Renderize um quadro, meça o tempo, multiplique pelos quadros e diga o total ao Dr. Fabio antes de renderizar o vídeo.
5. Abra os quadros parados e olhe antes de mostrar. Vídeo só depois do ok dele nos quadros.
6. Render em PNG, montagem com ffmpeg, saída 1080x1920.

O que mais serve à marca: `camera-cinematography`, `lighting`, `materials`, `rendering`, `animation`, `set-dressing`, `prop-artist`, `isometric-style`, `stop-motion-craft-style`, `minimalist-style`, `liminal-space-style`. Os guias de jogo e de exportação para Unity, Unreal e Godot quase nunca servem.

As regras de `memoria/` prevalecem sobre qualquer guia.

Origem: github.com/arjun988/blender-skills, licença MIT, commit 357fc8f. Os arquivos SKILL.md de lá viraram GUIA.md para não encher a lista de skills.
