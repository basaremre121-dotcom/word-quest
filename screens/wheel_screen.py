import customtkinter as ctk
import tkinter as tk
import random
import math
from datetime import datetime
from config import PAID_SPIN_COST
from audio_engine import AudioEngine


class WheelScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.wheel_angle = 0

        title_lbl = ctk.CTkLabel(self, text="🎡 ŞANS ÇARKI", font=("Arial", 28, "bold"), text_color="#a855f7")
        title_lbl.pack(pady=15)

        self.wheel_coin_lbl = ctk.CTkLabel(self, text=f"Bakiyen: 🪙 {self.controller.coins} Coin", font=("Arial", 16, "bold"), text_color="#facc15")
        self.wheel_coin_lbl.pack(pady=2)

        self.canvas_size = 260
        self.wheel_canvas = tk.Canvas(self, width=self.canvas_size, height=self.canvas_size, bg="#0f172a", highlightthickness=0)
        self.wheel_canvas.pack(pady=15)
        self.draw_wheel(self.wheel_angle)

        today_str = datetime.now().strftime("%Y-%m-%d")
        self.can_spin_free = (self.controller.last_wheel_spin_date != today_str)

        btn_text = "🎰 Çevir (Ücretsiz)" if self.can_spin_free else f"🎰 Çevir ({PAID_SPIN_COST} Coin)"
        btn_color = "#10b981" if self.can_spin_free else "#ec4899"
        is_active = self.can_spin_free or (self.controller.coins >= PAID_SPIN_COST)

        self.spin_btn = ctk.CTkButton(self, text=btn_text, font=("Arial", 18, "bold"), fg_color=btn_color, state="normal" if is_active else "disabled", height=50, width=220, corner_radius=25, command=self.spin)
        self.spin_btn.pack(pady=10)

        back_btn = ctk.CTkButton(self, text="⬅️ Harita", font=("Arial", 14), fg_color="#64748b", hover_color="#475569", corner_radius=18, command=lambda: controller.show_screen("MapScreen"))
        back_btn.pack(pady=10)

    def draw_wheel(self, angle_offset):
        self.wheel_canvas.delete("all")
        cx, cy, r = self.canvas_size / 2, self.canvas_size / 2, 110
        rewards = [10, 25, 50, 100, 150, 200]
        colors = ["#ef4444", "#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899"]
        slice_angle = 360 / len(rewards)

        for i in range(len(rewards)):
            start_angle = angle_offset + (i * slice_angle)
            self.wheel_canvas.create_arc(cx - r, cy - r, cx + r, cy + r, start=start_angle, extent=slice_angle, fill=colors[i], outline="#0f172a", width=2)
            mid_angle = math.radians(start_angle + (slice_angle / 2))
            tx = cx + (r * 0.65) * math.cos(mid_angle)
            ty = cy - (r * 0.65) * math.sin(mid_angle)
            self.wheel_canvas.create_text(tx, ty, text=f"+{rewards[i]}", fill="white", font=("Arial", 11, "bold"))

        self.wheel_canvas.create_oval(cx - 20, cy - 20, cx + 20, cy + 20, fill="#0f172a", outline="#facc15", width=2)
        self.wheel_canvas.create_polygon(cx - 12, cy - r - 8, cx + 12, cy - r - 8, cx, cy - r + 12, fill="#facc15", outline="white", width=1)

    def spin(self):
        self.spin_btn.configure(state="disabled")
        if not self.can_spin_free:
            self.controller.coins -= PAID_SPIN_COST

        self.controller.last_wheel_spin_date = datetime.now().strftime("%Y-%m-%d")
        self.controller.sync_data()

        total_rotations = random.randint(25, 40)
        current_step = 0

        def _animate():
            nonlocal current_step
            if current_step < total_rotations:
                self.wheel_angle = (self.wheel_angle + 18) % 360
                self.draw_wheel(self.wheel_angle)
                current_step += 1
                self.after(int(30 + (current_step * 5)), _animate)
            else:
                rewards = [10, 25, 50, 100, 150, 200]
                final_reward = random.choices(rewards, weights=[40, 30, 15, 10, 4, 1], k=1)[0]
                self.controller.coins += final_reward
                self.controller.sync_data()
                AudioEngine.play_sound("win")
                self.wheel_coin_lbl.configure(text=f"Bakiyen: 🪙 {self.controller.coins} Coin (+{final_reward} Kazandın!)")

        _animate()