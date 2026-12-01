"""
Animations - 3 أنيميشنات ناعمة بدون أي مكتبة إضافية (Tkinter فقط)

التشغيل:  python animations.py

الأزرار:
    1  مطر ماتريكس
    2  شبكة جزيئات تتفاعل مع الماوس
    3  مجرة حلزونية
    F  ملء الشاشة     Esc  خروج
"""
import math
import random
import time
import tkinter as tk

FPS_DELAY = 16  # ~60 إطار في الثانية


def mix(c1, c2, t):
    """مزج لونين hex. t=0 -> c1 , t=1 -> c2"""
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- 1) Matrix
class Matrix:
    bg = "#000000"
    CHARS = "01アイウエオカキクケコサシスセソタチツテトナニヌネノﾊﾋﾌﾍﾎ<>/=+*$#"

    def __init__(self, cv, w, h):
        self.cv, self.w, self.h = cv, w, h
        self.size = 16
        self.trail = 16
        self.cols = []
        for i in range(w // self.size + 1):
            x = i * self.size + self.size // 2
            head = random.uniform(-h, h)
            speed = random.uniform(120, 340)
            items = []
            for k in range(self.trail):
                col = mix("#00ff66", "#001a0a", k / self.trail) if k else "#d8ffe6"
                items.append(cv.create_text(
                    x, -50, text=random.choice(self.CHARS), fill=col,
                    font=("Consolas", self.size - 3, "bold")))
            self.cols.append([x, head, speed, items])

    def update(self, dt, mouse):
        s = self.size
        for c in self.cols:
            c[1] += c[2] * dt
            if c[1] - self.trail * s > self.h:
                c[1] = random.uniform(-200, 0)
                c[2] = random.uniform(120, 340)
            for k, it in enumerate(c[3]):
                self.cv.coords(it, c[0], c[1] - k * s)
                if random.random() < 0.02:
                    self.cv.itemconfig(it, text=random.choice(self.CHARS))


# ---------------------------------------------------------------- 2) Network
class Network:
    bg = "#080d1c"
    N = 85
    LINK = 130

    def __init__(self, cv, w, h):
        self.cv, self.w, self.h = cv, w, h
        self.p = []
        for _ in range(self.N):
            self.p.append([random.uniform(0, w), random.uniform(0, h),
                           random.uniform(-40, 40), random.uniform(-40, 40),
                           random.uniform(1.5, 3.5)])
        self.lines = [cv.create_line(0, 0, 0, 0, state="hidden", width=1)
                      for _ in range(500)]
        self.dots = [cv.create_oval(0, 0, 0, 0, fill="#5ee7ff", outline="")
                     for _ in range(self.N)]

    def update(self, dt, mouse):
        mx, my = mouse
        for q in self.p:
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            if q[0] < 0 or q[0] > self.w:
                q[2] *= -1
            if q[1] < 0 or q[1] > self.h:
                q[3] *= -1
            # الماوس يبعد الجزيئات القريبة منه بلطف
            dx, dy = q[0] - mx, q[1] - my
            d = math.hypot(dx, dy) + 0.01
            if d < 140:
                f = (140 - d) / 140 * 220 * dt
                q[0] += dx / d * f
                q[1] += dy / d * f
        for q, dot in zip(self.p, self.dots):
            self.cv.coords(dot, q[0] - q[4], q[1] - q[4], q[0] + q[4], q[1] + q[4])
        used = 0
        n = len(self.p)
        for i in range(n):
            a = self.p[i]
            for j in range(i + 1, n):
                b = self.p[j]
                d = math.hypot(a[0] - b[0], a[1] - b[1])
                if d < self.LINK and used < len(self.lines):
                    ln = self.lines[used]
                    self.cv.coords(ln, a[0], a[1], b[0], b[1])
                    self.cv.itemconfig(ln, state="normal",
                                       fill=mix("#5ee7ff", self.bg, d / self.LINK))
                    used += 1
        for ln in self.lines[used:]:
            self.cv.itemconfig(ln, state="hidden")


# ---------------------------------------------------------------- 3) Galaxy
class Galaxy:
    bg = "#03030a"
    N = 650

    def __init__(self, cv, w, h):
        self.cv, self.w, self.h = cv, w, h
        self.cx, self.cy = w / 2, h / 2
        self.R = min(w, h) * 0.46
        self.stars = []
        arms = 3
        for _ in range(self.N):
            r = (random.random() ** 0.6) * self.R
            arm = random.randrange(arms) * (2 * math.pi / arms)
            ang = arm + r / self.R * 3.2 + random.gauss(0, 0.28)
            size = random.choice((1, 1, 1.5, 2, 2.5))
            t = r / self.R
            color = mix("#fff4d6", "#5b7bff", t) if random.random() > 0.15 \
                else mix("#ff8fb8", "#7a3cff", t)
            item = cv.create_oval(0, 0, 0, 0, fill=color, outline="")
            self.stars.append([r, ang, size, item])
        self.core = cv.create_oval(self.cx - 26, self.cy - 16, self.cx + 26,
                                   self.cy + 16, fill="#fff1c9", outline="")
        self.t = 0

    def update(self, dt, mouse):
        self.t += dt
        for s in self.stars:
            r, ang, size, item = s
            s[1] += dt * (28 / (r + 30))        # الداخل أسرع من الخارج
            x = self.cx + r * math.cos(s[1])
            y = self.cy + r * math.sin(s[1]) * 0.5   # ميلان المجرة
            tw = size * (0.8 + 0.3 * math.sin(self.t * 3 + r))
            self.cv.coords(item, x - tw, y - tw, x + tw, y + tw)
        pulse = 1 + 0.08 * math.sin(self.t * 2)
        self.cv.coords(self.core, self.cx - 26 * pulse, self.cy - 16 * pulse,
                       self.cx + 26 * pulse, self.cy + 16 * pulse)


# ---------------------------------------------------------------- App
SCENES = {"1": Matrix, "2": Network, "3": Galaxy}
NAMES = {"1": "Matrix", "2": "Network", "3": "Galaxy"}


class App:
    def __init__(self, root):
        self.root = root
        root.title("Animations")
        root.geometry("1000x650")
        self.cv = tk.Canvas(root, highlightthickness=0)
        self.cv.pack(fill="both", expand=True)
        self.mouse = (-999, -999)
        self.key = "1"
        self.scene = None
        self.last = time.perf_counter()
        self.full = False
        root.bind("<Key>", self.on_key)
        root.bind("<Escape>", lambda e: root.destroy())
        self.cv.bind("<Motion>", lambda e: setattr(self, "mouse", (e.x, e.y)))
        self.cv.bind("<Leave>", lambda e: setattr(self, "mouse", (-999, -999)))
        self.cv.bind("<Configure>", lambda e: self.load())
        self._resize_job = None
        root.after(50, self.tick)

    def load(self):
        # ينتظر قليلا حتى يتوقف تغيير الحجم ثم يعيد بناء المشهد
        if self._resize_job:
            self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(120, self.build)

    def build(self):
        self._resize_job = None
        w, h = self.cv.winfo_width(), self.cv.winfo_height()
        if w < 50 or h < 50:
            return
        self.cv.delete("all")
        cls = SCENES[self.key]
        self.cv.configure(bg=cls.bg)
        self.scene = cls(self.cv, w, h)
        self.hint = self.cv.create_text(
            12, h - 12, anchor="sw", fill="#7d8aa8", font=("Segoe UI", 10),
            text=f"{NAMES[self.key]}   |   1 Matrix   2 Network   3 Galaxy   "
                 f"F fullscreen   Esc quit")

    def on_key(self, e):
        if e.keysym in SCENES.keys() or e.char in SCENES:
            self.key = e.char
            self.build()
        elif e.keysym.lower() == "f":
            self.full = not self.full
            self.root.attributes("-fullscreen", self.full)

    def tick(self):
        now = time.perf_counter()
        dt = min(now - self.last, 0.05)
        self.last = now
        if self.scene:
            self.scene.update(dt, self.mouse)
            self.cv.tag_raise(self.hint)
        self.root.after(FPS_DELAY, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
