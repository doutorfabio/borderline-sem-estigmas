#!/bin/sh
# Instala o Blender sem tela (pacote bpy) e imprime PYTHON=<caminho> na última linha.
# Repetir é seguro: se já estiver instalado, só imprime o caminho.
set -e
V=5.3.1
D="$HOME/.ferramentas/blender"
if ! "$D/bin/python" -I -c "import bpy,sys; sys.exit(bpy.app.version_string.split()[0] != '$V')" >/dev/null 2>&1; then
  command -v uv >/dev/null || { echo "Falta o uv: pip install uv"; exit 1; }
  uv venv --quiet --clear --python 3.13 "$D"
  uv pip install --quiet --python "$D/bin/python" "bpy==$V"
  "$D/bin/python" -I -c "import bpy" >/dev/null
fi
echo "PYTHON=$D/bin/python"
