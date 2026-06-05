import tkinter as tk
import subprocess

class PomodoroTimer:
    TIMES  = {'pomodoro': 25 * 60, 'short_break': 5 * 60, 'long_break': 15 * 60}
    LABELS = {'pomodoro': '番茄', 'short_break': '短休息', 'long_break': '长休息'}

    # 浅色 UI 配色方案
    C_BG      = '#F7F2EC'   # 背景
    C_PRIMARY = '#C65A4A'   # 主色
    C_SEC     = '#EAE3DB'   # 辅助
    C_LIGHT   = '#F1E8E0'   # 浅辅助
    C_HIGH    = '#F8DCCF'   # 高亮
    C_MUTED   = '#D9D2CC'   # 弱化
    C_TEXT    = '#6F655E'   # 文本
    C_DIV     = '#E5E0DA'   # 分割线

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("番茄钟")
        self.root.resizable(False, False)
        self.root.geometry("380x430")
        self.root.configure(bg=self.C_BG)

        self.mode = 'pomodoro'
        self.remaining = self.TIMES[self.mode]
        self.running = False
        self.pomodoro_count = 0
        self._after_id = None

        self._build_ui()
        self.root.mainloop()

    def _build_ui(self):
        # 标题
        tk.Label(self.root, text="番茄钟",
                 font=('Helvetica', 18, 'bold'),
                 bg=self.C_BG, fg=self.C_TEXT).pack(pady=(32, 6))

        # 分割线
        tk.Frame(self.root, height=1, bg=self.C_DIV).pack(fill='x', padx=44, pady=(0, 16))

        # 模式切换按钮
        mode_frame = tk.Frame(self.root, bg=self.C_BG)
        mode_frame.pack()

        self.mode_btns = {}
        for mode in ['pomodoro', 'short_break', 'long_break']:
            btn = tk.Button(mode_frame, text=self.LABELS[mode],
                            font=('Helvetica', 11), relief='flat',
                            padx=16, pady=6, cursor='hand2',
                            command=lambda m=mode: self.set_mode(m))
            btn.pack(side='left', padx=4)
            self.mode_btns[mode] = btn

        # 计时器数字
        self.timer_lbl = tk.Label(self.root, text="25:00",
                                  font=('Helvetica', 82, 'bold'),
                                  bg=self.C_BG, fg=self.C_PRIMARY)
        self.timer_lbl.pack(pady=(20, 8))

        # 开始 / 暂停按钮
        self.start_btn = tk.Button(self.root, text="开  始",
                                   font=('Helvetica', 16, 'bold'),
                                   bg=self.C_PRIMARY, fg='white',
                                   activebackground='#B04D3F',
                                   activeforeground='white',
                                   relief='flat', padx=50, pady=13,
                                   cursor='hand2', width=8,
                                   command=self.toggle)
        self.start_btn.pack(pady=6)

        # 底部：重置 + 番茄计数
        bottom = tk.Frame(self.root, bg=self.C_BG)
        bottom.pack(pady=16)

        self.reset_btn = tk.Button(bottom, text="↺  重置",
                                   font=('Helvetica', 11),
                                   bg=self.C_SEC, fg=self.C_TEXT,
                                   activebackground=self.C_MUTED,
                                   activeforeground=self.C_TEXT,
                                   relief='flat', padx=14, pady=6,
                                   cursor='hand2', command=self.reset)
        self.reset_btn.pack(side='left', padx=8)

        self.count_lbl = tk.Label(bottom, text="🍅 × 0",
                                  font=('Helvetica', 12),
                                  bg=self.C_BG, fg=self.C_TEXT)
        self.count_lbl.pack(side='left', padx=8)

        self._update_mode_btns()

    def _update_mode_btns(self):
        for mode, btn in self.mode_btns.items():
            if mode == self.mode:
                btn.configure(bg=self.C_PRIMARY, fg='white',
                              activebackground='#B04D3F', activeforeground='white')
            else:
                btn.configure(bg=self.C_SEC, fg=self.C_TEXT,
                              activebackground=self.C_MUTED, activeforeground=self.C_TEXT)

    def set_mode(self, mode):
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.running = False
        self.mode = mode
        self.remaining = self.TIMES[mode]
        self.timer_lbl.config(text=self._fmt(self.remaining))
        self.start_btn.config(text="开  始")
        self._update_mode_btns()

    def toggle(self):
        if self.running:
            self.running = False
            if self._after_id:
                self.root.after_cancel(self._after_id)
                self._after_id = None
            self.start_btn.config(text="开  始")
        else:
            self.running = True
            self.start_btn.config(text="暂  停")
            self._tick()

    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self.timer_lbl.config(text=self._fmt(self.remaining))
            self._after_id = self.root.after(1000, self._tick)
        else:
            self._done()

    def _done(self):
        self.running = False
        self._after_id = None
        self.start_btn.config(text="开  始")
        if self.mode == 'pomodoro':
            self.pomodoro_count += 1
            self.count_lbl.config(text=f"🍅 × {self.pomodoro_count}")
            self._notify("番茄完成！", "好好休息一下 🎉")
        else:
            self._notify("休息结束！", "开始新的番茄吧 💪")

    def reset(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.running = False
        self.remaining = self.TIMES[self.mode]
        self.timer_lbl.config(text=self._fmt(self.remaining))
        self.start_btn.config(text="开  始")

    def _fmt(self, s):
        return f"{s // 60:02d}:{s % 60:02d}"

    def _notify(self, title, msg):
        try:
            subprocess.run(
                ['osascript', '-e',
                 f'display notification "{msg}" with title "{title}" sound name "Glass"'],
                check=False, timeout=3
            )
        except Exception:
            pass

if __name__ == '__main__':
    PomodoroTimer()
