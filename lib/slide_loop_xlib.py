"""NotebookLM 簡報自動輪播（Linux / XTEST 版）

不依賴 pyautogui（免 tkinter），直接用 python-xlib 的 XTEST 擴充送按鍵。

用法：
    python3 slide_loop_xlib.py <總頁數> [間隔秒數] [輪播次數] [啟動延遲秒數]
"""
import sys
import time

try:
    from Xlib import X, XK, display
    from Xlib.ext import xtest
except ImportError:
    print("錯誤：缺少 python-xlib，請執行：python3 -m pip install --user --break-system-packages python-xlib", file=sys.stderr)
    sys.exit(1)


def send_key(d, keysym_name):
    """送單一按鍵（press + release）"""
    keycode = d.keysym_to_keycode(XK.string_to_keysym(keysym_name))
    xtest.fake_input(d, X.KeyPress, keycode)
    xtest.fake_input(d, X.KeyRelease, keycode)
    d.sync()


def main():
    if len(sys.argv) < 2:
        print("用法：python3 slide_loop_xlib.py <總頁數> [間隔秒數] [輪播次數] [啟動延遲秒數]")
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

    try:
        d = display.Display()
    except Exception as e:
        print(f"錯誤：無法連接 X display — {e}", file=sys.stderr)
        print("提示：檢查 DISPLAY 與 XAUTHORITY 環境變數，或先執行 xhost +SI:localuser:$(whoami)", file=sys.stderr)
        sys.exit(1)

    print(f"=== NotebookLM 簡報輪播（Linux XTEST）===")
    print(f"  總頁數：{total_pages}")
    print(f"  間隔：{interval} 秒")
    print(f"  輪播：{'無限' if max_loops == 0 else f'{max_loops} 輪'}")
    print(f"  延遲：{delay} 秒")
    print(f"  停止：Ctrl+C")
    print()

    for i in range(delay, 0, -1):
        print(f"  {i} 秒後開始...請切回 NotebookLM 簡報全螢幕", end="\r")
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
            print(f"  [{loop_info}] 第 {current_page}/{total_pages} 頁", end="\r")

            time.sleep(interval)

            if current_page < total_pages:
                send_key(d, "Right")
                current_page += 1
            else:
                back_count = total_pages + 1
                print(f"\n  回到第一頁...（連按 {back_count} 次 Left）", end="\r")
                for _ in range(back_count):
                    send_key(d, "Left")
                    time.sleep(0.15)
                current_page = 1
                current_loop += 1
    except KeyboardInterrupt:
        print(f"\n\n已停止。共播放 {current_loop - 1} 輪 + 第 {current_page} 頁。")


if __name__ == "__main__":
    main()
