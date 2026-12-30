import tkinter as tk
from tkinter import scrolledtext
import math
import random
import time


class BackgroundStar:
    def __init__(self, canvas, width, height):
        self.canvas = canvas
        self.x = random.uniform(0, width)
        self.y = random.uniform(0, height)
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.size = random.uniform(0.5, 1.5)
        self.item = canvas.create_oval(0, 0, 0, 0, fill="#6d849b", outline="")

    def update(self, dt, width, height):
        self.x = (self.x + self.vx * dt) % max(width, 1)
        self.y = (self.y + self.vy * dt) % max(height, 1)
        s = self.size
        self.canvas.coords(self.item, self.x - s, self.y - s, self.x + s, self.y + s)


class RingStar:
    def __init__(self, canvas, index, total, radius):
        self.canvas = canvas
        self.angle = math.tau * index / total
        self.radius = radius
        self.size = random.uniform(1.5, 3.2)
        self.item = canvas.create_oval(0, 0, 0, 0, fill="#54d9ff", outline="")

    def update(self, cx, cy, rotation, mouse_x, mouse_y, dt):
        angle = self.angle + rotation
        x = cx + math.cos(angle) * self.radius
        y = cy + math.sin(angle) * self.radius
        dx, dy = mouse_x - x, mouse_y - y
        distance = math.hypot(dx, dy)
        if 0 < distance < 190:
            pull = (1 - distance / 190) * 38
            x += dx / distance * pull
            y += dy / distance * pull
        s = self.size
        self.canvas.coords(self.item, x - s, y - s, x + s, y + s)


class JerryHUD:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Jerry — Personal AI Assistant")
        self.root.configure(bg="#07111e")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.leave_fullscreen)

        self.on_send = None
        self.last_time = time.perf_counter()
        self.rotation = 0.0
        self.mouse_x = -1000
        self.mouse_y = -1000

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=3, minsize=360)
        self.root.grid_columnconfigure(1, weight=2, minsize=360)

        self.visual = tk.Frame(self.root, bg="#07111e")
        self.visual.grid(row=0, column=0, sticky="nsew")
        self.visual.grid_rowconfigure(0, weight=1)
        self.visual.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(self.visual, bg="#07111e", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Leave>", self.on_mouse_leave)

        self.chat_panel = tk.Frame(self.root, bg="#0c1a2a", padx=24, pady=22)
        self.chat_panel.grid(row=0, column=1, sticky="nsew")
        self.chat_panel.grid_rowconfigure(2, weight=1)
        self.chat_panel.grid_columnconfigure(0, weight=1)

        header = tk.Frame(self.chat_panel, bg="#0c1a2a")
        header.grid(row=0, column=0, sticky="ew")
        tk.Label(header, text="JERRY", font=("Segoe UI", 23, "bold"),
                 fg="#e7f7ff", bg="#0c1a2a").pack(side="left")
        tk.Label(header, text="  •  AI ASSISTANT", font=("Segoe UI", 9, "bold"),
                 fg="#58d9ff", bg="#0c1a2a").pack(side="left", pady=(9, 0))
        self.status = tk.Label(self.chat_panel, text="●  READY  —  Say “Jerry” or type below",
                               font=("Segoe UI", 10), fg="#79dcb4", bg="#0c1a2a",
                               anchor="w")
        self.status.grid(row=1, column=0, sticky="ew", pady=(18, 12))

        self.chat = scrolledtext.ScrolledText(
            self.chat_panel, wrap=tk.WORD, state="disabled",
            font=("Segoe UI", 11), bg="#101f31", fg="#e6f0fa",
            insertbackground="#ffffff", relief="flat", padx=15, pady=14,
            spacing1=5, spacing3=9
        )
        self.chat.grid(row=2, column=0, sticky="nsew")
        self.chat.tag_configure("you", foreground="#65d8ff", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("jerry", foreground="#7ee0b8", font=("Segoe UI", 10, "bold"))
        self.chat.tag_configure("body", foreground="#e6f0fa")

        composer = tk.Frame(self.chat_panel, bg="#0c1a2a")
        composer.grid(row=3, column=0, sticky="ew", pady=(16, 0))
        composer.grid_columnconfigure(0, weight=1)
        self.entry = tk.Entry(composer, font=("Segoe UI", 12), bg="#172a40",
                              fg="#ffffff", insertbackground="#ffffff",
                              relief="flat", borderwidth=0)
        self.entry.grid(row=0, column=0, sticky="ew", ipady=13, padx=(0, 10))
        self.entry.bind("<Return>", self.send_message)
        tk.Button(composer, text="SEND  ➤", command=self.send_message,
                  font=("Segoe UI", 10, "bold"), bg="#087eaa", fg="white",
                  activebackground="#0a9bcf", activeforeground="white",
                  relief="flat", padx=18, pady=12, cursor="hand2").grid(row=0, column=1)

        tk.Label(self.chat_panel, text="ENTER to send  •  F11 to toggle fullscreen  •  ESC to exit fullscreen",
                 font=("Segoe UI", 8), fg="#71869c", bg="#0c1a2a",
                 anchor="w").grid(row=4, column=0, sticky="ew", pady=(14, 0))

        self.add_message("Jerry", "Hi! I'm ready. Type a message here or wake me by saying “Jerry”.")
        self.background_stars = [BackgroundStar(self.canvas, 900, 900) for _ in range(75)]
        self.ring_stars = [
            RingStar(self.canvas, i, 42, radius)
            for radius in (115, 145, 175) for i in range(42)
        ]
        self.title_item = self.canvas.create_text(
            0, 0, text="JERRY", fill="#d9f6ff",
            font=("Segoe UI", 30, "bold")
        )
        self.subtitle_item = self.canvas.create_text(
            0, 0, text="PERSONAL AI  •  VOICE INTERFACE",
            fill="#5d91aa", font=("Segoe UI", 9, "bold")
        )
        self.animate()

    def set_send_handler(self, handler):
        self.on_send = handler

    def send_message(self, event=None):
        message = self.entry.get().strip()
        if not message:
            return
        self.entry.delete(0, tk.END)
        self.add_message("You", message)
        if self.on_send:
            self.on_send(message)
        else:
            self.add_message("Jerry", "The assistant is still starting. Please try again in a moment.")

    def add_message(self, speaker, message):
        def append():
            self.chat.configure(state="normal")
            tag = "you" if speaker.lower() == "you" else "jerry"
            self.chat.insert(tk.END, speaker.upper() + "\n", tag)
            self.chat.insert(tk.END, str(message).strip() + "\n\n", "body")
            self.chat.configure(state="disabled")
            self.chat.see(tk.END)
        self.root.after(0, append)

    def set_status(self, message, color="#79dcb4"):
        self.root.after(0, lambda: self.status.configure(text=message, fg=color))

    def toggle_fullscreen(self, event=None):
        current = bool(self.root.attributes("-fullscreen"))
        self.root.attributes("-fullscreen", not current)

    def leave_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", False)

    def on_mouse_move(self, event):
        self.mouse_x, self.mouse_y = event.x, event.y

    def on_mouse_leave(self, event):
        self.mouse_x, self.mouse_y = -1000, -1000

    def on_resize(self, event):
        self.width, self.height = event.width, event.height
        self.center_x, self.center_y = self.width * 0.5, self.height * 0.48
        self.canvas.coords(self.title_item, self.center_x, self.center_y + 225)
        self.canvas.coords(self.subtitle_item, self.center_x, self.center_y + 255)

    def animate(self):
        now = time.perf_counter()
        dt = min(now - self.last_time, 0.05)
        self.last_time = now
        self.rotation += 0.32 * dt
        width = max(self.canvas.winfo_width(), 1)
        height = max(self.canvas.winfo_height(), 1)
        cx, cy = width * 0.5, height * 0.48
        for star in self.background_stars:
            star.update(dt, width, height)
        for star in self.ring_stars:
            star.update(cx, cy, self.rotation, self.mouse_x, self.mouse_y, dt)
        self.root.after(16, self.animate)

    def run(self):
        self.root.mainloop()
