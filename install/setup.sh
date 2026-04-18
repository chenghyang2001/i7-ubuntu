#!/bin/bash
# i7-ubuntu 一鍵安裝：slide-loop、dictate（Whisper）、NotebookLM 輪播
# 適用：Ubuntu 24.04 (Noble) GNOME Wayland
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="$HOME/.npm-global/bin"
LIB_DIR_SLIDE="$HOME/.local/share/slide-loop"
LIB_DIR_DICTATE="$HOME/.local/share/dictate"
APP_DIR="$HOME/.local/share/applications"
ICON_DIR="$HOME/.local/share/icons"
CONF_DIR="$HOME/.config/dictate"

echo "━━━ 1/6 建立目錄 ━━━"
mkdir -p "$BIN_DIR" "$LIB_DIR_SLIDE" "$LIB_DIR_DICTATE" "$APP_DIR" "$ICON_DIR" "$CONF_DIR"

echo "━━━ 2/6 APT 套件（需 sudo）━━━"
sudo apt update -qq
sudo apt install -y \
  ydotool ydotoold \
  wtype xdotool \
  wl-clipboard \
  python3-gi libgtk-3-0 \
  zenity notify-osd \
  google-chrome-stable 2>&1 | tail -3 || true
# pulseaudio-utils 在 PipeWire 系統下不需要（我們用 pw-cat）

echo "━━━ 3/6 Python 套件（user-level）━━━"
# 先確保 pip 可用（Ubuntu 24.04 minimal 可能沒裝）
if ! python3 -m pip --version >/dev/null 2>&1; then
  cd /tmp
  curl -sS -o get-pip.py https://bootstrap.pypa.io/get-pip.py
  python3 get-pip.py --user --break-system-packages --quiet
fi
python3 -m pip install --user --break-system-packages --quiet \
  opencc-python-reimplemented python-xlib

echo "━━━ 4/6 部署腳本 ━━━"
cp -v "$REPO_DIR/bin/"* "$BIN_DIR/"
chmod +x "$BIN_DIR"/{slide-loop,dictate,dictate-button,nlm-slideloop,aa.sh}
cp -v "$REPO_DIR/lib/"*.py "$LIB_DIR_SLIDE/"
mv "$LIB_DIR_SLIDE/dictate-floating-button.py" "$LIB_DIR_DICTATE/floating-button.py"
chmod +x "$LIB_DIR_DICTATE/floating-button.py"

echo "━━━ 5/6 ydotoold systemd service（需 sudo）━━━"
sudo modprobe uinput
sudo tee /etc/modules-load.d/uinput.conf > /dev/null <<< "uinput"
sudo cp -v "$REPO_DIR/systemd/ydotoold.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now ydotoold.service
sudo systemctl status ydotoold --no-pager 2>&1 | head -5

echo "━━━ 6/6 桌面啟動器 ━━━"
cp -v "$REPO_DIR/desktop/"*.desktop "$APP_DIR/"
update-desktop-database "$APP_DIR/" 2>/dev/null || true

# dictate env 範本（如果還沒建立才複製）
if [[ ! -f "$CONF_DIR/env" ]]; then
  cp "$REPO_DIR/config/dictate.env.example" "$CONF_DIR/env"
  chmod 600 "$CONF_DIR/env"
  echo "⚠️ 請編輯 $CONF_DIR/env 填入 OPENAI_API_KEY 才能用 dictate"
fi

echo
echo "━━━ 完成 ━━━"
echo "指令："
echo "  slide-loop <頁數> <秒>   — 輪播 NotebookLM 簡報"
echo "  dictate                  — Whisper 語音輸入（需 OPENAI_API_KEY）"
echo "  dictate-button           — 浮動語音按鈕"
echo "  nlm-slideloop            — 一鍵 NotebookLM 輪播（含 GUI 提示）"
echo
echo "GNOME 快捷鍵需自行綁定（Settings → Keyboard → Custom Shortcuts）"
