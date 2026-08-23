# screens/map_screen.py
import customtkinter as ctk


class MapScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.controller.update_energy_system()
        self.controller.init_achievements()

        # Zenginlik başarımı kontrolü
        self.controller.track_achievement("ach_rich", self.controller.coins, mode="max")

        user_data = self.controller.users.get(self.controller.current_user, {})
        avatar = user_data.get("active_avatar", "🧙‍♂️ Wizard")
        title = user_data.get("active_title", "Novice Learner")

        # ==========================================
        # 1. ÜST BİLGİ KARTI (PROFİL - CAN - COIN)
        # ==========================================
        header_card = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=16, border_width=1, border_color="#1e293b")
        header_card.pack(fill="x", padx=20, pady=(12, 6))

        # Profil Alanı (Sol)
        profile_box = ctk.CTkFrame(header_card, fg_color="transparent")
        profile_box.pack(side="left", padx=15, pady=8)

        user_lbl = ctk.CTkLabel(profile_box, text=f"{avatar} {self.controller.current_user}", font=("Arial", 14, "bold"), text_color="#38bdf8")
        user_lbl.pack(anchor="w")

        title_lbl = ctk.CTkLabel(profile_box, text=f"🏅 {title}", font=("Arial", 11, "bold"), text_color="#94a3b8")
        title_lbl.pack(anchor="w")

        # Can & Bakiye Rozetleri (Sağ)
        stats_box = ctk.CTkFrame(header_card, fg_color="transparent")
        stats_box.pack(side="right", padx=15, pady=8)

        self.map_lives_lbl = ctk.CTkLabel(
            stats_box,
            text=f"{'❤️ ' * self.controller.lives} ({self.controller.get_time_until_next_life()})",
            font=("Arial", 12, "bold"),
            text_color="#ef4444"
        )
        self.map_lives_lbl.pack(anchor="e")
        self.controller.active_map_lives_lbl = self.map_lives_lbl

        coin_badge = ctk.CTkLabel(stats_box, text=f"🪙 {self.controller.coins} Coin", font=("Arial", 14, "bold"), text_color="#facc15")
        coin_badge.pack(anchor="e")

        # ==========================================
        # 2. DÜZENLİ EYLEM & ETKİNLİK MENÜSÜ (2x4 GRID)
        # ==========================================
        hub_frame = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=16)
        hub_frame.pack(fill="x", padx=20, pady=6)

        nav_buttons = [
            # 1. Satır: Savaş & Meydan Okuma
            {"text": "👹 Boss Arenası", "color": "#dc2626", "hover": "#b91c1c", "cmd": lambda: controller.show_screen("BossSelectScreen"), "row": 0, "col": 0},
            {"text": "⚡ 60s Rush", "color": "#ef4444", "hover": "#dc2626", "cmd": self.start_rush_mode, "row": 0, "col": 1},
            {"text": "📜 Günlük Görev", "color": "#eab308", "hover": "#ca8a04", "cmd": lambda: controller.show_screen("QuestScreen"), "row": 0, "col": 2},
            {"text": "🏆 Başarımlar", "color": "#f59e0b", "hover": "#d97706", "cmd": lambda: controller.show_screen("AchievementScreen"), "row": 0, "col": 3},
            
            # 2. Satır: Yönetim & Mağaza
            {"text": "📚 Kelime Destem", "color": "#0284c7", "hover": "#0369a1", "cmd": lambda: controller.show_screen("MyDeckScreen"), "row": 1, "col": 0},
            {"text": "➕ Kelime Ekle", "color": "#10b981", "hover": "#059669", "cmd": lambda: controller.show_screen("AddWordScreen"), "row": 1, "col": 1},
            {"text": "🛍️ Market", "color": "#06b6d4", "hover": "#0891b2", "cmd": lambda: controller.show_screen("ShopScreen"), "row": 1, "col": 2},
            {"text": "🎡 Şans Çarkı", "color": "#8b5cf6", "hover": "#7c3aed", "cmd": lambda: controller.show_screen("WheelScreen"), "row": 1, "col": 3}
        ]

        for b in nav_buttons:
            btn = ctk.CTkButton(
                hub_frame,
                text=b["text"],
                font=("Arial", 12, "bold"),
                fg_color=b["color"],
                hover_color=b["hover"],
                width=140,
                height=38,
                corner_radius=12,
                command=b["cmd"]
            )
            btn.grid(row=b["row"], column=b["col"], padx=5, pady=6, sticky="nsew")

        for col in range(4):
            hub_frame.grid_columnconfigure(col, weight=1)

        # ==========================================
        # 3. SEVİYE HARİTASI (SCROLLABLE MAP)
        # ==========================================
        map_title = ctk.CTkLabel(self, text="🗺️ MACERA HARİTASI", font=("Arial", 13, "bold"), text_color="#64748b")
        map_title.pack(pady=(4, 2))

        map_frame = ctk.CTkScrollableFrame(self, width=600, height=470, fg_color="#1e293b", corner_radius=18)
        map_frame.pack(pady=4)

        # Özel Seviyeler (Level 0 & 99)
        special_keys = ["0", "99"]
        for sp_key in special_keys:
            if sp_key in self.controller.levels:
                lvl_name = self.controller.levels[sp_key].get("name", "Özel Seviye")
                word_cnt = len(self.controller.levels[sp_key].get("words", []))
                btn_color = "#10b981" if sp_key == "0" else "#f59e0b"

                bubble_btn = ctk.CTkButton(
                    map_frame,
                    text=f"{lvl_name} ({word_cnt} Kelime)",
                    font=("Arial", 14, "bold"),
                    width=460,
                    height=52,
                    corner_radius=26,
                    fg_color=btn_color,
                    command=lambda k=sp_key: self.start_level(k)
                )
                bubble_btn.pack(pady=5)

        # Standart Seviyeler (1 - 10)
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
                btn_text = f"✅ Level {lvl_num} (Tamamlandı) ➔ {lvl_name}"
            elif is_current:
                btn_color = "#a855f7" if lvl_num == 10 else "#0284c7"
                btn_text = f"🔴 Level {lvl_num} (Şu Anki) ➔ {lvl_name}"
            else:
                btn_color = "#334155"
                btn_text = f"🔒 Level {lvl_num} (Kilitli)"

            bubble_btn = ctk.CTkButton(
                map_frame,
                text=btn_text,
                font=("Arial", 14, "bold"),
                width=460,
                height=56,
                corner_radius=28,
                fg_color=btn_color,
                hover_color="#059669" if is_completed else ("#0369a1" if is_unlocked else "#334155"),
                state="normal" if is_unlocked else "disabled",
                command=lambda k=lvl_key: self.start_level(k)
            )
            bubble_btn.pack(pady=6)

        # ==========================================
        # 4. ALT ÇIKIŞ BARI
        # ==========================================
        logout_btn = ctk.CTkButton(
            self,
            text="🚪 Çıkış Yap",
            font=("Arial", 12, "bold"),
            fg_color="#334155",
            hover_color="#475569",
            width=120,
            height=32,
            corner_radius=16,
            command=lambda: controller.show_screen("LoginScreen")
        )
        logout_btn.pack(pady=(6, 10))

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
            pool = [{"en": "code", "tr": "kod"}, {"en": "data", "tr": "veri"}, {"en": "game", "tr": "oyun"}]

        self.controller.is_rush_mode = True
        self.controller.custom_deck_mode = False
        self.controller.rush_time_left = 60
        self.controller.rush_score = 0
        self.controller.combo_count = 0
        self.controller.rush_word_pool = pool
        self.controller.show_screen("GameScreen")