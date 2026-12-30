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
        self.size = random.uniform(0.4, 1.1)
        self.base_brightness = random.randint(80, 210)
        self.blink_offset = random.uniform(0, math.pi * 2)
        self.blink_speed = random.uniform(0.6, 2.0)
        self.item = canvas.create_oval(0, 0, 0, 0, fill="#dff8ff", outline="")

    def update(self, dt, width, height, current_time):
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.x < -5:
            self.x = width + 5
        elif self.x > width + 5:
            self.x = -5
        if self.y < -5:
            self.y = height + 5
        elif self.y > height + 5:
            self.y = -5
        wave = (math.sin(current_time * self.blink_speed + self.blink_offset) + 1) / 2
        brightness = int(self.base_brightness * (0.3 + wave * 0.7))
        brightness = max(20, min(255, brightness))
        color = "#000000"
        size = self.size
        self.canvas.coords(self.item, self.x - size, self.y - size, self.x + size, self.y + size)
        self.canvas.itemconfigure(self.item, fill=color)


class RingStar:
    def __init__(self, canvas, index, total, radius):
        self.canvas = canvas
        self.base_angle = (math.pi * 2 * index / total)
        self.radius = radius
        self.x = 0
        self.y = 0
        self.size = random.uniform(2.0, 4.0)
        self.item = canvas.create_oval(0, 0, 0, 0, fill="#000000", outline="")

    def update(self, center_x, center_y, rotation, mouse_x, mouse_y, attraction_distance, dt):
        angle = self.base_angle + rotation
        ring_x = center_x + math.cos(angle) * self.radius
        ring_y = center_y + math.sin(angle) * self.radius
        target_x, target_y = ring_x, ring_y
        dx, dy = mouse_x - ring_x, mouse_y - ring_y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance < attraction_distance:
            strength = (1 - distance / attraction_distance) ** 0.55
            pull_distance = 180 * strength
            if distance > 0:
                target_x += (dx / distance) * pull_distance
                target_y += (dy / distance) * pull_distance
        smooth = min(1.0, 10.0 * dt)
        self.x += (target_x - self.x) * smooth
        self.y += (target_y - self.y) * smooth
        size = self.size
        self.canvas.coords(self.item, self.x - size, self.y - size, self.x + size, self.y + size)


class JerryHUD:
    def __init__(self, width=1200, height=750):
        self.width = width
        self.height = height
        self.root = tk.Tk()
        self.root.title("Jerry")
        self.root.configure(background="white")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.leave_fullscreen)

        self.canvas = tk.Canvas(self.root, background="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.mouse_x = -1000
        self.mouse_y = -1000
        self.center_x = width / 2
        self.center_y = height / 2
        self.rotation = 0.0
        self.rotation_speed = 0.35
        self.last_time = time.perf_counter()
        self.background_stars = []
        for _ in range(60):
            self.background_stars.append(BackgroundStar(self.canvas, width, height))

        self.ring_stars = []
        ring_count = 36
        ring_radii = {165, 190, 215}
        for radius in ring_radii:
            for i in range(ring_count):
                self.ring_stars.append(RingStar(self.canvas, i, ring_count, radius))

        self.title = self.canvas.create_text(
            self.center_x, 55, text="JERRY", fill="#000000",
            font=("Segoe UI", 28, "bold")
        )
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Leave>", self.on_mouse_leave)
        self.canvas.bind("<Configure>", self.on_resize)

        # Chat is an additional floating section; the original canvas remains unchanged.
        self.on_send = None
        self.chat_panel = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        self.chat_panel.place(relx=0.985, rely=0.98, anchor="se", relwidth=0.27, relheight=0.38)
        self.chat_panel.lift()
        self.chat_panel.grid_rowconfigure(1, weight=1)
        self.chat_panel.grid_columnconfigure(0, weight=1)

        header = tk.Frame(self.chat_panel, bg="white")
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 4))
        tk.Label(header, text="CHAT WITH JERRY", bg="white", fg="black",
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        self.status = tk.Label(header, text="READY", bg="white", fg="#555555",
                               font=("Segoe UI", 8))
        self.status.pack(side="right")

        self.chat = scrolledtext.ScrolledText(
            self.chat_panel, wrap=tk.WORD, state="disabled",
            font=("Segoe UI", 9), bg="white", fg="black",
            relief="flat", padx=8, pady=6
        )
        self.chat.grid(row=1, column=0, sticky="nsew", padx=8)
        self.chat.tag_configure("speaker", font=("Segoe UI", 9, "bold"))

        composer = tk.Frame(self.chat_panel, bg="white")
        composer.grid(row=2, column=0, sticky="ew", padx=8, pady=8)
        composer.grid_columnconfigure(0, weight=1)
        self.entry = tk.Entry(composer, font=("Segoe UI", 10), relief="solid", bd=1)
        self.entry.grid(row=0, column=0, sticky="ew", ipady=5, padx=(0, 6))
        self.entry.bind("<Return>", self.send_message)
        tk.Button(composer, text="Send", command=self.send_message,
                  font=("Segoe UI", 9), relief="solid", bd=1).grid(row=0, column=1)

        self.set_send_handler(None)
        self.add_message("Jerry", "Hi! Type here to chat with me.")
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
            self.add_message("Jerry", "Please wait while I finish starting up.")

    def add_message(self, speaker, message):
        def append():
            self.chat.configure(state="normal")
            self.chat.insert(tk.END, f"{speaker}: ", "speaker")
            self.chat.insert(tk.END, f"{str(message).strip()}\n\n")
            self.chat.configure(state="disabled")
            self.chat.see(tk.END)
        self.root.after(0, append)

    def set_status(self, message, color="#555555"):
        self.root.after(0, lambda: self.status.configure(text=message.replace("●", "").strip(), fg=color))

    def toggle_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", not bool(self.root.attributes("-fullscreen")))

    def leave_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", False)

    def on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def on_mouse_leave(self, event):
        self.mouse_x = -1000
        self.mouse_y = -1000

    def on_resize(self, event):
        self.width = event.width
        self.height = event.height
        self.center_x = self.width / 2
        self.center_y = self.height / 2
        self.canvas.coords(self.title, self.center_x, 55)

    def animate(self):
        now = time.perf_counter()
        dt = now - self.last_time
        self.last_time = now
        dt = min(dt, 0.05)
        self.rotation += self.rotation_speed * dt
        for star in self.background_stars:
            star.update(dt, self.width, self.height, now)
        for star in self.ring_stars:
            star.update(self.center_x, self.center_y, self.rotation,
                        self.mouse_x, self.mouse_y, 250, dt)
        self.root.after(16, self.animate)

    def run(self):
        self.root.mainloop()
