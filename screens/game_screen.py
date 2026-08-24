# screens/game_screen.py
import customtkinter as ctk
import random
import time
from audio_engine import AudioEngine
from game_logic import GameLogic
from data_manager import DataManager


class GameScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        self.current_word = None
        self.options = []
        self.option_buttons = []
        self.timer_running = False

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=10)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Harita", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=90, height=36, corner_radius=18, command=self.exit_game)
        back_btn.pack(side="left", padx=10, pady=8)

        self.lives_lbl = ctk.CTkLabel(top_bar, text=f"{'❤️ ' * self.controller.lives}", font=("Arial", 14, "bold"), text_color="#ef4444")
        self.lives_lbl.pack(side="left", padx=10)

        self.combo_lbl = ctk.CTkLabel(top_bar, text="", font=("Arial", 14, "bold"), text_color="#f59e0b")
        self.combo_lbl.pack(side="left", padx=10)

        self.coin_lbl = ctk.CTkLabel(top_bar, text=f"🪙 {self.controller.coins}", font=("Arial", 14, "bold"), text_color="#facc15")
        self.coin_lbl.pack(side="right", padx=15, pady=8)

        if self.controller.is_rush_mode:
            self.rush_lbl = ctk.CTkLabel(self, text=f"⏱️ {self.controller.rush_time_left}s  |  Skor: {self.controller.rush_score}", font=("Arial", 18, "bold"), text_color="#f87171")
            self.rush_lbl.pack(pady=2)

        self.prog_bar = ctk.CTkProgressBar(self, width=540, height=10, progress_color="#10b981")
        self.prog_bar.pack(pady=4)

        # Kelime Kartı & Örnek Cümle Kutusu
        self.card = ctk.CTkFrame(self, width=540, height=120, fg_color="#1e293b", corner_radius=18)
        self.card.pack(pady=8)
        self.card.pack_propagate(False)

        self.word_lbl = ctk.CTkLabel(self.card, text="", font=("Arial", 28, "bold"), text_color="#38bdf8")
        self.word_lbl.pack(pady=(12, 2))

        self.sentence_lbl = ctk.CTkLabel(self.card, text="", font=("Arial", 12, "italic"), text_color="#94a3b8")
        self.sentence_lbl.pack(pady=(0, 10))

        tool_bar = ctk.CTkFrame(self, fg_color="transparent")
        tool_bar.pack(pady=2)

        self.tts_btn = ctk.CTkButton(tool_bar, text="🔊 Dinle", font=("Arial", 12, "bold"), fg_color="#3b82f6", hover_color="#2563eb", width=90, height=32, corner_radius=16, command=self.speak_current)
        self.tts_btn.grid(row=0, column=0, padx=5)

        self.voice_btn = ctk.CTkButton(tool_bar, text="🎙️ Konuş", font=("Arial", 12, "bold"), fg_color="#8b5cf6", hover_color="#7c3aed", width=90, height=32, corner_radius=16, command=self.voice_answer)
        self.voice_btn.grid(row=0, column=1, padx=5)

        user_data = self.controller.users.get(self.controller.current_user, {}) if self.controller.current_user else {}
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})

        p_50_count = consumables.get("p_fifty", 0)
        self.btn_5050 = ctk.CTkButton(tool_bar, text=f"📜 50/50 ({p_50_count})", font=("Arial", 12, "bold"), fg_color="#d97706" if p_50_count > 0 else "#475569", width=95, height=32, corner_radius=16, command=self.use_5050)
        self.btn_5050.grid(row=0, column=2, padx=5)

        if self.controller.is_rush_mode:
            p_time_count = consumables.get("p_freeze", 0)
            self.btn_time = ctk.CTkButton(tool_bar, text=f"❄️ +15s ({p_time_count})", font=("Arial", 12, "bold"), fg_color="#0284c7" if p_time_count > 0 else "#475569", width=95, height=32, corner_radius=16, command=self.use_time_potion)
            self.btn_time.grid(row=0, column=3, padx=5)

        # ==========================================
        # KLAVYEDEN YAZMA GİRİŞİ (ACTIVE RECALL)
        # ==========================================
        type_box = ctk.CTkFrame(self, fg_color="transparent")
        type_box.pack(pady=6)

        self.type_entry = ctk.CTkEntry(
            type_box,
            width=360,
            height=42,
            placeholder_text="✍️ Türkçe karşılığını yaz ve Enter'a bas...",
            font=("Arial", 14),
            justify="center",
            corner_radius=21
        )
        self.type_entry.pack(side="left", padx=6)
        self.type_entry.bind("<Return>", lambda event: self.check_typed_answer())

        submit_btn = ctk.CTkButton(
            type_box,
            text="Gönder ↵",
            font=("Arial", 13, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            width=90,
            height=42,
            corner_radius=21,
            command=self.check_typed_answer
        )
        submit_btn.pack(side="left", padx=4)

        # ÇOKTAN SEÇMELİ BUTONLAR
        self.opts_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.opts_frame.pack(pady=6)

        for i in range(4):
            r, c = divmod(i, 2)
            btn = ctk.CTkButton(
                self.opts_frame, text="", font=("Arial", 14, "bold"),
                width=260, height=48, corner_radius=14,
                fg_color="#334155", hover_color="#475569",
                command=lambda idx=i: self.check_answer(idx)
            )
            btn.grid(row=r, column=c, padx=8, pady=6)
            self.option_buttons.append(btn)

        self.status_lbl = ctk.CTkLabel(self, text="", font=("Arial", 13, "bold"))
        self.status_lbl.pack(pady=4)

        self.load_question()

        if self.controller.is_rush_mode:
            self.timer_running = True
            self.after(1000, self.run_rush_timer)

    def exit_game(self):
        self.timer_running = False
        self.controller.is_rush_mode = False
        self.controller.show_screen("MapScreen")

    def run_rush_timer(self):
        if not self.timer_running or not self.winfo_exists():
            return
        if self.controller.rush_time_left > 0:
            self.controller.rush_time_left -= 1
            if hasattr(self, 'rush_lbl') and self.rush_lbl.winfo_exists():
                self.rush_lbl.configure(text=f"⏱️ {self.controller.rush_time_left}s  |  Skor: {self.controller.rush_score}")
            self.after(1000, self.run_rush_timer)
        else:
            self.timer_running = False
            if hasattr(self, 'status_lbl') and self.status_lbl.winfo_exists():
                self.status_lbl.configure(text=f"⏰ SÜRE DOLDU! Toplam Skor: {self.controller.rush_score}", text_color="#f87171")
            for b in self.option_buttons:
                b.configure(state="disabled")
            self.type_entry.configure(state="disabled")
            self.after(2000, lambda: self.controller.show_screen("MapScreen"))

    def speak_current(self):
        if self.current_word and "en" in self.current_word:
            AudioEngine.speak(self.current_word["en"])

    def voice_answer(self):
        self.status_lbl.configure(text="🎙️ Dinleniyor... Türkçe karşılığını söyleyin.", text_color="#38bdf8")

        def _on_success(txt):
            txt = txt.strip().lower()
            self.status_lbl.configure(text=f"🎙️ Algılanan: '{txt}'", text_color="#facc15")
            self.type_entry.delete(0, 'end')
            self.type_entry.insert(0, txt)
            self.check_typed_answer()

        def _on_err(err_msg):
            self.status_lbl.configure(text=err_msg, text_color="#ef4444")

        AudioEngine.record_and_recognize(_on_success, _on_err)

    def use_5050(self):
        user_data = self.controller.users.get(self.controller.current_user, {})
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})
        if consumables.get("p_fifty", 0) <= 0:
            self.status_lbl.configure(text="⚠️ Envanterde 50/50 Parşömeni yok!", text_color="#facc15")
            return

        consumables["p_fifty"] -= 1
        self.controller.sync_data()
        self.btn_5050.configure(text=f"📜 50/50 ({consumables['p_fifty']})")

        wrong_indices = [i for i, b in enumerate(self.option_buttons) if b.cget("text").lower() != self.current_word["tr"].lower()]
        to_hide = random.sample(wrong_indices, min(2, len(wrong_indices)))
        for i in to_hide:
            self.option_buttons[i].configure(text="", state="disabled", fg_color="#1e293b")

    def use_time_potion(self):
        user_data = self.controller.users.get(self.controller.current_user, {})
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})
        if consumables.get("p_freeze", 0) <= 0:
            self.status_lbl.configure(text="⚠️ Envanterde Zaman İksiri yok!", text_color="#facc15")
            return

        consumables["p_freeze"] -= 1
        self.controller.rush_time_left += 15
        self.controller.sync_data()
        self.btn_time.configure(text=f"❄️ +15s ({consumables['p_freeze']})")
        self.status_lbl.configure(text="❄️ +15 Saniye Eklendi!", text_color="#38bdf8")

    def load_question(self):
        self.type_entry.delete(0, 'end')
        self.type_entry.focus()

        if self.controller.is_rush_mode:
            pool = getattr(self.controller, "rush_word_pool", [])
            if not pool:
                pool = [{"en": "system", "tr": "sistem"}, {"en": "game", "tr": "oyun"}]
            self.current_word = random.choice(pool)
            wrongs = [w["tr"] for w in pool if isinstance(w, dict) and "tr" in w and w["tr"] != self.current_word.get("tr")]
            self.options = GameLogic.generate_options(self.current_word.get("tr", "cevap"), wrongs)
            self.prog_bar.set(1.0)
        else:
            words = getattr(self.controller, "active_level_words", [])
            if not words or self.controller.word_index >= len(words):
                self.level_completed()
                return

            self.current_word = words[self.controller.word_index]
            wrongs = [w["tr"] for w in words if isinstance(w, dict) and "tr" in w and w["tr"] != self.current_word.get("tr")]
            self.options = GameLogic.generate_options(self.current_word.get("tr", "cevap"), wrongs)
            self.prog_bar.set((self.controller.word_index + 1) / len(words))

        # Kelime & Cümle Bağlamı Gösterimi
        en_word = self.current_word.get("en", "")
        self.word_lbl.configure(text=en_word.capitalize())

        sentence = self.current_word.get("sentence", f"Örnek: How do we use '{en_word}' in real life?")
        self.sentence_lbl.configure(text=sentence)

        for i, btn in enumerate(self.option_buttons):
            btn.configure(text=self.options[i].capitalize(), fg_color="#334155", state="normal")

        self.status_lbl.configure(text="")
        self.tts_btn.configure(state="normal")
        self.voice_btn.configure(state="normal")

    def check_typed_answer(self):
        user_input = self.type_entry.get().strip().lower()
        if not user_input or not self.current_word:
            return

        correct = self.current_word.get("tr", "").strip().lower()
        if user_input == correct:
            self.on_answer_result(True)
        else:
            self.on_answer_result(False)

    def check_answer(self, idx):
        selected = self.options[idx].strip().lower()
        correct = self.current_word.get("tr", "").strip().lower()
        self.on_answer_result(selected == correct, matched_idx=idx)

    def on_answer_result(self, is_correct, matched_idx=None):
        for b in self.option_buttons:
            b.configure(state="disabled")

        correct = self.current_word.get("tr", "").strip().lower()

        if is_correct:
            if matched_idx is not None:
                self.option_buttons[matched_idx].configure(fg_color="#10b981")
            self.controller.combo_count += 1
            AudioEngine.play_sound("combo" if self.controller.combo_count >= 3 else "correct")

            self.controller.track_quest("q_correct", 1)
            self.controller.track_achievement("ach_combo", self.controller.combo_count, mode="max")

            if self.controller.is_rush_mode:
                self.controller.track_quest("q_rush", 1)
                self.controller.rush_score += 10 * self.controller.combo_count
                self.controller.track_achievement("ach_rush", self.controller.rush_score, mode="max")
                if hasattr(self, 'rush_lbl') and self.rush_lbl.winfo_exists():
                    self.rush_lbl.configure(text=f"⏱️ {self.controller.rush_time_left}s  |  Skor: {self.controller.rush_score}")
            else:
                self.controller.process_correct_mistake_streak(self.current_word)
                self.controller.maybe_trigger_surprise(self)

            self.combo_lbl.configure(text=f"🔥 x{self.controller.combo_count}" if self.controller.combo_count > 1 else "")
            self.status_lbl.configure(text="✅ Doğru!", text_color="#4ade80")
            self.after(800, self.next_step)
        else:
            if matched_idx is not None:
                self.option_buttons[matched_idx].configure(fg_color="#ef4444")
            for b in self.option_buttons:
                if b.cget("text").strip().lower() == correct:
                    b.configure(fg_color="#10b981")

            self.controller.combo_count = 0
            self.combo_lbl.configure(text="")
            AudioEngine.play_sound("wrong")
            self.status_lbl.configure(text=f"❌ Yanlış! Doğru cevap: '{correct.capitalize()}'", text_color="#ef4444")

            if not self.controller.is_rush_mode:
                self.controller.add_to_mistakes(self.current_word)
                self.handle_life_lost()

            self.after(1400, self.next_step)

    def handle_life_lost(self):
        user_data = self.controller.users.get(self.controller.current_user, {})
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})

        if consumables.get("p_feather", 0) > 0 and self.controller.lives == 1:
            consumables["p_feather"] -= 1
            self.controller.sync_data()
            self.status_lbl.configure(text="🪶 Anka Tüyü Canını Kurtardı!", text_color="#f59e0b")
            return

        self.controller.lives = max(0, self.controller.lives - 1)
        self.controller.last_regen_time = time.time()
        self.controller.sync_data()
        self.lives_lbl.configure(text=f"{'❤️ ' * self.controller.lives}")

        if self.controller.lives <= 0:
            self.status_lbl.configure(text="💀 Canların bitti! Haritaya dönüyorsun.", text_color="#ef4444")
            self.after(1500, lambda: self.controller.show_screen("MapScreen"))

    def next_step(self):
        if self.controller.lives <= 0 and not self.controller.is_rush_mode:
            return
        if not self.controller.is_rush_mode:
            self.controller.word_index += 1
        self.load_question()

    def level_completed(self):
        AudioEngine.play_sound("win")
        lvl_num = int(self.controller.current_level) if self.controller.current_level.isdigit() else 0

        if lvl_num == self.controller.unlocked_level and lvl_num < 10:
            self.controller.unlocked_level += 1
            self.controller.coins += 40
            self.controller.sync_data()
            self.status_lbl.configure(text="🎉 SEVİYE TAMAMLANDI! Yeni Seviye Açıldı! (+40 Coin)", text_color="#facc15")
        else:
            self.controller.coins += 20
            self.controller.sync_data()
            self.status_lbl.configure(text="🎉 TEBRİKLER! (+20 Coin)", text_color="#facc15")

        self.after(2000, lambda: self.controller.show_screen("MapScreen"))