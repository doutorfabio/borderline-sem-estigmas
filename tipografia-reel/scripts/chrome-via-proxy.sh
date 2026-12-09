#!/usr/bin/env bash
# Só para ambientes em que a saída HTTPS passa por proxy (ex.: sessão em nuvem).
# A Remotion abre o Chrome com conexão direta; aqui trocamos isso pelo proxy do
# ambiente para o @remotion/google-fonts conseguir baixar a Archivo Black.
SHELL_BIN="${REMOTION_CHROME_BIN:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}"
args=()
for a in "$@"; do
  case "$a" in
    --no-proxy-server|--proxy-server=*|--proxy-bypass-list=*) ;;
    *) args+=("$a") ;;
  esac
done
exec "$SHELL_BIN" --proxy-server="$HTTPS_PROXY" "${args[@]}"
