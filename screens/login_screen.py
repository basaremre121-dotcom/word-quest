# screens/login_screen.py
import customtkinter as ctk
from data_manager import DataManager
from config import MAX_LIVES


class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        title_lbl = ctk.CTkLabel(self, text="⚡ ANKI WORD QUEST", font=("Arial", 32, "bold"), text_color="#38bdf8")
        title_lbl.pack(pady=(60, 20))

        self.user_entry = ctk.CTkEntry(self, width=320, height=45, placeholder_text="Kullanıcı Adı", font=("Arial", 15), justify="center", corner_radius=20)
        self.user_entry.pack(pady=10)
        self.user_entry.bind("<Return>", lambda event: self.pass_entry.focus())

        self.pass_entry = ctk.CTkEntry(self, width=320, height=45, placeholder_text="Şifre", show="*", font=("Arial", 15), justify="center", corner_radius=20)
        self.pass_entry.pack(pady=10)
        self.pass_entry.bind("<Return>", lambda event: self.login_user())

        self.auth_status = ctk.CTkLabel(self, text="", font=("Arial", 14, "bold"))
        self.auth_status.pack(pady=10)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=15)

        login_btn = ctk.CTkButton(btn_frame, text="🔑 Giriş Yap (Enter)", font=("Arial", 15, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=150, height=45, corner_radius=22, command=self.login_user)
        login_btn.grid(row=0, column=0, padx=10)

        register_btn = ctk.CTkButton(btn_frame, text="📝 Kayıt Ol", font=("Arial", 15, "bold"), fg_color="#10b981", hover_color="#059669", width=140, height=45, corner_radius=22, command=self.register_user)
        register_btn.grid(row=0, column=1, padx=10)

        self.user_entry.focus()

    def login_user(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if username in self.controller.users and self.controller.users[username].get("password") == password:
            self.controller.current_user = username
            data = self.controller.users[username]
            self.controller.unlocked_level = data.get("unlocked_level", 1)
            self.controller.coins = data.get("coins", 100)
            self.controller.lives = data.get("lives", MAX_LIVES)
            self.controller.last_regen_time = data.get("last_regen_time", 0)
            self.controller.last_login_date = data.get("last_login_date", "")
            self.controller.last_wheel_spin_date = data.get("last_wheel_spin_date", "")

            # Eksik alan varsa doldur
            data.setdefault("inventory", ["a1", "t1"])
            data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})
            data.setdefault("daily_quests", {})

            self.controller.update_energy_system()
            self.controller.check_daily_bonus()
            self.controller.check_daily_quests()
            self.controller.show_screen("MapScreen")
        else:
            self.auth_status.configure(text="❌ Hatalı kullanıcı adı veya şifre!", text_color="#ef4444")

    def register_user(self):
        username = self.user_entry.get().strip()
        password = self.pass_entry.get().strip()

        if not username or not password:
            self.auth_status.configure(text="⚠️ Alanlar boş bırakılamaz!", text_color="#facc15")
            return

        if username in self.controller.users:
            self.auth_status.configure(text="⚠️ Bu kullanıcı adı zaten alınmış!", text_color="#facc15")
        else:
            self.controller.users[username] = {
                "password": password,
                "unlocked_level": 1,
                "coins": 100,
                "lives": MAX_LIVES,
                "last_regen_time": 0,
                "last_login_date": "",
                "last_wheel_spin_date": "",
                "inventory": ["a1", "t1"],
                "consumables": {"p_fifty": 1, "p_freeze": 1, "p_feather": 1},
                "active_avatar": "🧙‍♂️ Wizard",
                "active_title": "Novice Learner",
                "daily_quests": {}
            }
            DataManager.save_users(self.controller.users)
            self.auth_status.configure(text="✅ Kayıt başarılı! Giriş Yapabilirsiniz.", text_color="#4ade80")