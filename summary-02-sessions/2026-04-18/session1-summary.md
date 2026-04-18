# Session 1 — Ubuntu 24.04 工具鏈建置與 GitHub repo 推送

**日期**：2026-04-18
**環境**：Dell Cottonwood / Ubuntu 24.04.2 LTS / GNOME Wayland / claude-Cottonwood

## 完成事項

### 系統基礎設定
- `aa.sh` wrapper（`claude --continue --permission-mode bypassPermissions`）放 PATH
- GNOME 永不休眠、停用螢幕鎖（`gsettings`）
- 確認 GDM 已自動登入（無需密碼）
- 收集完整硬體資訊（i7-5500U / 8GB / Intel HD 5500 / Apacer SATA SSD）

### 語音輸入（dictate）
- 嘗試並棄用 Vosk 小模型（辨識品質差 — 中文輸入被辨識成 `111111`）
- 改用 **OpenAI Whisper API**：`pw-cat` 錄 16kHz 單聲道 → Whisper `language=zh` + 繁中 prompt → OpenCC `s2twp` 簡繁轉換 → `ydotool` 注入
- 關鍵修正：
  - GNOME Shell 不實作 `virtual_keyboard_v1`，`wtype` 直接失敗
  - `ydotool` 拆成兩個 apt package（`ydotool` + `ydotoold`）
  - `ydotool 0.1.8` key 語法是**文字名**（`KEY_RIGHT`），非 `keycode:state`
  - AUTO_ENTER 自動送 Enter（預設開啟）
- 浮動按鈕備援（`dictate-button`，GTK3）— 繞過 GNOME 自訂快捷鍵在 Wayland 下失效的問題

### NotebookLM 簡報輪播（slide-loop）
- 重要發現：Chrome 在 Ubuntu 24.04 預設跑 **Wayland 原生** — xdotool/XTEST 看不到視窗
- 解法：獨立 PWA 實例 `--ozone-platform=x11 --class=notebooklm-pwa --user-data-dir=...`
- 關鍵修正：`xdotool windowactivate --sync <WID>` 先搶焦點，再 `xdotool key --clearmodifiers Right`
- 一鍵 launcher `nlm-slideloop`：zenity 對話框 + 自動開 PWA + 新 gnome-terminal 跑 slide-loop

### GitHub Repo
- 建立 `chenghyang2001/i7-ubuntu`（public）
- 17 個檔案：bin/ lib/ systemd/ desktop/ install/setup.sh config/env.example
- .gitignore 排除 `*.env *.key *.wav *.log`
- 通過 sk- 掃描（無真實 API key 外洩）

## 關鍵技術筆記

### Wayland 按鍵注入三層優先順序
1. **ydotool** — kernel `/dev/uinput`，穿透 compositor，所有 app 都收
2. **xdotool** — 僅 XWayland app（Chrome 需 `--ozone-platform=x11`）
3. **wtype** — 需 compositor 實作 `virtual_keyboard_v1`（GNOME 不支援）

### Chrome 啟動關鍵 flags
```
--app=<URL>                              # 無網址列 PWA 視窗
--user-data-dir=~/.config/<name>-pwa     # 獨立 profile（登入狀態隔離）
--ozone-platform=x11                     # 強制 XWayland，讓 xdotool 能操作
--class=<custom-name>                    # 好 xdotool search
```

### Chrome 忽略未聚焦視窗的合成按鍵
`xdotool key --window <WID>` 送 key 到非焦點 Chrome 視窗**會被忽略**。必須 `xdotool windowactivate --sync` 先拉到前景、取得焦點，再 `xdotool key`。

### GNOME 自訂快捷鍵在 Wayland 下不穩定
用 `gsettings` 寫入 `custom-keybindings` 後，gnome-shell **不一定動態 pick up**。F10 測試綁定後完全不觸發。需要開 GNOME Settings GUI 手動觸發載入一次。浮動按鈕是最可靠的備援。

### Ubuntu 24.04 ydotool 0.1.8 語法差異
```
# 0.1.8（Ubuntu 24.04 repo）— 用文字名
ydotool key KEY_RIGHT

# 1.x（從源碼編）— 用 keycode:state
ydotool key 106:1 106:0
```

`ydotoold` 需要 systemd system service 跑 root + `chmod 0666` socket 開放給使用者。

### OpenAI Whisper 繁中訣竅
- `language=zh` 預設輸出**簡中**
- `prompt="以下是台灣人講的繁體中文。請以繁體中文輸出..."` 可引導但不保證
- **必加 OpenCC `s2twp`** 做後處理保證繁化（含臺灣用語變體）

### pip 在 minimal Ubuntu 24.04 的繞道
系統無 `pip` 也無 `python3-venv`（PEP 668 externally-managed），解法：
```bash
curl -sS https://bootstrap.pypa.io/get-pip.py | python3 - --user --break-system-packages
```

## 產出檔案

### GitHub Repo（新建）
| 檔案 | 說明 |
|------|------|
| `README.md` | 完整文件 + 踩坑記錄 |
| `bin/slide-loop` | NotebookLM 輪播 wrapper |
| `bin/dictate` | Whisper 語音輸入（Python） |
| `bin/dictate-button` | GTK 浮動按鈕啟動器 |
| `bin/nlm-slideloop` | 一鍵 GUI 輪播 |
| `bin/aa.sh` | claude continue wrapper |
| `lib/slide_loop_xdotool.py` | X11 模式輪播核心 |
| `lib/slide_loop_ydotool.py` | ydotool 備援（未用在 NotebookLM） |
| `lib/slide_loop_xlib.py` | 舊 XTEST 版（留存對照） |
| `lib/dictate-floating-button.py` | GTK3 浮動按鈕 UI |
| `systemd/ydotoold.service` | daemon + socket 權限開放 |
| `desktop/claude-pwa.desktop` | Claude PWA launcher |
| `desktop/nlm-slideloop.desktop` | NotebookLM 輪播 launcher |
| `install/setup.sh` | 一鍵安裝 |
| `config/dictate.env.example` | API key 範本 |

### 本機部署位置
- `~/.npm-global/bin/{slide-loop,dictate,dictate-button,nlm-slideloop,aa.sh}`
- `~/.local/share/slide-loop/*.py`
- `~/.local/share/dictate/floating-button.py`
- `~/.local/share/applications/*.desktop`
- `~/.config/notebooklm-pwa/`（Chrome PWA profile）
- `~/.config/dictate/env`（包含真實 OPENAI_API_KEY，權限 0600）
- `/etc/systemd/system/ydotoold.service`

## HANDOFF（下次 session 優先處理）

### 立即行動
- [ ] **撤銷 OpenAI API key `sk-proj-XxGj...ei0A`**（在這個 transcript 裡曝光過），重發一把更新 `~/.config/dictate/env`
- [ ] 驗證 GNOME Activities 能看到「NotebookLM 簡報輪播」launcher 並點擊測試
- [ ] 把這個 Ubuntu PC 的具體用途定位（是要當 AIHCR 次要節點？Claude Code 測試機？純教學展示機？）

### 進行中（需接續）
- GNOME F9 自訂快捷鍵雖綁定但不穩定觸發 — 目前靠浮動按鈕備援（dictate-button）。若要穩定鍵盤觸發，需探索 GNOME Extension 或 evdev 直接監聽
- slide-loop 的 ydotool 版（`slide_loop_ydotool.py`）在 NotebookLM 上沒生效（雖然語法修正過），切換到 xdotool + XWayland 方案後已能換頁但原因未徹底釐清

### 注意事項
- **Chrome PWA 必須每次啟動都帶 `--ozone-platform=x11`**，否則 xdotool 找不到視窗
- `ydotool 0.1.8` 的 `key` 子命令只吃文字鍵名（`KEY_RIGHT`），不吃 `106:1 106:0`
- `windowactivate --sync` 會讓 NotebookLM 每次換頁時搶焦點 — Ctrl+C 停止前要 Alt+Tab 切回終端
- GNOME 自訂快捷鍵改動後，建議開一次 `gnome-control-center keyboard` 讓 shell 重新載入
- 這台 Ubuntu（`claude-Cottonwood`，192.168.1.109 / 192.168.1.117）是 2015 年老機，**不適合跑本地大模型**（Whisper API 雲端辨識是正解）
