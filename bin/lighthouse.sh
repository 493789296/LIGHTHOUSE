#!/usr/bin/env bash
# Lighthouse 启停脚本：start | stop | restart | status | logs
set -euo pipefail

APP_ID="lighthouse"
PKG="lighthouse"
PORT="18302"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PID_FILE="$ROOT/.run/$APP_ID.pid"
LOG_FILE="$ROOT/logs/$APP_ID.log"
APP_ENV="${APP_ENV:-dev}"

# 优先使用项目虚拟环境的解释器（无需先 activate）；找不到再回退 python3
if [ -x "$ROOT/.venv/Scripts/python.exe" ]; then
  PYTHON="$ROOT/.venv/Scripts/python.exe"
elif [ -x "$ROOT/.venv/bin/python" ]; then
  PYTHON="$ROOT/.venv/bin/python"
else
  PYTHON="${PYTHON:-python3}"
fi

mkdir -p "$ROOT/.run" "$ROOT/logs"

is_running() {
  [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

start() {
  if is_running; then echo "$APP_ID already running (pid $(cat "$PID_FILE"))"; exit 0; fi
  cd "$ROOT"
  APP_ENV="$APP_ENV" nohup "$PYTHON" -m "$PKG".launcher.main >"$LOG_FILE" 2>&1 &
  echo $! >"$PID_FILE"
  echo "started $APP_ID on :$PORT (pid $!)"
}

stop() {
  if ! is_running; then echo "$APP_ID not running"; rm -f "$PID_FILE"; exit 0; fi
  kill "$(cat "$PID_FILE")"
  rm -f "$PID_FILE"
  echo "stopped $APP_ID"
}

case "${1:-}" in
  start) start ;;
  stop) stop ;;
  restart) stop; start ;;
  status) is_running && echo "running (pid $(cat "$PID_FILE"))" || echo "stopped" ;;
  logs) tail -n 100 -f "$LOG_FILE" ;;
  *) echo "usage: $0 {start|stop|restart|status|logs}"; exit 1 ;;
esac
