#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker não encontrado. Instale/ative o Docker Desktop com integração WSL2." >&2
  exit 1
fi
if ! docker compose version >/dev/null 2>&1; then
  echo "Docker Compose v2 não encontrado." >&2
  exit 1
fi

if [[ ! -f .env ]]; then
  if command -v openssl >/dev/null 2>&1; then
    KEY="$(openssl rand -hex 32)"
  else
    KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
  fi
  umask 077
  cat > .env <<ENV
LOCAL_BACKEND_API_KEY=${KEY}
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
DEEPSEEK_API_KEY=
MOONSHOT_API_KEY=
ENV
  echo "Arquivo .env criado com chave local exclusiva."
fi

printf '\nConstruindo e iniciando o ULTRON...\n'
docker compose up --build -d
printf '\nULTRON iniciado.\n'
printf 'Painel central:     http://localhost:3000\n'
printf 'Agent Zero:         http://localhost:5080\n'
printf 'OpenHands Canvas:   http://localhost:8000/canvas\n'
printf '\nPrimeiro build compila o Open Interpreter e pode levar algum tempo.\n'
printf 'Ver logs: docker compose logs -f\n'
