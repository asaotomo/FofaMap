#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$ROOT"
for file in pyproject.toml fofamap.py install.sh scripts/check_installation.py scripts/install_lifecycle.sh scripts/register_command.py; do
  if [ ! -f "$file" ]; then
    echo '请将完整压缩包解压到本地文件夹后再启动。 / Extract the entire ZIP into a local folder before starting.' >&2
    exit 2
  fi
done
# Keep first-launch installation out of CLI output, prompts and redirected input.
if [ -L .venv ] || [ -L .venv/bin ] || [ -L .venv/pyvenv.cfg ] || [ -d .venv/Scripts ] || \
   [ ! -x .venv/bin/python ] || [ ! -x .venv/bin/fofamap ] || [ -e .venv/.fofamap-preparing ] || \
   ! "$ROOT/.venv/bin/python" -I scripts/check_installation.py --ready >/dev/null 2>&1; then
  bash "$ROOT/install.sh" --quick-start </dev/null >&2
fi
exec "$ROOT/.venv/bin/python" "$ROOT/fofamap.py" "$@"
