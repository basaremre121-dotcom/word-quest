# game_logic.py
import random


class GameLogic:
    FALLBACK_OPTIONS = ["kitap", "araba", "elma", "masa", "bilgisayar", "kapı", "kalem", "su", "ev", "yol", "kod", "zaman", "ses"]

    @staticmethod
    def generate_options(correct_tr, wrong_pool):
        correct_clean = str(correct_tr).strip().lower()
        unique_wrongs = list({str(w).strip().lower() for w in wrong_pool if str(w).strip().lower() != correct_clean})

        for fb in GameLogic.FALLBACK_OPTIONS:
            if len(unique_wrongs) >= 3:
                break
            if fb != correct_clean and fb not in unique_wrongs:
                unique_wrongs.append(fb)

        selected_wrongs = random.sample(unique_wrongs, min(3, len(unique_wrongs)))
        while len(selected_wrongs) < 3:
            selected_wrongs.append("seçenek")

        options = selected_wrongs + [correct_clean]
        random.shuffle(options)
        return options