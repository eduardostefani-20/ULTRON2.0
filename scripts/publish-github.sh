#!/usr/bin/env bash
set -Eeuo pipefail

SOURCE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
REPO_URL="${ULTRON_GITHUB_REMOTE:-https://github.com/eduardostefani-20/ULTRON2.0.git}"
BRANCH="${ULTRON_GITHUB_BRANCH:-agent-stack-cloud}"

for f in render.yaml README.md UPSTREAMS.md; do
  [[ -f "$SOURCE_DIR/$f" ]] || { echo "ERROR: pacote ULTRON inválido (faltou $f)." >&2; exit 1; }
done
for d in agent-zero openhands-agent-canvas openinterpreter; do
  [[ -d "$SOURCE_DIR/vendor/$d" ]] || { echo "ERROR: faltou vendor/$d." >&2; exit 1; }
done
command -v git >/dev/null 2>&1 || { echo "ERROR: Git é necessário." >&2; exit 1; }
if ! git config user.name >/dev/null || ! git config user.email >/dev/null; then
  echo 'Configure git config --global user.name e user.email antes de publicar.' >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
cleanup() { rm -rf "$TMP_DIR"; }
trap cleanup EXIT

git clone --branch main --single-branch "$REPO_URL" "$TMP_DIR/repo"
cd "$TMP_DIR/repo"
if git ls-remote --exit-code --heads origin "$BRANCH" >/dev/null 2>&1; then
  echo "ERROR: A branch '$BRANCH' já existe. Defina ULTRON_GITHUB_BRANCH com outro nome." >&2
  exit 1
fi
git switch -c "$BRANCH"

# Copy the complete package, including all three source trees under vendor/.
# Exclude credentials and generated build artifacts only.
tar -C "$SOURCE_DIR" \
  --exclude='./.git' --exclude='./.env' --exclude='./.gitmodules' \
  --exclude='*/.git' --exclude='*/node_modules' --exclude='*/target' \
  --exclude='*/.venv' --exclude='*/__pycache__' --exclude='*.pyc' \
  --exclude='*.log' -cf - . | tar -C "$TMP_DIR/repo" -xf -
rm -f .gitmodules
git add -A
git commit -m "Integrate Agent Zero, OpenHands Canvas and Open Interpreter"
git push -u origin "$BRANCH"
echo "Publicado: https://github.com/eduardostefani-20/ULTRON2.0/tree/$BRANCH"
echo "No Render: crie um Blueprint apontando para essa branch e para render.yaml."
