#!/bin/bash
# 星棉猫 Starplush · WorkBuddy 启停/恢复控制
# 不修改 WorkBuddy 安装包；只在本次运行中通过本机回环 CDP 注入样式。
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
ACTION="${1:-apply}"
shift || true
YES=0
for arg in "$@"; do
  [ "$arg" = "--yes" ] && YES=1
done

PORT="${STARPLUSH_PORT:-39223}"
STATE_DIR="${STARPLUSH_STATE_DIR:-$HOME/.starplush-workbuddy}"
mkdir -p "$STATE_DIR"
WATCH_PID="$STATE_DIR/watch.pid"
WATCH_LOG="$STATE_DIR/watch.log"
APP_LOG="$STATE_DIR/workbuddy.log"

APP="${STARPLUSH_WORKBUDDY_APP:-}"
if [ -z "$APP" ]; then
  for candidate in "/Applications/WorkBuddy AI.app" "$HOME/Applications/WorkBuddy AI.app" "/Applications/WorkBuddy.app" "$HOME/Applications/WorkBuddy.app"; do
    if [ -d "$candidate" ]; then APP="$candidate"; break; fi
  done
fi
if [ -z "$APP" ] || [ ! -x "$APP/Contents/MacOS/Electron" ]; then
  echo "找不到 WorkBuddy。请确认已安装，或设置 STARPLUSH_WORKBUDDY_APP 指向 .app 的完整路径。" >&2
  exit 1
fi

find_node() {
  if [ -n "${STARPLUSH_NODE:-}" ] && [ -x "$STARPLUSH_NODE" ]; then echo "$STARPLUSH_NODE"; return; fi
  if command -v node >/dev/null 2>&1; then command -v node; return; fi
  for n in "$HOME"/.workbuddy-ai/binaries/node/versions/*/bin/node; do
    if [ -x "$n" ]; then echo "$n"; return; fi
  done
  return 1
}
NODE="$(find_node || true)"
if [ -z "$NODE" ]; then
  echo "找不到 Node.js（需要 Node 22 或更高）。请安装 Node.js 后重试。" >&2
  exit 1
fi

cdp_up() { curl -fsS --max-time 1 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1; }
app_running() {
  # 只认主程序；WorkBuddy 的 sidecar / 命令行 agent 也用同一个 Electron 二进制，不能把它们当成界面进程。
  ps ax -o command= | awk -v bin="$APP/Contents/MacOS/Electron" '{ line=$0; sub(/^[[:space:]]+/, "", line) } index(line, bin) == 1 && line !~ /app\.asar|codebuddy|--type=/ { found=1 } END { exit !found }'
}

confirm() {
  [ "$YES" = "1" ] && return 0
  osascript -e "display dialog \"$1\" buttons {\"取消\", \"继续\"} default button \"取消\" with title \"星棉猫 Starplush\"" >/dev/null 2>&1
}

quit_app() {
  osascript -e 'tell application id "com.workbuddy.workbuddy-ai" to quit' >/dev/null 2>&1 || true
  for _ in $(seq 1 40); do
    app_running || return 0
    sleep 0.5
  done
  return 1
}

launch_app() {
  # 直接启动主程序：在已经退出旧实例后，这是最可靠地把调试端口变量传进去的方式。
  ( env -u ELECTRON_RUN_AS_NODE "WORKBUDDY_REMOTE_DEBUGGING_PORT=$PORT" nohup "$APP/Contents/MacOS/Electron" >"$APP_LOG" 2>&1 & echo $! >"$STATE_DIR/app.pid" )
}

kill_watcher() {
  [ -f "$WATCH_PID" ] || return 0
  local pid
  pid="$(cat "$WATCH_PID" 2>/dev/null || true)"
  case "$pid" in
    ''|*[!0-9]*) ;;
    *)
      if kill -0 "$pid" 2>/dev/null; then
        local cmd
        cmd="$(ps -p "$pid" -o command= 2>/dev/null || true)"
        case "$cmd" in
          *inject.mjs*) kill "$pid" 2>/dev/null || true ;;
        esac
      fi
      ;;
  esac
  rm -f "$WATCH_PID"
}

start_watcher() {
  if [ -f "$WATCH_PID" ]; then
    local existing
    existing="$(cat "$WATCH_PID" 2>/dev/null || true)"
    if [ -n "$existing" ] && kill -0 "$existing" 2>/dev/null; then
      local cmd
      cmd="$(ps -p "$existing" -o command= 2>/dev/null || true)"
      case "$cmd" in
        *inject.mjs*) return 0 ;;
      esac
    fi
  fi
  ( env -u ELECTRON_RUN_AS_NODE nohup "$NODE" "$DIR/inject.mjs" --watch --exit-when-gone --port "$PORT" >"$WATCH_LOG" 2>&1 & echo $! >"$WATCH_PID" )
}

wait_for_cdp() {
  for _ in $(seq 1 120); do
    cdp_up && return 0
    sleep 0.5
  done
  return 1
}

do_apply() {
  if cdp_up; then
    echo "检测到工作台已在调试端口 $PORT 运行，直接为它套用星棉猫。"
  else
    if app_running; then
      confirm "套用星棉猫需要退出并重新打开 WorkBuddy。\n\n请先保存 WorkBuddy 里正在进行的任务，再继续。" || { echo "已取消。"; exit 0; }
      echo "正在退出 WorkBuddy…"
      if ! quit_app; then
        echo "WorkBuddy 还没有退出。请先保存并手动退出它，再重新运行本脚本。" >&2
        exit 1
      fi
    fi
    echo "以带调试端口的方式重新打开 WorkBuddy（端口 ${PORT}）…"
    launch_app
    if ! wait_for_cdp; then
      echo "没有等到 WorkBuddy 的调试端口。请确认 WorkBuddy 已正常打开后重试。" >&2
      exit 1
    fi
  fi
  local attempt=1
  while ! "$NODE" "$DIR/inject.mjs" --port "$PORT"; do
    if [ "$attempt" -ge 15 ]; then
      echo "连续注入失败（$attempt 次）。请先确认 WorkBuddy 窗口已正常打开，再重试 apply.command。" >&2
      exit 1
    fi
    attempt=$((attempt + 1))
    sleep 1
  done
  start_watcher
  echo "星棉猫已套用。窗口刷新后会自动补上；要恢复原样请双击 restore.command。"
}

do_pause() {
  kill_watcher
  if ! cdp_up; then
    echo "当前没有可连接的 WorkBuddy 调试实例；如果 WorkBuddy 正常开着，它本来就没有星棉猫样式。"
    exit 0
  fi
  "$NODE" "$DIR/inject.mjs" --remove --port "$PORT"
  echo "已暂停星棉猫。WorkBuddy 仍处于本次调试会话中；重开应用即回到原生，或双击 apply.command 再套用。"
}

do_restore() {
  kill_watcher
  if ! cdp_up; then
    echo "当前 WorkBuddy 没有以星棉猫调试端口运行，无需恢复。"
    exit 0
  fi
  confirm "恢复原生外观会退出当前（星棉猫调试模式的）WorkBuddy，并以正常方式重新打开。\n\n请先保存正在进行的任务。继续吗？" || { echo "已取消。"; exit 0; }
  "$NODE" "$DIR/inject.mjs" --remove --port "$PORT" >/dev/null 2>&1 || true
  if ! quit_app; then
    echo "WorkBuddy 还没有退出，已保留当前状态。请先保存并手动退出它。" >&2
    exit 1
  fi
  ( env -u ELECTRON_RUN_AS_NODE open -na "$APP" >/dev/null 2>&1 ) || true
  echo "WorkBuddy 已按正常方式重新打开，星棉猫已移除。"
}

case "$ACTION" in
  apply) do_apply ;;
  pause) do_pause ;;
  restore) do_restore ;;
  *) echo "未知动作：$ACTION（可用：apply / pause / restore）" >&2; exit 2 ;;
esac
