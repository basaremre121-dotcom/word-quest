# main.py
import customtkinter as ctk
import time
import random
from datetime import datetime

from config import MAX_LIVES, REGEN_TIME_SECONDS
from data_manager import DataManager
from audio_engine import AudioEngine

from screens.login_screen import LoginScreen
from screens.map_screen import MapScreen
from screens.game_screen import GameScreen
from screens.boss_screen import BossSelectScreen, BossBattleScreen
from screens.shop_screen import ShopScreen
from screens.deck_screen import MyDeckScreen, AddWordScreen
from screens.wheel_screen import WheelScreen

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class AnkiGameApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Anki Word Quest - Modular Architecture")
        self.geometry("680x880")
        self.resizable(False, False)

        # Veri Yükleme
        self.levels = DataManager.load_levels()
        self.users = DataManager.load_users()

        # Genel Oyun Durumu
        self.current_user = None
        self.unlocked_level = 1
        self.coins = 100
        self.lives = MAX_LIVES
        self.last_regen_time = time.time()
        self.last_login_date = ""
        self.last_wheel_spin_date = ""

        self.combo_count = 0
        self.last_correct_time = 0
        self.consecutive_wrongs = 0

        # Boss & Rush
        self.boss_id = "1"
        self.boss_name = ""
        self.boss_max_hp = 100
        self.boss_current_hp = 100
        self.boss_reward = 50
        self.boss_word_pool = []
        self.is_rush_mode = False
        self.rush_time_left = 60
        self.rush_score = 0
        self.custom_deck_mode = False
        self.current_level = "1"
        self.word_index = 0

        self.active_map_lives_lbl = None
        self.current_screen = None

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.show_screen("LoginScreen")
        self.start_live_timer()

    def show_screen(self, screen_name):
        if self.current_screen:
            self.current_screen.destroy()

        screens = {
            "LoginScreen": LoginScreen,
            "MapScreen": MapScreen,
            "GameScreen": GameScreen,
            "BossSelectScreen": BossSelectScreen,
            "BossBattleScreen": BossBattleScreen,
            "ShopScreen": ShopScreen,
            "MyDeckScreen": MyDeckScreen,
            "AddWordScreen": AddWordScreen,
            "WheelScreen": WheelScreen
        }

        if screen_name in screens:
            self.current_screen = screens[screen_name](self.container, self)
            self.current_screen.pack(fill="both", expand=True)

    def sync_data(self):
        DataManager.save_users(self.users, self.current_user, self)

    def update_energy_system(self):
        if self.lives < MAX_LIVES:
            now = time.time()
            elapsed = now - self.last_regen_time
            gained_lives = int(elapsed // REGEN_TIME_SECONDS)
            if gained_lives > 0:
                self.lives = min(MAX_LIVES, self.lives + gained_lives)
                self.last_regen_time = now if self.lives == MAX_LIVES else self.last_regen_time + (gained_lives * REGEN_TIME_SECONDS)
                self.sync_data()

    def get_time_until_next_life(self):
        if self.lives >= MAX_LIVES:
            return "Canlar Tam!"
        now = time.time()
        elapsed = now - self.last_regen_time
        remaining = REGEN_TIME_SECONDS - (elapsed % REGEN_TIME_SECONDS)
        mins, secs = divmod(int(remaining), 60)
        return f"+1 ❤️ {mins:02d}:{secs:02d}"

    def start_live_timer(self):
        if self.current_user:
            self.update_energy_system()
            if self.active_map_lives_lbl and self.active_map_lives_lbl.winfo_exists():
                self.active_map_lives_lbl.configure(text=f"{'❤️ ' * self.lives}\n({self.get_time_until_next_life()})")
        self.after(1000, self.start_live_timer)

    def check_daily_bonus(self):
        today_str = datetime.now().strftime("%Y-%m-%d")
        if self.last_login_date != today_str:
            self.coins += 50
            self.last_login_date = today_str
            self.sync_data()
            AudioEngine.play_sound("win")

    def maybe_trigger_surprise(self, parent_screen):
        if self.word_index in (2, 5) and not self.is_rush_mode and not self.custom_deck_mode:
            bonus = random.randint(15, 35)
            self.coins += bonus
            self.sync_data()
            popup = ctk.CTkLabel(parent_screen, text=f"🎁 SÜRPRİZ KUTU! +{bonus} Coin", font=("Arial", 14, "bold"), text_color="#facc15", fg_color="#7c3aed", corner_radius=12)
            popup.place(relx=0.5, rely=0.08, anchor="n")
            self.after(2000, popup.destroy)

    def add_to_mistakes(self, word_obj):
        if "99" not in self.levels:
            self.levels["99"] = {"name": "⚠️ Hatalı Kelimelerim (Tekrar Et)", "words": []}
        mistake_list = self.levels["99"]["words"]
        for item in mistake_list:
            if item["en"] == word_obj["en"]:
                item["streak"] = 0
                return
        mistake_list.append({"en": word_obj["en"], "tr": word_obj["tr"], "streak": 0})
        DataManager.save_levels(self.levels)

    def process_correct_mistake_streak(self, word_obj):
        if str(self.current_level) == "99" and "99" in self.levels:
            mistake_list = self.levels["99"]["words"]
            for item in mistake_list:
                if item["en"] == word_obj["en"]:
                    item["streak"] = item.get("streak", 0) + 1
                    if item["streak"] >= 3:
                        mistake_list.remove(item)
                    break
            DataManager.save_levels(self.levels)


if __name__ == "__main__":
    app = AnkiGameApp()
    app.mainloop()