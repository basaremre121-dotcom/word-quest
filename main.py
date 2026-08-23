# main.py
import customtkinter as ctk
import time
import random
import traceback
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
from screens.quest_screen import QuestScreen
from screens.achievement_screen import AchievementScreen

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class AnkiGameApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Anki Word Quest - RPG Edition")
        self.geometry("680x880")
        self.resizable(False, False)

        self.levels = DataManager.load_levels()
        self.users = DataManager.load_users()

        self.current_user = None
        self.unlocked_level = 1
        self.coins = 100
        self.lives = MAX_LIVES
        self.last_regen_time = time.time()
        self.last_login_date = ""
        self.last_wheel_spin_date = ""
        self.last_quest_date = ""

        self.combo_count = 0
        self.last_correct_time = 0
        self.consecutive_wrongs = 0

        self.boss_id = "1"
        self.boss_name = ""
        self.boss_max_hp = 100
        self.boss_current_hp = 100
        self.boss_reward = 50
        self.boss_word_pool = []
        self.is_rush_mode = False
        self.rush_time_left = 60
        self.rush_score = 0
        self.rush_word_pool = []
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
        try:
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
                "WheelScreen": WheelScreen,
                "QuestScreen": QuestScreen,
                "AchievementScreen": AchievementScreen
            }

            if screen_name in screens:
                self.current_screen = screens[screen_name](self.container, self)
                self.current_screen.pack(fill="both", expand=True)
            else:
                print(f"⚠️ Bilinmeyen ekran: {screen_name}")
        except Exception as e:
            print(f"❌ EKRAN YÜKLEME HATASI ({screen_name}):")
            traceback.print_exc()
            err_lbl = ctk.CTkLabel(self.container, text=f"⚠️ Ekran Hatası ({screen_name}):\n{str(e)}", font=("Arial", 14, "bold"), text_color="#ef4444")
            err_lbl.pack(expand=True)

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

    def check_daily_quests(self):
        if not self.current_user:
            return
        today_str = datetime.now().strftime("%Y-%m-%d")
        user_data = self.users.setdefault(self.current_user, {})

        if user_data.get("last_quest_date") != today_str or "daily_quests" not in user_data:
            user_data["last_quest_date"] = today_str
            user_data["daily_quests"] = {
                "q_correct": {"title": "Kelime Avcısı", "desc": "10 kelimeyi doğru bil", "target": 10, "current": 0, "reward": 30, "claimed": False},
                "q_boss": {"title": "Canavar Katili", "desc": "Herhangi 1 Boss mağlup et", "target": 1, "current": 0, "reward": 60, "claimed": False},
                "q_rush": {"title": "Hız Tutkunu", "desc": "Rush modunda 8 kelime bil", "target": 8, "current": 0, "reward": 40, "claimed": False},
                "q_deck": {"title": "Kelime Dağarcığı", "desc": "Destene 2 yeni kelime ekle", "target": 2, "current": 0, "reward": 35, "claimed": False}
            }
            self.sync_data()

    def init_achievements(self):
        if not self.current_user:
            return
        user_data = self.users.setdefault(self.current_user, {})
        if "achievements" not in user_data:
            user_data["achievements"] = {
                "ach_combo": {"title": "Combo Ustası", "desc": "Tek seferde x5 combo serisi yakala", "target": 5, "current": 0, "reward": 50, "icon": "🔥", "claimed": False},
                "ach_boss": {"title": "Zindan Fatihi", "desc": "Toplam 3 Boss mağlup et", "target": 3, "current": 0, "reward": 100, "icon": "⚔️", "claimed": False},
                "ach_deck": {"title": "Sözlük Kurdu", "desc": "Kendi destene toplam 10 kelime ekle", "target": 10, "current": 0, "reward": 75, "icon": "📚", "claimed": False},
                "ach_rush": {"title": "Hız Canavarı", "desc": "Rush modunda 100+ skora ulaş", "target": 100, "current": 0, "reward": 80, "icon": "⚡", "claimed": False},
                "ach_rich": {"title": "Hazine Avcısı", "desc": "Cüzdanında 500 Coin biriktir", "target": 500, "current": 0, "reward": 100, "icon": "🪙", "claimed": False}
            }
            self.sync_data()

    def track_quest(self, quest_id, amount=1):
        if not self.current_user:
            return
        self.check_daily_quests()
        quests = self.users.get(self.current_user, {}).get("daily_quests", {})
        if quest_id in quests and not quests[quest_id].get("claimed", False):
            quests[quest_id]["current"] = min(quests[quest_id]["target"], quests[quest_id]["current"] + amount)
            self.sync_data()

    def track_achievement(self, ach_id, value, mode="add"):
        if not self.current_user:
            return
        self.init_achievements()
        achs = self.users.get(self.current_user, {}).get("achievements", {})
        if ach_id in achs and not achs[ach_id].get("claimed", False):
            if mode == "add":
                achs[ach_id]["current"] = min(achs[ach_id]["target"], achs[ach_id]["current"] + value)
            elif mode == "max":
                achs[ach_id]["current"] = min(achs[ach_id]["target"], max(achs[ach_id]["current"], value))
            self.sync_data()

    def maybe_trigger_surprise(self, parent_screen):
        if self.word_index in (2, 5) and not self.is_rush_mode and not self.custom_deck_mode:
            bonus = random.randint(15, 35)
            self.coins += bonus
            self.sync_data()
            popup = ctk.CTkLabel(parent_screen, text=f"🎁 SÜRPRİZ KUTU! +{bonus} Coin", font=("Arial", 14, "bold"), text_color="#facc15", fg_color="#7c3aed", corner_radius=12)
            popup.place(relx=0.5, rely=0.08, anchor="n")
            self.after(2000, lambda: popup.destroy() if popup.winfo_exists() else None)

    def add_to_mistakes(self, word_obj):
        if not word_obj:
            return
        if "99" not in self.levels:
            self.levels["99"] = {"name": "⚠️ Hatalı Kelimelerim (Tekrar Et)", "words": []}
        mistake_list = self.levels["99"]["words"]
        for item in mistake_list:
            if item.get("en") == word_obj.get("en"):
                item["streak"] = 0
                return
        mistake_list.append({"en": word_obj.get("en"), "tr": word_obj.get("tr"), "streak": 0})
        DataManager.save_levels(self.levels)

    def process_correct_mistake_streak(self, word_obj):
        if not word_obj:
            return
        if str(self.current_level) == "99" and "99" in self.levels:
            mistake_list = self.levels["99"]["words"]
            for item in mistake_list:
                if item.get("en") == word_obj.get("en"):
                    item["streak"] = item.get("streak", 0) + 1
                    if item["streak"] >= 3:
                        mistake_list.remove(item)
                    break
            DataManager.save_levels(self.levels)


if __name__ == "__main__":
    app = AnkiGameApp()
    app.mainloop()