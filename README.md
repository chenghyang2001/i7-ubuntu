# i7-ubuntu

2015 年的 Dell i7-5500U 筆電，Ubuntu 24.04 GNOME Wayland 環境設定 + 個人工具腳本集。

## 包含工具

| 工具 | 用途 |
|------|------|
| `slide-loop <頁數> <秒>` | NotebookLM 簡報自動輪播（送 Right Arrow 換頁） |
| `nlm-slideloop` | 一鍵 NotebookLM 輪播 — GUI 問 URL/頁數 → 開 PWA → 跑 slide-loop |
| `dictate` | 繁中語音輸入（OpenAI Whisper API → OpenCC 繁化 → ydotool 注入） |
| `dictate-button` | 浮動語音按鈕（GTK，不吃 GNOME 快捷鍵系統） |
| `aa.sh` | Claude Code 繼續對話 + bypass permissions 的簡易 wrapper |

## 架構

```
bin/                  — 可執行腳本（複製到 ~/.npm-global/bin/）
lib/                  — Python 主程式（複製到 ~/.local/share/）
systemd/              — ydotoold systemd service
desktop/              — Activities launcher .desktop
install/setup.sh      — 一鍵安裝
config/               — 環境變數範本
```

## 安裝

```bash
git clone https://github.com/chenghyang2001/i7-ubuntu.git
cd i7-ubuntu
bash install/setup.sh
```

安裝會：
1. apt 裝 ydotool、wtype、xdotool、wl-clipboard、zenity、Chrome
2. pip 裝 opencc、python-xlib
3. 腳本部署到 `~/.npm-global/bin/`、Python 檔到 `~/.local/share/`
4. `ydotoold` systemd service 啟用（開機自啟，虛擬鍵盤 socket 開放給使用者）
5. 桌面啟動器註冊到 GNOME Activities

## 關鍵技術踩坑記錄

### Wayland 按鍵注入
- **GNOME Shell 不支援 `virtual_keyboard_v1`** — `wtype` 直接失敗
- **Chrome 在 Ubuntu 24.04 預設跑 Wayland 原生** — `xdotool`/XTEST 看不到 Chrome 視窗
- 兩個解法：
  1. **ydotool**（kernel `/dev/uinput` 注入，穿透 compositor） — 用於 `dictate`
  2. **Chrome 強制 `--ozone-platform=x11`** + `xdotool` — 用於 `slide-loop`（因 `ydotool` key 子命令在 0.1.8 對 NotebookLM 不生效）

### NotebookLM 鍵盤事件
- `xdotool key --window <WID>` 仍被 Chrome 擋（未聚焦視窗過濾合成事件）
- 解法：先 `xdotool windowactivate --sync <WID>` 把視窗推到前景取得焦點，再送 `key --clearmodifiers Right`

### ydotool 套件拆分
Ubuntu 24.04 把 ydotool 拆成兩個 package：`ydotool`（client）與 `ydotoold`（daemon），兩個都要裝。0.1.8 版的 `key` 語法是**文字名**（`KEY_RIGHT`），不是 `keycode:state`。

### OpenCC 簡繁轉換
Whisper API `language=zh` 預設輸出簡中。透過 `opencc-python-reimplemented` 的 `s2twp` 轉為臺灣用語繁中。

### GNOME 自訂快捷鍵
在這台機器上用 `gsettings` 建立的 custom keybindings **不會被 gnome-shell 動態 pick up**（已知 Wayland quirk）。要麼透過 GUI 設定介面手動觸發一次，要麼改用浮動按鈕（`dictate-button`）繞過。

## 使用範例

### 簡報輪播
```bash
# 一鍵啟動（GUI 輸入參數）
nlm-slideloop

# 命令列模式（需先手動開 PWA）
google-chrome --app="https://notebooklm.google.com/notebook/XXX" \
  --user-data-dir=~/.config/notebooklm-pwa \
  --ozone-platform=x11 --class=notebooklm-pwa &
slide-loop 13 15
```

停止：`Ctrl+C`（需聚焦終端）或直接關終端視窗。

### 語音輸入
```bash
# 首次設定 API Key
nano ~/.config/dictate/env   # 填入 OPENAI_API_KEY

# 使用
dictate              # 切換：按一次開始錄，再按一次送 Whisper → 打字 → 自動 Enter
dictate-button       # 浮動按鈕（滑鼠點，不怕快捷鍵失效）
```

成本：Whisper $0.006/分鐘。

## 環境資訊

- **硬體**：Dell Cottonwood (2014 韌體) / i7-5500U / 8GB / Intel HD 5500 / Apacer 512GB SSD
- **系統**：Ubuntu 24.04.2 LTS / Kernel 6.17 / GNOME Wayland (Mutter)
- **輸入**：PipeWire / WirePlumber / Realtek ALC3234 麥克風

## 授權

MIT
