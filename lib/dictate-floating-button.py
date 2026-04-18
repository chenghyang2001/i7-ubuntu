#!/usr/bin/env python3
"""浮動語音輸入按鈕 — 始終在最上層，點一下切換 dictate 狀態。
備用方案：GNOME 自訂快捷鍵系統失效時，用滑鼠點這顆即可。
"""
import os
import subprocess
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib

PID_FILE = Path("/tmp/dictate-recording.pid")
DICTATE_CMD = "/home/claude/.npm-global/bin/dictate"


class DictateButton(Gtk.Window):
    def __init__(self):
        super().__init__(title="Dictate")
        self.set_keep_above(True)
        self.set_decorated(False)
        self.set_skip_taskbar_hint(True)
        self.set_default_size(56, 56)
        self.move(20, 80)  # 左上角

        # 讓視窗可拖曳（按下滑鼠中鍵拖移）
        self.connect("button-press-event", self.on_press)

        self.btn = Gtk.Button()
        self.btn.set_size_request(56, 56)
        self.btn.connect("clicked", self.on_click)
        self.add(self.btn)

        self.update_label()
        GLib.timeout_add(500, self.update_label)  # 500ms 更新一次

    def on_press(self, widget, event):
        # 中鍵拖曳
        if event.button == 2:
            self.begin_move_drag(event.button, int(event.x_root), int(event.y_root), event.time)
        # 右鍵關閉
        elif event.button == 3:
            Gtk.main_quit()

    def on_click(self, _btn):
        subprocess.Popen([DICTATE_CMD], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def update_label(self):
        recording = PID_FILE.exists()
        self.btn.set_label("⏹️\n錄音中" if recording else "🎤\n按我")
        return True


def main():
    win = DictateButton()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
