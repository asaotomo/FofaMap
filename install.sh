#!/usr/bin/env bash
# FofaMap: isolated Python installation and a user-level command on PATH.
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$ROOT"
INDEX_URL="${FOFAMAP_PIP_INDEX_URL:-}"
PYTHON_REQUEST="${FOFAMAP_PYTHON:-3.12}"
ACTION=''
INSTALL_LANGUAGE=''
QUICK_START=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --index-url) INDEX_URL="${2:?missing index URL}"; shift 2 ;;
    --python) PYTHON_REQUEST="${2:?missing Python executable/version}"; shift 2 ;;
    --action) ACTION="${2:?missing action}"; shift 2 ;;
    --language) INSTALL_LANGUAGE="${2:?missing language}"; shift 2 ;;
    --quick-start) QUICK_START=1; shift ;;
    --help|-h) printf '%s\n' 'Usage: bash install.sh [--language zh|en] [--action install|repair|uninstall] [--python PATH_OR_VERSION] [--index-url HTTPS_URL] [--quick-start]' 'For automatic local setup and launch, use bash start.sh.'; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; exit 2 ;;
  esac
done
case "$ACTION" in ''|install|repair|uninstall) ;; *) echo 'Action must be install, repair or uninstall.' >&2; exit 2 ;; esac
case "$INSTALL_LANGUAGE" in ''|zh|en) ;; *) echo 'Language must be zh or en.' >&2; exit 2 ;; esac
case "$INDEX_URL" in ''|https://*) ;; *) echo 'The package index must use HTTPS.' >&2; exit 2 ;; esac
[ -z "$INDEX_URL" ] || export PIP_INDEX_URL="$INDEX_URL"
if [ -z "${PIP_TIMEOUT:-}${PIP_DEFAULT_TIMEOUT:-}" ]; then export PIP_DEFAULT_TIMEOUT=75; fi
export UV_HTTP_TIMEOUT="${UV_HTTP_TIMEOUT:-90}"
[ -f pyproject.toml ] && [ -f fofamap.py ] || { echo 'Extract the entire source ZIP before installing.' >&2; exit 2; }
source "$ROOT/scripts/install_lifecycle.sh"
if [ "$QUICK_START" = 1 ]; then
  case "$ACTION" in ''|install) ACTION=install ;; *) echo 'Quick start only supports a local installation.' >&2; exit 2 ;; esac
  fofamap_choose_language </dev/null
else
  fofamap_choose_language
  [ "$ACTION" != cancel ] || { echo 'Cancelled / 已取消。'; exit 0; }
  fofamap_choose_action
fi
case "$ACTION" in cancel) echo 'Cancelled / 已取消。'; exit 0 ;; uninstall) fofamap_uninstall; exit $? ;; esac
if ! mkdir -p results/install || [ ! -w results/install ]; then
  fofamap_text '无法写入安装日志。请解压到有写入权限的本地文件夹。' 'Cannot write the log. Extract into a writable local folder.' >&2
  exit 1
fi
LOG="$ROOT/results/install/$(date +%Y%m%d-%H%M%S)-unix.log"
fofamap_install_logged() {
installation_exit() {
  if [ "$1" -ne 0 ]; then
    fofamap_text '安装中止。请检查网络和目录写入权限后重试，或运行 bash install.sh 进行修复。' \
      'Installation stopped. Check the network and folder permissions, then retry or run bash install.sh for repair.'
    printf '%s %s\n' "$(fofamap_text '日志：' 'Log:')" "$LOG"
  fi
}
trap 'installation_exit "$?"' EXIT
printf '\nFofaMap installation / %s %s\n' "$(uname -s)" "$(uname -m)"
if [ "$QUICK_START" = 1 ]; then
  fofamap_text '正在准备本地环境。请保持联网，无需管理员权限。' 'Preparing this folder. Stay online. No administrator rights needed.'
  # Automatic setup must not modify an external or unrelated virtual environment.
  if [ -L .venv ] || [ -L .venv/bin ] || [ -L .venv/pyvenv.cfg ] || [ -L .fofamap-tools ] || [ -d .venv/Scripts ]; then
    fofamap_text '检测到链接或其他系统的环境。请在本地新文件夹中解压。' 'Linked or non-Unix environment. Extract into a fresh local folder.'
    exit 2
  fi
  if [ -e .venv ] && ! fofamap_managed_environment "$ROOT" && \
     ! { [ -f .venv/.fofamap-preparing ] && [ ! -L .venv/.fofamap-preparing ] && [ "$(cat .venv/.fofamap-preparing)" = "$ROOT" ]; }; then
    fofamap_text '保留了已有的 .venv。请解压到新文件夹，或手动确认修复。' 'Kept an unverified .venv. Extract into a new folder or review it before manual repair.'
    exit 2
  fi
fi
fofamap_text '[1/6] 查找兼容的 Python（3.10–3.13、64 位）' '[1/6] Finding a compatible Python (3.10–3.13, 64-bit)'
compatible() { "$1" -c 'import sys,struct;sys.exit(not((3,10) <= sys.version_info < (3,14) and struct.calcsize("P")==8))' >/dev/null 2>&1; }
PYTHON=''
if [ -f .venv/pyvenv.cfg ] && [ -x .venv/bin/python ] && compatible "$ROOT/.venv/bin/python" && \
  "$ROOT/.venv/bin/python" -c 'import sys;sys.exit(sys.prefix == sys.base_prefix)' >/dev/null 2>&1; then
  PYTHON="$ROOT/.venv/bin/python"
elif [ -e .venv ] || [ -L .venv ]; then
  BACKUP=".venv.backup-$(date +%Y%m%d-%H%M%S)-$$"
  mv .venv "$BACKUP"
  printf 'Preserved incompatible environment: %s\n' "$BACKUP"
fi
if [ -z "$PYTHON" ]; then
  for candidate in "$PYTHON_REQUEST" "python$PYTHON_REQUEST" python3.13 python3.12 python3.11 python3.10 python3 python; do
    resolved="$(command -v "$candidate" 2>/dev/null || true)"
    # On a clean Mac this can be a developer-tools installer stub, not a Python runtime.
    if [ "$resolved" = /usr/bin/python3 ] && [ "$(uname -s)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; then
      continue
    fi
    if [ -n "$resolved" ] && compatible "$resolved"; then PYTHON="$resolved"; break; fi
  done
fi
if [ -n "$PYTHON" ] && [ ! -x .venv/bin/python ]; then
  if ! "$PYTHON" -m venv .venv; then
    [ ! -e .venv ] || mv .venv ".venv.incomplete-$(date +%Y%m%d-%H%M%S)-$$"
    PYTHON=''
  fi
fi
if [ ! -x .venv/bin/python ]; then
  fofamap_text '[2/6] 使用 uv 准备项目独立 Python' '[2/6] Preparing a project-local Python with uv'
  VERSION="$(cat scripts/uv-version.txt)"
  case "$(uname -s)/$(uname -m)" in
    Darwin/arm64) TARGET='aarch64-apple-darwin' ;;
    Darwin/x86_64) TARGET='x86_64-apple-darwin' ;;
    Linux/x86_64) TARGET='x86_64-unknown-linux-musl' ;;
    Linux/aarch64|Linux/arm64) TARGET='aarch64-unknown-linux-musl' ;;
    *) echo 'Supported systems: 64-bit macOS/Linux (x86_64 or ARM64).' >&2; exit 2 ;;
  esac
  TOOL_DIR="$ROOT/.fofamap-tools"
  UV="$TOOL_DIR/uv-$VERSION-$TARGET"
  if [ "$QUICK_START" = 1 ] && [ -e "$TOOL_DIR" ] && \
     { [ ! -f "$TOOL_DIR/.fofamap-managed" ] || [ -L "$TOOL_DIR/.fofamap-managed" ] || \
       [ "$(cat "$TOOL_DIR/.fofamap-managed")" != 'FofaMap managed tools v1' ]; }; then
    fofamap_text '保留了已有工具目录。请解压到新文件夹。' 'Kept an unverified tools directory. Extract into a new folder.'
    exit 2
  fi
  mkdir -p "$TOOL_DIR"
  printf '%s\n' 'FofaMap managed tools v1' > "$TOOL_DIR/.fofamap-managed"
  if [ ! -x "$UV" ]; then
    ARCHIVE="uv-$TARGET.tar.gz"
    EXPECTED="$(awk -v name="$ARCHIVE" '$2 == name {print $1}' scripts/uv-checksums.txt)"
    [ "${#EXPECTED}" -eq 64 ] || { echo 'Missing uv checksum.' >&2; exit 2; }
    TEMP_DIR="$(mktemp -d "$TOOL_DIR/download.XXXXXXXX")"
    URL="https://github.com/astral-sh/uv/releases/download/$VERSION/$ARCHIVE"
    if command -v curl >/dev/null 2>&1; then curl --fail --location --retry 2 --output "$TEMP_DIR/$ARCHIVE" "$URL"
    elif command -v wget >/dev/null 2>&1; then wget -O "$TEMP_DIR/$ARCHIVE" "$URL"
    else echo 'Install curl or wget and retry.' >&2; exit 2; fi
    if command -v shasum >/dev/null 2>&1; then ACTUAL="$(shasum -a 256 "$TEMP_DIR/$ARCHIVE" | awk '{print $1}')"
    elif command -v sha256sum >/dev/null 2>&1; then ACTUAL="$(sha256sum "$TEMP_DIR/$ARCHIVE" | awk '{print $1}')"
    else echo 'A SHA-256 verifier (shasum/sha256sum) is required.' >&2; exit 2; fi
    [ "$ACTUAL" = "$EXPECTED" ] || { echo 'uv checksum mismatch; download was not executed.' >&2; exit 2; }
    tar -xzf "$TEMP_DIR/$ARCHIVE" -C "$TEMP_DIR"
    cp "$TEMP_DIR/uv-$TARGET/uv" "$UV"
    chmod 755 "$UV"
    rm -rf -- "$TEMP_DIR"
  fi
  export UV_PYTHON_INSTALL_DIR="$TOOL_DIR/python"
  export UV_CACHE_DIR="$TOOL_DIR/cache"
  "$UV" python install --no-bin --no-registry "$PYTHON_REQUEST"
  "$UV" venv --managed-python --python "$PYTHON_REQUEST" "$ROOT/.venv"
else
  fofamap_text '[2/6] 使用项目独立环境' '[2/6] Using the project virtual environment'
fi
PYTHON="$ROOT/.venv/bin/python"
if [ "$QUICK_START" = 1 ] && [ ! -e .venv/.fofamap-preparing ]; then
  (set -C; printf '%s\n' "$ROOT" > .venv/.fofamap-preparing)
fi
"$PYTHON" -c 'import platform,sys;print("Python:",sys.version.split()[0],platform.machine());print("Executable:",sys.executable)'
fofamap_text '[3/6] 更新独立环境中的安装工具' '[3/6] Updating pip inside .venv'
if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
  "$PYTHON" -m ensurepip --upgrade
fi
PIP_OPTIONS=(--only-binary=:all: --disable-pip-version-check --no-input)
if [ "$QUICK_START" = 1 ]; then PIP_OPTIONS+=(--quiet); fi
"$PYTHON" -m pip install --upgrade pip "hatchling>=1.27" "editables>=0.5" "${PIP_OPTIONS[@]}"
fofamap_text '[4/6] 正在下载并安装依赖，首次可能需要几分钟，请保持窗口打开。' \
  '[4/6] Installing dependencies. Leave this window open. The first download may take a few minutes.'
PIP_ARGS=(--no-build-isolation -e "$ROOT" "${PIP_OPTIONS[@]}")
if [ "$ACTION" = repair ]; then PIP_ARGS+=(--force-reinstall); fi
"$PYTHON" -m pip install "${PIP_ARGS[@]}"
if [ "$QUICK_START" = 0 ]; then "$PYTHON" scripts/install_language.py --language "$INSTALL_LANGUAGE"; fi
fofamap_text '[5/6] 验证命令行和 MCP（不消耗查询或模型额度）' '[5/6] Verifying CLI and MCP without FOFA/model requests'
"$PYTHON" scripts/check_installation.py
if [ "$QUICK_START" = 1 ]; then
  "$PYTHON" scripts/register_command.py --local-only
  if [ ! -e .fofamap-language ] && [ ! -L .fofamap-language ]; then
    (set -C; printf '%s\n' "$INSTALL_LANGUAGE" > .fofamap-language)
  fi
  rm -f -- .venv/.fofamap-preparing
  fofamap_text '[6/6] 准备完成。下次仍可双击 start.command 或运行 bash start.sh。' \
    '[6/6] Ready. Use start.command or bash start.sh again next time.'
  exit 0
fi
"$PYTHON" scripts/register_command.py
rm -f -- .venv/.fofamap-preparing
export PATH="$HOME/.local/bin:$PATH"
if [ -t 0 ] && [ -z "${CI:-}" ]; then
  fofamap_text $'\n[6/6] 进入账号与模型配置，请按以下提示操作。' $'\n[6/6] Opening account and model setup. Follow the prompts below.'
  # Password prompts use the terminal directly, outside the installation log.
  if ! "$PYTHON" "$ROOT/fofamap.py" --setup-if-needed </dev/tty >/dev/tty 2>&1; then
    fofamap_text '账号配置尚未完成，运行 fofamap --setup 继续。' 'Account setup is unfinished. Run fofamap --setup to continue.'
  fi
else
  fofamap_text '[6/6] 非交互安装已跳过账号填写；请在终端运行 fofamap --setup。' '[6/6] Noninteractive installation: run fofamap --setup in a terminal to configure accounts and models.'
fi
fofamap_text $'\n安装完成。新开终端输入 fofamap\n账号/模型配置：fofamap --setup' $'\nReady. Open a new terminal and run: fofamap\nAccount/model setup: fofamap --setup'
printf '%s %s\n' "$(fofamap_text '日志：' 'Log:')" "$LOG"
}
# A normal pipe works on systems where Bash process substitution (/dev/fd) is
# unavailable. Keep errexit inside the pipeline and preserve either failure.
fofamap_install_logged 2>&1 | tee -a "$LOG"
