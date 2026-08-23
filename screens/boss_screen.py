# screens/boss_screen.py
import customtkinter as ctk
import random
from audio_engine import AudioEngine
from data_manager import DataManager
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

        desc_lbl = ctk.CTkLabel(self, text="Bir zindan canavarı seç ve kelime gücünle alt et!", font=("Arial", 14), text_color="#94a3b8")
        desc_lbl.pack(pady=10)

        boss_scroll = ctk.CTkScrollableFrame(self, width=580, height=650, fg_color="#1e293b", corner_radius=20)
        boss_scroll.pack(pady=10)

        bosses = [
            {"id": "1", "name": "Shadow Goblin", "hp": 100, "reward": 60, "min_lvl": 1, "color": "#10b981", "desc": "Hızlı ama zayıf bir gölge yaratığı."},
            {"id": "2", "name": "Iron Golem", "hp": 180, "reward": 100, "min_lvl": 3, "color": "#64748b", "desc": "Ağır zırhlı ve yüksek cana sahip dev."},
            {"id": "3", "name": "Fire Drake", "hp": 260, "reward": 150, "min_lvl": 5, "color": "#f97316", "desc": "Alevler püskürten tehlikeli ejderha yavrusu."},
            {"id": "4", "name": "Quantum Dragon", "hp": 400, "reward": 250, "min_lvl": 8, "color": "#a855f7", "desc": "Zamanı büken en güçlü boss."}
        ]

        for b in bosses:
            is_unlocked = self.controller.unlocked_level >= b["min_lvl"]
            card = ctk.CTkFrame(boss_scroll, fg_color="#0f172a", corner_radius=15, border_width=1, border_color=b["color"] if is_unlocked else "#334155")
            card.pack(fill="x", padx=10, pady=8)

            info_box = ctk.CTkFrame(card, fg_color="transparent")
            info_box.pack(side="left", padx=15, pady=12, fill="x", expand=True)

            name_lbl = ctk.CTkLabel(info_box, text=f"{b['name']}", font=("Arial", 16, "bold"), text_color=b["color"] if is_unlocked else "#64748b")
            name_lbl.pack(anchor="w")

            desc_b = ctk.CTkLabel(info_box, text=b["desc"], font=("Arial", 12), text_color="#94a3b8")
            desc_b.pack(anchor="w", pady=(2, 4))

            stat_lbl = ctk.CTkLabel(info_box, text=f"❤️ {b['hp']} HP  |  🪙 +{b['reward']} Coin  |  🔓 Seviye {b['min_lvl']}+", font=("Arial", 12, "bold"), text_color="#facc15" if is_unlocked else "#475569")
            stat_lbl.pack(anchor="w")

            btn_box = ctk.CTkFrame(card, fg_color="transparent")
            btn_box.pack(side="right", padx=15)

            fight_btn = ctk.CTkButton(
                btn_box,
                text="⚔️ Savaş" if is_unlocked else "🔒 Kilitli",
                font=("Arial", 13, "bold"),
                fg_color=b["color"] if is_unlocked else "#334155",
                hover_color="#b91c1c",
                width=90,
                height=38,
                corner_radius=19,
                state="normal" if is_unlocked else "disabled",
                command=lambda b_data=b: self.start_boss(b_data)
            )
            fight_btn.pack()

    def start_boss(self, b_data):
        pool = []
        for lvl_num in range(1, self.controller.unlocked_level + 1):
            k = str(lvl_num)
            if k in self.controller.levels:
                pool.extend(self.controller.levels[k]["words"])

        if not pool:
            return

        self.controller.boss_id = b_data["id"]
        self.controller.boss_name = b_data["name"]
        self.controller.boss_max_hp = b_data["hp"]
        self.controller.boss_current_hp = b_data["hp"]
        self.controller.boss_reward = b_data["reward"]
        self.controller.boss_word_pool = pool
        self.controller.show_screen("BossBattleScreen")


class BossBattleScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.current_word = None
        self.options = []
        self.option_buttons = []

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        exit_btn = ctk.CTkButton(top_bar, text="🏳️ Kaç", font=("Arial", 13, "bold"), fg_color="#ef4444", hover_color="#dc2626", width=80, height=36, corner_radius=18, command=lambda: controller.show_screen("BossSelectScreen"))
        exit_btn.pack(side="left", padx=10, pady=8)

        self.boss_title_lbl = ctk.CTkLabel(top_bar, text=f"⚔️ {self.controller.boss_name}", font=("Arial", 16, "bold"), text_color="#f87171")
        self.boss_title_lbl.pack(side="right", padx=15, pady=8)

        hp_frame = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=12)
        hp_frame.pack(fill="x", padx=25, pady=5)

        self.hp_text = ctk.CTkLabel(hp_frame, text=f"HP: {self.controller.boss_current_hp} / {self.controller.boss_max_hp}", font=("Arial", 13, "bold"), text_color="#ef4444")
        self.hp_text.pack(pady=(6, 2))

        self.hp_bar = ctk.CTkProgressBar(hp_frame, width=540, height=14, progress_color="#ef4444")
        self.hp_bar.set(self.controller.boss_current_hp / self.controller.boss_max_hp)
        self.hp_bar.pack(pady=(2, 8))

        self.canvas_frame = ctk.CTkFrame(self, width=540, height=220, fg_color="#020617", corner_radius=16)
        self.canvas_frame.pack(pady=10)
        self.canvas_frame.pack_propagate(False)

        import tkinter as tk
        self.canvas = tk.Canvas(self.canvas_frame, width=540, height=220, bg="#020617", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.draw_monster()

        self.word_card = ctk.CTkFrame(self, width=540, height=85, fg_color="#1e293b", corner_radius=18)
        self.word_card.pack(pady=10)
        self.word_card.pack_propagate(False)

        self.word_lbl = ctk.CTkLabel(self.word_card, text="", font=("Arial", 26, "bold"), text_color="#38bdf8")
        self.word_lbl.pack(expand=True)

        self.opts_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.opts_frame.pack(pady=10)

        for i in range(4):
            r, c = divmod(i, 2)
            btn = ctk.CTkButton(
                self.opts_frame, text="", font=("Arial", 14, "bold"),
                width=260, height=52, corner_radius=16,
                fg_color="#334155", hover_color="#475569",
                command=lambda idx=i: self.check_boss_answer(idx)
            )
            btn.grid(row=r, column=c, padx=8, pady=8)
            self.option_buttons.append(btn)

        self.status_lbl = ctk.CTkLabel(self, text="", font=("Arial", 14, "bold"))
        self.status_lbl.pack(pady=5)

        self.load_next_question()

    def draw_monster(self):
        self.canvas.delete("all")
        cx, cy = 270, 110
        b_id = self.controller.boss_id

        if b_id == "1":
            self.canvas.create_oval(cx-45, cy-40, cx+45, cy+40, fill="#10b981", outline="#047857", width=3)
            self.canvas.create_polygon(cx-40, cy-30, cx-60, cy-70, cx-25, cy-40, fill="#10b981", outline="#047857")
            self.canvas.create_polygon(cx+40, cy-30, cx+60, cy-70, cx+25, cy-40, fill="#10b981", outline="#047857")
            self.canvas.create_oval(cx-20, cy-15, cx-5, cy, fill="#ef4444")
            self.canvas.create_oval(cx+5, cy-15, cx+20, cy, fill="#ef4444")
            self.canvas.create_arc(cx-20, cy+5, cx+20, cy+25, start=0, extent=180, fill="#0f172a")

        elif b_id == "2":
            self.canvas.create_rectangle(cx-55, cy-50, cx+55, cy+50, fill="#64748b", outline="#334155", width=4)
            self.canvas.create_rectangle(cx-65, cy-30, cx-55, cy+30, fill="#475569")
            self.canvas.create_rectangle(cx+55, cy-30, cx+65, cy+30, fill="#475569")
            self.canvas.create_rectangle(cx-30, cy-20, cx-10, cy-5, fill="#38bdf8")
            self.canvas.create_rectangle(cx+10, cy-20, cx+30, cy-5, fill="#38bdf8")

        elif b_id == "3":
            self.canvas.create_polygon(cx-70, cy+20, cx, cy-60, cx+70, cy+20, fill="#ea580c", outline="#9a3412", width=3)
            self.canvas.create_polygon(cx-35, cy, cx-90, cy-40, cx-50, cy-10, fill="#f97316")
            self.canvas.create_polygon(cx+35, cy, cx+90, cy-40, cx+50, cy-10, fill="#f97316")
            self.canvas.create_oval(cx-25, cy-20, cx-10, cy-5, fill="#facc15")
            self.canvas.create_oval(cx+10, cy-20, cx+25, cy-5, fill="#facc15")

        else:
            self.canvas.create_oval(cx-60, cy-50, cx+60, cy+50, fill="#6b21a8", outline="#c084fc", width=4)
            self.canvas.create_polygon(cx-40, cy-45, cx-80, cy-80, cx-20, cy-50, fill="#9333ea", outline="#c084fc")
            self.canvas.create_polygon(cx+40, cy-45, cx+80, cy-80, cx+20, cy-50, fill="#9333ea", outline="#c084fc")
            self.canvas.create_oval(cx-25, cy-15, cx-8, cy+2, fill="#38bdf8")
            self.canvas.create_oval(cx+8, cy-15, cx+25, cy+2, fill="#38bdf8")

    def trigger_shake(self):
        orig_x = self.canvas_frame.winfo_x()
        orig_y = self.canvas_frame.winfo_y()

        def _shake(step=0):
            if step < 6:
                dx = random.randint(-6, 6)
                dy = random.randint(-4, 4)
                self.canvas_frame.place(x=orig_x + dx, y=orig_y + dy)
                self.after(30, lambda: _shake(step + 1))
            else:
                self.canvas_frame.place_forget()
                self.canvas_frame.pack(pady=10)

        _shake()

    def load_next_question(self):
        pool = self.controller.boss_word_pool
        if not pool:
            return
        self.current_word = random.choice(pool)
        self.word_lbl.configure(text=self.current_word["en"].capitalize())

        wrongs = [w["tr"] for w in pool if w["tr"] != self.current_word["tr"]]
        self.options = GameLogic.generate_options(self.current_word["tr"], wrongs)

        for i, btn in enumerate(self.option_buttons):
            btn.configure(text=self.options[i].capitalize(), fg_color="#334155", state="normal")
        self.status_lbl.configure(text="")

    def check_boss_answer(self, idx):
        for btn in self.option_buttons:
            btn.configure(state="disabled")

        selected = self.options[idx]
        if selected == self.current_word["tr"]:
            self.option_buttons[idx].configure(fg_color="#10b981")
            dmg = random.randint(30, 45)
            self.controller.boss_current_hp = max(0, self.controller.boss_current_hp - dmg)
            self.hp_bar.set(self.controller.boss_current_hp / self.controller.boss_max_hp)
            self.hp_text.configure(text=f"HP: {self.controller.boss_current_hp} / {self.controller.boss_max_hp}")

            AudioEngine.play_sound("slash")
            self.trigger_shake()
            self.status_lbl.configure(text=f"💥 VURUŞ! Canavara {dmg} Hasar Verdin!", text_color="#4ade80")

            if self.controller.boss_current_hp <= 0:
                AudioEngine.play_sound("monster_dead")
                self.controller.track_quest("q_boss", 1)
                self.controller.track_achievement("ach_boss", 1, mode="add")
                self.controller.coins += self.controller.boss_reward
                self.controller.sync_data()
                self.status_lbl.configure(text=f"🎉 TEBRİKLER! Boss Yok Edildi! (+{self.controller.boss_reward} Coin)", text_color="#facc15")
                self.after(2000, lambda: self.controller.show_screen("BossSelectScreen"))
                return

            self.after(1000, self.load_next_question)
        else:
            self.option_buttons[idx].configure(fg_color="#ef4444")
            for b in self.option_buttons:
                if b.cget("text").lower() == self.current_word["tr"].lower():
                    b.configure(fg_color="#10b981")
            AudioEngine.play_sound("wrong")
            self.status_lbl.configure(text="⚠️ Iskaladın! Boss Karşı Saldırı Yaptı!", text_color="#ef4444")
            self.after(1500, self.load_next_question)