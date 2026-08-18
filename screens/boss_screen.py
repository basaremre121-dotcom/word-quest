import customtkinter as ctk
import tkinter as tk
import random
from config import MONSTERS
from audio_engine import AudioEngine
from game_logic import GameLogic


class BossSelectScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Harita", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("MapScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        title_lbl = ctk.CTkLabel(top_bar, text="👹 BOSS ARENASI", font=("Arial", 18, "bold"), text_color="#ef4444")
        title_lbl.pack(side="right", padx=15, pady=8)

        arena_scroll = ctk.CTkScrollableFrame(self, width=580, height=600, fg_color="#1e293b", corner_radius=18)
        arena_scroll.pack(pady=10)

        for b_id, b_data in MONSTERS.items():
            if b_id in ("0", "99"):
                continue
            lvl_req = int(b_id)
            is_unlocked = lvl_req <= self.controller.unlocked_level

            card = ctk.CTkFrame(arena_scroll, fg_color="#0f172a" if is_unlocked else "#1e293b", corner_radius=15, border_width=1, border_color="#ef4444" if is_unlocked else "#334155")
            card.pack(fill="x", padx=12, pady=8)

            left_box = ctk.CTkFrame(card, fg_color="transparent")
            left_box.pack(side="left", padx=15, pady=12)

            name_lbl = ctk.CTkLabel(left_box, text=b_data["name"], font=("Arial", 16, "bold"), text_color="#f87171" if is_unlocked else "#64748b")
            name_lbl.pack(anchor="w")

            stats_lbl = ctk.CTkLabel(left_box, text=f"❤️ HP: {b_data['hp']}  |  🪙 Ödül: +{b_data['reward']} Coin", font=("Arial", 13), text_color="#facc15" if is_unlocked else "#475569")
            stats_lbl.pack(anchor="w", pady=(4, 0))

            if is_unlocked:
                fight_btn = ctk.CTkButton(card, text="⚔️ Savaş!", font=("Arial", 14, "bold"), fg_color="#dc2626", hover_color="#b91c1c", width=110, height=40, corner_radius=20, command=lambda bid=b_id, bdata=b_data: self.start_fight(bid, bdata))
                fight_btn.pack(side="right", padx=15)
            else:
                lock_lbl = ctk.CTkLabel(card, text=f"🔒 Level {lvl_req} Gerekli", font=("Arial", 13, "bold"), text_color="#64748b")
                lock_lbl.pack(side="right", padx=20)

    def start_fight(self, boss_id, boss_data):
        self.controller.boss_id = str(boss_id)
        self.controller.boss_name = boss_data["name"]
        self.controller.boss_max_hp = boss_data["hp"]
        self.controller.boss_current_hp = boss_data["hp"]
        self.controller.boss_reward = boss_data["reward"]

        pool = []
        for l_num in range(1, self.controller.unlocked_level + 1):
            if str(l_num) in self.controller.levels:
                pool.extend(self.controller.levels[str(l_num)]["words"])
        self.controller.boss_word_pool = pool if pool else self.controller.levels["1"]["words"]
        self.controller.combo_count = 0
        self.controller.show_screen("BossBattleScreen")


class BossBattleScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.boss_hit_flash = False
        self.floating_dmg_text = None

        self.current_word = random.choice(self.controller.boss_word_pool)
        self.golden_active = GameLogic.is_golden_word()
        AudioEngine.speak(self.current_word["en"])

        top_frame = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_frame.pack(fill="x", padx=20, pady=10)

        back_btn = ctk.CTkButton(top_frame, text="🏳️ Kaç", width=60, corner_radius=15, fg_color="#64748b", command=lambda: controller.show_screen("BossSelectScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        self.lives_label = ctk.CTkLabel(top_frame, text=f"{'❤️ ' * self.controller.lives}", font=("Arial", 16))
        self.lives_label.pack(side="left", padx=10)

        self.combo_lbl = ctk.CTkLabel(top_frame, text=f"🔥 Combo: x{self.controller.combo_count}", font=("Arial", 15, "bold"), text_color="#f97316")
        self.combo_lbl.pack(side="left", padx=15)

        self.coin_label = ctk.CTkLabel(top_frame, text=f"🪙 {self.controller.coins}", font=("Arial", 16, "bold"), text_color="#facc15")
        self.coin_label.pack(side="right", padx=15)

        arena_frame = ctk.CTkFrame(self, fg_color="#090d16", corner_radius=18, border_width=2, border_color="#ef4444")
        arena_frame.pack(fill="x", padx=20, pady=4)

        m_top = ctk.CTkFrame(arena_frame, fg_color="transparent")
        m_top.pack(fill="x", padx=15, pady=(8, 2))

        self.boss_title_lbl = ctk.CTkLabel(m_top, text=f"⚔️ {self.controller.boss_name}", font=("Arial", 16, "bold"), text_color="#f87171")
        self.boss_title_lbl.pack(side="left")

        hp_ratio = max(0.0, self.controller.boss_current_hp / self.controller.boss_max_hp)
        self.boss_hp_text = ctk.CTkLabel(m_top, text=f"{max(0, self.controller.boss_current_hp)} / {self.controller.boss_max_hp} HP", font=("Arial", 13, "bold"), text_color="#4ade80")
        self.boss_hp_text.pack(side="right")

        self.boss_bar = ctk.CTkProgressBar(arena_frame, width=540, height=12, progress_color="#ef4444")
        self.boss_bar.set(hp_ratio)
        self.boss_bar.pack(padx=15, pady=(2, 6))

        self.boss_canvas = tk.Canvas(arena_frame, width=540, height=180, bg="#090d16", highlightthickness=0)
        self.boss_canvas.pack(pady=4)
        self.draw_boss()

        card_color = "#854d0e" if self.golden_active else "#1e293b"
        card_border = "#facc15" if self.golden_active else "#38bdf8"
        card_frame = ctk.CTkFrame(self, width=540, height=140, corner_radius=18, fg_color=card_color, border_width=2, border_color=card_border)
        card_frame.pack(pady=6)
        card_frame.pack_propagate(False)

        card_label = ctk.CTkLabel(card_frame, text=self.current_word["en"].capitalize(), font=("Arial", 32, "bold"), text_color="#38bdf8")
        card_label.place(relx=0.5, rely=0.45, anchor="center")

        listen_btn = ctk.CTkButton(card_frame, text="🔊 Dinle", width=75, height=26, font=("Arial", 11, "bold"), fg_color="#334155", hover_color="#475569", corner_radius=13, command=lambda: AudioEngine.speak(self.current_word["en"]))
        listen_btn.place(relx=0.5, rely=0.82, anchor="center")

        options_frame = ctk.CTkFrame(self, fg_color="transparent")
        options_frame.pack(pady=4)

        correct_tr = self.current_word["tr"]
        distractors = GameLogic.get_smart_distractors(self.controller.levels, self.current_word, "5", count=3)
        options = distractors + [correct_tr]
        random.shuffle(options)

        for i, opt in enumerate(options):
            r, c = i // 2, i % 2
            btn = ctk.CTkButton(options_frame, text=opt.capitalize(), font=("Arial", 14, "bold"), width=240, height=42, corner_radius=15, fg_color="#334155", hover_color="#0284c7", command=lambda choice=opt: self.check_answer(choice))
            btn.grid(row=r, column=c, padx=8, pady=4)

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(pady=4)

        self.entry = ctk.CTkEntry(input_frame, width=280, height=40, placeholder_text="Veya buraya yazıp Enter'la...", font=("Arial", 14), justify="center", corner_radius=20)
        self.entry.grid(row=0, column=0, padx=5)
        self.entry.bind("<Return>", lambda event: self.check_answer(self.entry.get()))

        self.status_label = ctk.CTkLabel(self, text="", font=("Arial", 14, "bold"))
        self.status_label.pack(pady=2)
        self.entry.focus()

    def draw_boss(self, dx=0, dy=0):
        self.boss_canvas.delete("all")
        cx, cy = 270 + dx, 110 + dy
        self.boss_canvas.create_oval(cx - 100, cy + 50, cx + 100, cy + 78, fill="#0f172a", outline="#334155", width=2)
        self.boss_canvas.create_oval(cx - 70, cy + 56, cx + 70, cy + 72, fill="#020617", outline="")

        b_id = self.controller.boss_id
        if b_id in ("1", "0", "99"):
            color = "#10b981" if not self.boss_hit_flash else "#ffffff"
            self.boss_canvas.create_oval(cx - 65, cy - 35, cx + 65, cy + 60, fill=color, outline="#059669", width=3)
            self.boss_canvas.create_oval(cx - 28, cy + 5, cx - 10, cy + 25, fill="#0f172a")
            self.boss_canvas.create_oval(cx + 10, cy + 5, cx + 28, cy + 25, fill="#0f172a")
        elif b_id in ("5", "10"):
            color = "#dc2626" if not self.boss_hit_flash else "#ffffff"
            self.boss_canvas.create_polygon(cx - 115, cy - 40, cx - 40, cy - 10, cx - 20, cy + 45, fill="#991b1b")
            self.boss_canvas.create_polygon(cx + 115, cy - 40, cx + 40, cy - 10, cx + 20, cy + 45, fill="#991b1b")
            self.boss_canvas.create_oval(cx - 50, cy - 25, cx + 50, cy + 60, fill=color, outline="#7f1d1d", width=3)
        else:
            color = "#0284c7" if not self.boss_hit_flash else "#ffffff"
            self.boss_canvas.create_polygon(cx - 75, cy - 10, cx + 75, cy - 10, cx + 50, cy + 60, cx - 50, cy + 60, fill=color, outline="#075985", width=3)

        if self.floating_dmg_text:
            self.boss_canvas.create_text(cx, cy - 65, text=self.floating_dmg_text, fill="#facc15", font=("Arial", 18, "bold"))

    def check_answer(self, user_input):
        is_correct = GameLogic.clean_str(user_input) == GameLogic.clean_str(self.current_word["tr"])
        if is_correct:
            self.controller.combo_count += 1
            AudioEngine.play_sound("slash")
            dmg = GameLogic.calculate_attack_damage(self.controller.combo_count, self.golden_active)
            self.controller.boss_current_hp = max(0, self.controller.boss_current_hp - dmg)

            self.floating_dmg_text = f"💥 -{dmg} HP!"
            self.boss_hit_flash = True
            self.animate_hit(3)

            self.boss_hp_text.configure(text=f"{max(0, self.controller.boss_current_hp)} / {self.controller.boss_max_hp} HP")
            self.boss_bar.set(max(0.0, self.controller.boss_current_hp / self.controller.boss_max_hp))

            if self.controller.boss_current_hp <= 0:
                AudioEngine.play_sound("monster_dead")
                self.controller.coins += self.controller.boss_reward
                self.controller.sync_data()
                self.controller.show_screen("BossSelectScreen")
            else:
                self.after(450, lambda: self.controller.show_screen("BossBattleScreen"))
        else:
            self.controller.combo_count = 0
            self.controller.lives -= 1
            self.controller.sync_data()
            AudioEngine.play_sound("wrong")
            if self.controller.lives <= 0:
                self.controller.show_screen("MapScreen")
            else:
                self.after(500, lambda: self.controller.show_screen("BossBattleScreen"))

    def animate_hit(self, steps):
        if steps > 0:
            self.draw_boss(random.choice([-6, 6]), random.choice([-3, 3]))
            self.after(40, lambda: self.animate_hit(steps - 1))
        else:
            self.boss_hit_flash = False
            self.floating_dmg_text = None
            self.draw_boss(0, 0)
