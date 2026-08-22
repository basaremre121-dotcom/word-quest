# screens/map_screen.py
import customtkinter as ctk
import random


class MapScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.controller.update_energy_system()

        user_data = self.controller.users.get(self.controller.current_user, {})
        avatar = user_data.get("active_avatar", "🧙‍♂️ Wizard")
        title = user_data.get("active_title", "Novice Learner")

        top_frame = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=18, border_width=1, border_color="#1e293b")
        top_frame.pack(fill="x", padx=20, pady=12)

        user_lbl = ctk.CTkLabel(top_frame, text=f"{avatar} {self.controller.current_user}\n[{title}]", font=("Arial", 13, "bold"), text_color="#38bdf8")
        user_lbl.pack(side="left", padx=15, pady=10)

        self.map_lives_lbl = ctk.CTkLabel(top_frame, text=f"{'❤️ ' * self.controller.lives}\n({self.controller.get_time_until_next_life()})", font=("Arial", 12, "bold"), text_color="#ef4444")
        self.map_lives_lbl.pack(side="left", padx=10)
        self.controller.active_map_lives_lbl = self.map_lives_lbl

        coin_lbl = ctk.CTkLabel(top_frame, text=f"🪙 {self.controller.coins}\nCoins", font=("Arial", 14, "bold"), text_color="#facc15")
        coin_lbl.pack(side="right", padx=15, pady=10)

        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(pady=4)

        add_btn = ctk.CTkButton(nav_frame, text="➕ Ekle", font=("Arial", 11, "bold"), fg_color="#10b981", hover_color="#059669", width=62, height=36, corner_radius=18, command=lambda: controller.show_screen("AddWordScreen"))
        add_btn.grid(row=0, column=0, padx=2)

        my_deck_btn = ctk.CTkButton(nav_frame, text="📚 Destem", font=("Arial", 11, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=70, height=36, corner_radius=18, command=lambda: controller.show_screen("MyDeckScreen"))
        my_deck_btn.grid(row=0, column=1, padx=2)

        quest_btn = ctk.CTkButton(nav_frame, text="📜 Görev", font=("Arial", 11, "bold"), fg_color="#eab308", hover_color="#ca8a04", width=65, height=36, corner_radius=18, command=lambda: controller.show_screen("QuestScreen"))
        quest_btn.grid(row=0, column=2, padx=2)

        rush_btn = ctk.CTkButton(nav_frame, text="⚡ Rush", font=("Arial", 11, "bold"), fg_color="#ef4444", hover_color="#dc2626", width=62, height=36, corner_radius=18, command=self.start_rush_mode)
        rush_btn.grid(row=0, column=3, padx=2)

        boss_btn = ctk.CTkButton(nav_frame, text="👹 Arena", font=("Arial", 11, "bold"), fg_color="#dc2626", hover_color="#b91c1c", width=65, height=36, corner_radius=18, command=lambda: controller.show_screen("BossSelectScreen"))
        boss_btn.grid(row=0, column=4, padx=2)

        wheel_btn = ctk.CTkButton(nav_frame, text="🎡 Çark", font=("Arial", 11, "bold"), fg_color="#8b5cf6", hover_color="#7c3aed", width=60, height=36, corner_radius=18, command=lambda: controller.show_screen("WheelScreen"))
        wheel_btn.grid(row=0, column=5, padx=2)

        shop_btn = ctk.CTkButton(nav_frame, text="🛍️ Market", font=("Arial", 11, "bold"), fg_color="#f59e0b", hover_color="#d97706", width=65, height=36, corner_radius=18, command=lambda: controller.show_screen("ShopScreen"))
        shop_btn.grid(row=0, column=6, padx=2)

        map_frame = ctk.CTkScrollableFrame(self, width=600, height=520, fg_color="#1e293b", corner_radius=20)
        map_frame.pack(pady=8)

        special_keys = ["0", "99"]
        for sp_key in special_keys:
            if sp_key in self.controller.levels:
                lvl_name = self.controller.levels[sp_key].get("name", "Özel Seviye")
                word_cnt = len(self.controller.levels[sp_key].get("words", []))
                btn_color = "#10b981" if sp_key == "0" else "#f59e0b"

                bubble_btn = ctk.CTkButton(
                    map_frame, text=f"{lvl_name} ({word_cnt} Kelime)", font=("Arial", 14, "bold"),
                    width=440, height=58, corner_radius=29, fg_color=btn_color,
                    command=lambda k=sp_key: self.start_level(k)
                )
                bubble_btn.pack(pady=6)

        for lvl_num in range(1, 11):
            lvl_key = str(lvl_num)
            if lvl_key not in self.controller.levels:
                continue

            is_completed = lvl_num < self.controller.unlocked_level
            is_current = lvl_num == self.controller.unlocked_level
            is_unlocked = lvl_num <= self.controller.unlocked_level
            lvl_name = self.controller.levels[lvl_key].get("name", f"Level {lvl_num}")

            if is_completed:
                btn_color = "#10b981"
                btn_text = f"✅ Level {lvl_num} (Tamamlandı)\n{lvl_name}"
            elif is_current:
                btn_color = "#a855f7" if lvl_num == 10 else "#0284c7"
                btn_text = f"🔴 Level {lvl_num}\n{lvl_name}"
            else:
                btn_color = "#334155"
                btn_text = f"🔒 Level {lvl_num}\n(Kilitli)"

            bubble_btn = ctk.CTkButton(
                map_frame, text=btn_text, font=("Arial", 15, "bold"),
                width=440, height=62, corner_radius=30,
                fg_color=btn_color, hover_color="#059669" if is_completed else ("#0369a1" if is_unlocked else "#334155"),
                state="normal" if is_unlocked else "disabled",
                command=lambda k=lvl_key: self.start_level(k)
            )
            bubble_btn.pack(pady=8)

        logout_btn = ctk.CTkButton(self, text="🚪 Çıkış Yap", font=("Arial", 12), fg_color="#64748b", hover_color="#475569", width=100, corner_radius=15, command=lambda: controller.show_screen("LoginScreen"))
        logout_btn.pack(pady=5)

    def start_level(self, level_key):
        if self.controller.lives <= 0:
            return
        self.controller.current_level = level_key
        self.controller.word_index = 0
        self.controller.combo_count = 0
        self.controller.consecutive_wrongs = 0
        self.controller.is_rush_mode = False
        self.controller.custom_deck_mode = (level_key == "0")
        self.controller.show_screen("GameScreen")

    def start_rush_mode(self):
        pool = []
        for lvl_key, lvl_val in self.controller.levels.items():
            if str(lvl_key) != "99":
                if isinstance(lvl_val, dict) and "words" in lvl_val:
                    pool.extend(lvl_val["words"])
                elif isinstance(lvl_val, list):
                    pool.extend(lvl_val)

        if not pool:
            pool = [
                {"en": "code", "tr": "kod"},
                {"en": "data", "tr": "veri"},
                {"en": "file", "tr": "dosya"},
                {"en": "screen", "tr": "ekran"},
                {"en": "game", "tr": "oyun"}
            ]

        self.controller.is_rush_mode = True
        self.controller.custom_deck_mode = False
        self.controller.rush_time_left = 60
        self.controller.rush_score = 0
        self.controller.combo_count = 0
        self.controller.rush_word_pool = pool
        self.controller.show_screen("GameScreen")