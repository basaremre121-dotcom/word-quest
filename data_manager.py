# data_manager.py
import json
import os
import time
from config import DEFAULT_WORDS, MAX_LIVES, REGEN_TIME_SECONDS


class DataManager:
    LEVELS_FILE = "kelimeler.json"
    USERS_FILE = "users.json"

    @classmethod
    def load_levels(cls):
        if os.path.exists(cls.LEVELS_FILE):
            with open(cls.LEVELS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "0" not in data:
                    data["0"] = {"name": "Level 0: Benim Kelimelerim", "words": []}
                if "99" not in data:
                    data["99"] = {"name": "⚠️ Hatalı Kelimelerim (Tekrar Et)", "words": []}
                if "10" not in data:
                    data["10"] = {"name": "🏆 BÜYÜK TEKRAR (1-9 Bölümler)", "words": []}
                return data
        else:
            with open(cls.LEVELS_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_WORDS, f, ensure_ascii=False, indent=2)
            return DEFAULT_WORDS.copy()

    @classmethod
    def save_levels(cls, levels_data):
        if "0" not in levels_data:
            levels_data["0"] = {"name": "Level 0: Benim Kelimelerim", "words": []}
        if "99" not in levels_data:
            levels_data["99"] = {"name": "⚠️ Hatalı Kelimelerim (Tekrar Et)", "words": []}
        with open(cls.LEVELS_FILE, "w", encoding="utf-8") as f:
            json.dump(levels_data, f, ensure_ascii=False, indent=2)

    @classmethod
    def load_users(cls):
        if os.path.exists(cls.USERS_FILE):
            with open(cls.USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        else:
            with open(cls.USERS_FILE, "w", encoding="utf-8") as f:
                json.dump({}, f, ensure_ascii=False, indent=2)
            return {}

    @classmethod
    def save_users(cls, users_data, current_user=None, app_state=None):
        if current_user and app_state:
            users_data[current_user]["coins"] = app_state.coins
            users_data[current_user]["unlocked_level"] = app_state.unlocked_level
            users_data[current_user]["lives"] = app_state.lives
            users_data[current_user]["last_regen_time"] = app_state.last_regen_time
            users_data[current_user]["last_login_date"] = app_state.last_login_date
            users_data[current_user]["last_wheel_spin_date"] = app_state.last_wheel_spin_date

        with open(cls.USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users_data, f, ensure_ascii=False, indent=2)