"""NotebookLM 簡報自動輪播（xdotool + XWayland Chrome 版）

前提：Chrome 用 `--ozone-platform=x11` 啟動（所以 xdotool 看得到、能送 key）。
特點：送 key 到指定視窗 ID，完全不用擔心焦點。

用法：
    python3 slide_loop_xdotool.py <總頁數> [間隔秒數] [輪播次數] [啟動延遲秒數]
"""
import os
import subprocess
import sys
import time


def find_window_id() -> str:
    """優先找 notebooklm-pwa（我們創的獨立 PWA 視窗），否則找任何 chrome window。"""
    for cls in ("notebooklm-pwa", "google-chrome"):
        r = subprocess.run(
            ["xdotool", "search", "--class", cls],
            capture_output=True, text=True,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip().split()[-1]
    return ""


def send_key_to_window(wid: str, keyname: str) -> bool:
    """先 activate 視窗搶焦點，再送 key（Chrome 會過濾未聚焦視窗的合成按鍵）。"""
    # windowactivate：把視窗拉到最前並取得焦點
    subprocess.run(
        ["xdotool", "windowactivate", "--sync", wid],
        capture_output=True, text=True, timeout=2,
    )
    # 然後再 key（不用 --window，送到現在焦點，也就是剛 activate 那個）
    r = subprocess.run(
        ["xdotool", "key", "--clearmodifiers", keyname],
        capture_output=True, text=True,
    )
    return r.returncode == 0


def main() -> None:
    os.environ.setdefault("DISPLAY", ":0")
    if "XAUTHORITY" not in os.environ:
        import glob
        for f in glob.glob(f"/run/user/{os.getuid()}/.mutter-Xwaylandauth.*"):
            os.environ["XAUTHORITY"] = f
            break

    if len(sys.argv) < 2:
        print("用法：slide-loop <總頁數> [間隔秒數] [輪播次數] [啟動延遲秒數]")
        sys.exit(1)

    try:
        total_pages = int(sys.argv[1])
        interval = int(sys.argv[2]) if len(sys.argv) > 2 else 5
        max_loops = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        delay = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    except ValueError as e:
        print(f"錯誤：參數必須是整數 — {e}", file=sys.stderr)
        sys.exit(1)

    if total_pages < 1 or interval < 1:
        print("錯誤：總頁數與間隔秒數必須大於 0", file=sys.stderr)
        sys.exit(1)

    wid = find_window_id()
    if not wid:
        print("❌ 找不到 NotebookLM PWA 視窗（class=notebooklm-pwa）", file=sys.stderr)
        print("   請先開啟：", file=sys.stderr)
        print("   google-chrome --app=... --user-data-dir=~/.config/notebooklm-pwa --ozone-platform=x11 --class=notebooklm-pwa", file=sys.stderr)
        sys.exit(1)
    print(f"✅ 鎖定視窗 ID: {wid}")

    print(f"=== NotebookLM 簡報輪播（Linux / xdotool + XWayland）===")
    print(f"  總頁數：{total_pages}")
    print(f"  間隔：{interval} 秒")
    print(f"  輪播：{'無限' if max_loops == 0 else f'{max_loops} 輪'}")
    print(f"  延遲：{delay} 秒（切回 Chrome 全螢幕）")
    print(f"  停止：Ctrl+C")
    print()

    for i in range(delay, 0, -1):
        print(f"  {i} 秒後開始...切回 Chrome NotebookLM 全螢幕", end="\r", flush=True)
        time.sleep(1)
    print(f"  開始輪播！{'':40}")

    current_page = 1
    current_loop = 1

    try:
        while True:
            if max_loops > 0 and current_loop > max_loops:
                print(f"\n已完成 {max_loops} 輪輪播，結束。")
                break

            loop_info = f"第 {current_loop} 輪" if max_loops > 0 else "輪播中"
            print(f"  [{loop_info}] 第 {current_page}/{total_pages} 頁", end="\r", flush=True)

            time.sleep(interval)

            if current_page < total_pages:
                ok = send_key_to_window(wid, "Right")
                if not ok:
                    print(f"\n⚠️ xdotool 送 Right 失敗（視窗可能關了）", flush=True)
                current_page += 1
            else:
                back_count = total_pages + 1
                print(f"\n  回到第一頁...（連按 {back_count} 次 Left）", end="\r", flush=True)
                for _ in range(back_count):
                    send_key_to_window(wid, "Left")
                    time.sleep(0.15)
                current_page = 1
                current_loop += 1
    except KeyboardInterrupt:
        print(f"\n\n已停止。共播放 {current_loop - 1} 輪 + 第 {current_page} 頁。")


if __name__ == "__main__":
    main()
