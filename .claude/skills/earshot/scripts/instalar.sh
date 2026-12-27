#!/bin/sh
# Instala o Earshot e imprime EARSHOT=<caminho> na última linha. Repetir é seguro.
#   sh instalar.sh         só criar sons
#   sh instalar.sh ouvir   também ouvir e descrever áudio (torch e modelos, download grande)
set -e
C=613c86743cc912c1dbbbf7a8c54ac472184b5b05
D="$HOME/.ferramentas/earshot"
P="earshot @ git+https://github.com/Leonxlnx/earshot@$C"
command -v uv >/dev/null || { echo "Falta o uv: pip install uv"; exit 1; }
if [ "$(cat "$D/.commit" 2>/dev/null)" != "$C" ]; then
  uv venv --quiet --clear --python 3.13 "$D"
  uv pip install --quiet --python "$D/bin/python" "$P"
  echo "$C" > "$D/.commit"
fi
if [ "$1" = ouvir ]; then
  uv pip install --quiet --python "$D/bin/python" "earshot[listen] @ git+https://github.com/Leonxlnx/earshot@$C"
  "$D/bin/earshot" doctor --fetch
fi
echo "EARSHOT=$D/bin/earshot"
