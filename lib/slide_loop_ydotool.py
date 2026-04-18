"""NotebookLM 簡報自動輪播（Linux / ydotool 版）

Chrome 在 Ubuntu 24.04 預設跑 Wayland 原生，XTEST 無效。改用 ydotool
透過 /dev/uinput 注入，所有 app 都能收到。

用法：
    python3 slide_loop_ydotool.py <總頁數> [間隔秒數] [輪播次數] [啟動延遲秒數]
"""
import os
import subprocess
import sys
import time

# ydotool 0.1.8 使用字串鍵名（不是 keycode:state 格式）
KEY_LEFT = "KEY_LEFT"
KEY_RIGHT = "KEY_RIGHT"


def send_key(keyname: str) -> None:
    """透過 ydotool 送一次按鍵（0.1.8 的 key 子命令自動 press+release）"""
    subprocess.run(
        ["ydotool", "key", keyname],
        check=False, capture_output=True,
    )


def main() -> None:
    os.environ["YDOTOOL_SOCKET"] = "/tmp/.ydotool_socket"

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

    # 確認 ydotoold socket 存在
    if not os.path.exists("/tmp/.ydotool_socket"):
        print("❌ /tmp/.ydotool_socket 不存在，ydotoold 沒跑。", file=sys.stderr)
        print("   執行：sudo systemctl start ydotoold", file=sys.stderr)
        sys.exit(1)

    print(f"=== NotebookLM 簡報輪播（Linux / ydotool）===")
    print(f"  總頁數：{total_pages}")
    print(f"  間隔：{interval} 秒")
    print(f"  輪播：{'無限' if max_loops == 0 else f'{max_loops} 輪'}")
    print(f"  延遲：{delay} 秒")
    print(f"  停止：Ctrl+C")
    print()

    for i in range(delay, 0, -1):
        print(f"  {i} 秒後開始...請切回 NotebookLM 簡報全螢幕", end="\r", flush=True)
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
                send_key(KEY_RIGHT)
                current_page += 1
            else:
                back_count = total_pages + 1
                print(f"\n  回到第一頁...（連按 {back_count} 次 Left）", end="\r", flush=True)
                for _ in range(back_count):
                    send_key(KEY_LEFT)
                    time.sleep(0.15)
                current_page = 1
                current_loop += 1
    except KeyboardInterrupt:
        print(f"\n\n已停止。共播放 {current_loop - 1} 輪 + 第 {current_page} 頁。")


if __name__ == "__main__":
    main()
