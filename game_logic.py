# game_logic.py
import random


class GameLogic:
    @staticmethod
    def clean_str(s):
        return s.strip().lower().replace(" ", "").replace("ı", "i").replace("ğ", "g").replace("ü", "u").replace("ş", "s").replace("ö", "o").replace("ç", "c")

    @staticmethod
    def calculate_attack_damage(combo_count, is_golden=False):
        """Oyuncunun cevabına göre canavara vurduğu hasarı hesaplar"""
        base_dmg = 25
        combo_bonus = combo_count * 6
        total = base_dmg + combo_bonus
        if is_golden:
            total *= 2  # Altın kelimede Kritik Vuruş
        return total

    @staticmethod
    def get_smart_distractors(levels, correct_word, level_key, count=3):
        pool = []
        lvl_num = int(level_key) if str(level_key).isdigit() else 5

        same_level = levels.get(str(level_key), {}).get("words", [])
        pool.extend([w["tr"] for w in same_level if w["tr"] != correct_word["tr"]])

        lower_key = str(max(1, lvl_num - 1))
        if lower_key in levels:
            pool.extend([w["tr"] for w in levels[lower_key]["words"]])

        pool = list(set(pool))
        if len(pool) < count:
            all_tr = [w["tr"] for lvl in levels.values() for w in lvl.get("words", []) if w["tr"] != correct_word["tr"]]
            pool = list(set(pool + all_tr))

        return random.sample(pool, min(count, len(pool)))

    @staticmethod
    def is_golden_word():
        return random.random() < 0.15

    @staticmethod
    def is_boss_word(levels, current_level, word_index, is_rush, is_custom):
        if is_rush or is_custom:
            return False
        words = levels.get(str(current_level), {}).get("words", [])
        return len(words) > 0 and word_index == len(words) - 1

    @staticmethod
    def get_dynamic_hint_level(consecutive_wrongs):
        return 1 if consecutive_wrongs >= 2 else 0