import customtkinter as ctk
import random
import time
from audio_engine import AudioEngine
from game_logic import GameLogic
from config import MAX_LIVES


class GameScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.option_buttons = []

        user_data = self.controller.users.get(self.controller.current_user, {})
        self.consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})

        if self.controller.is_rush_mode:
            self.current_word = random.choice(self.controller.rush_word_pool)
            self.golden_active = False
        else:
            words = self.controller.levels.get(str(self.controller.current_level), {}).get("words", [])
            if not words:
                self.controller.show_screen("MapScreen")
                return
            self.current_word = words[self.controller.word_index]
            self.golden_active = GameLogic.is_golden_word()

        AudioEngine.speak(self.current_word["en"])

        top_frame = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_frame.pack(fill="x", padx=20, pady=10)

        back_cmd = (lambda: controller.show_screen("MyDeckScreen")) if self.controller.custom_deck_mode else (lambda: controller.show_screen("MapScreen"))
        back_btn = ctk.CTkButton(top_frame, text="🔙 Menü", width=60, corner_radius=15, command=back_cmd)
        back_btn.pack(side="left", padx=10, pady=8)

        if self.controller.is_rush_mode:
            self.rush_timer_lbl = ctk.CTkLabel(top_frame, text=f"⏱️ {self.controller.rush_time_left}s", font=("Arial", 16, "bold"), text_color="#ef4444")
            self.rush_timer_lbl.pack(side="left", padx=15)
            self.update_rush_timer()
        else:
            self.lives_label = ctk.CTkLabel(top_frame, text=f"{'❤️ ' * self.controller.lives}", font=("Arial", 16))
            self.lives_label.pack(side="left", padx=10)

        self.combo_lbl = ctk.CTkLabel(top_frame, text=f"🔥 Combo: x{self.controller.combo_count}", font=("Arial", 15, "bold"), text_color="#f97316")
        self.combo_lbl.pack(side="left", padx=15)

        self.coin_label = ctk.CTkLabel(top_frame, text=f"🪙 {self.controller.coins}", font=("Arial", 16, "bold"), text_color="#facc15")
        self.coin_label.pack(side="right", padx=15)

        # Kelime Kartı
        card_color = "#854d0e" if self.golden_active else "#1e293b"
        card_border = "#facc15" if self.golden_active else "#38bdf8"

        card_frame = ctk.CTkFrame(self, width=540, height=190, corner_radius=22, fg_color=card_color, border_width=2, border_color=card_border)
        card_frame.pack(pady=6)
        card_frame.pack_propagate(False)

        if self.golden_active:
            golden_lbl = ctk.CTkLabel(card_frame, text="✨ ALTIN KELİME! x3 COIN", font=("Arial", 12, "bold"), text_color="#fef08a")
            golden_lbl.place(relx=0.5, rely=0.12, anchor="center")

        card_label = ctk.CTkLabel(card_frame, text=self.current_word["en"].capitalize(), font=("Arial", 36, "bold"), text_color="#38bdf8")
        card_label.place(relx=0.5, rely=0.40, anchor="center")

        if GameLogic.get_dynamic_hint_level(self.controller.consecutive_wrongs) == 1:
            first_letter = self.current_word["tr"][0].upper()
            hint_lbl = ctk.CTkLabel(card_frame, text=f"💡 İpucu: '{first_letter}...' ile başlıyor", font=("Arial", 12, "bold"), text_color="#4ade80")
            hint_lbl.place(relx=0.5, rely=0.64, anchor="center")

        listen_btn = ctk.CTkButton(card_frame, text="🔊 Dinle", width=80, height=28, font=("Arial", 12, "bold"), fg_color="#334155", hover_color="#475569", corner_radius=14, command=lambda: AudioEngine.speak(self.current_word["en"]))
        listen_btn.place(relx=0.5, rely=0.84, anchor="center")

        # Şıklar
        options_frame = ctk.CTkFrame(self, fg_color="transparent")
        options_frame.pack(pady=6)

        self.correct_tr = self.current_word["tr"]
        distractors = GameLogic.get_smart_distractors(self.controller.levels, self.current_word, str(self.controller.current_level), count=3)
        options = distractors + [self.correct_tr]
        random.shuffle(options)

        for i, opt in enumerate(options):
            r, c = i // 2, i % 2
            btn = ctk.CTkButton(options_frame, text=opt.capitalize(), font=("Arial", 15, "bold"), width=240, height=45, corner_radius=16, fg_color="#334155", hover_color="#0284c7", command=lambda choice=opt: self.check_answer(choice))
            btn.grid(row=r, column=c, padx=8, pady=5)
            self.option_buttons.append((opt, btn))

        # Joker / İksir Hızlı Erişim Barı
        items_frame = ctk.CTkFrame(self, fg_color="transparent")
        items_frame.pack(pady=4)

        fifty_cnt = self.consumables.get("p_fifty", 0)
        self.btn_fifty = ctk.CTkButton(items_frame, text=f"📜 50/50 ({fifty_cnt})", font=("Arial", 12, "bold"), fg_color="#8b5cf6", hover_color="#7c3aed", width=110, height=32, corner_radius=16, command=self.use_fifty_fifty)
        self.btn_fifty.grid(row=0, column=0, padx=4)

        if self.controller.is_rush_mode:
            freeze_cnt = self.consumables.get("p_freeze", 0)
            self.btn_freeze = ctk.CTkButton(items_frame, text=f"❄️ +15s ({freeze_cnt})", font=("Arial", 12, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=110, height=32, corner_radius=16, command=self.use_time_freeze)
            self.btn_freeze.grid(row=0, column=1, padx=4)
        else:
            feather_cnt = self.consumables.get("p_feather", 0)
            self.btn_feather = ctk.CTkButton(items_frame, text=f"🪶 +1 Can ({feather_cnt})", font=("Arial", 12, "bold"), fg_color="#ef4444", hover_color="#dc2626", width=110, height=32, corner_radius=16, command=self.use_feather)
            self.btn_feather.grid(row=0, column=1, padx=4)

        # Yazma ve Mikrofon Girişi
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(pady=4)

        self.entry = ctk.CTkEntry(input_frame, width=280, height=42, placeholder_text="Veya buraya yazıp Enter'la...", font=("Arial", 15), justify="center", corner_radius=20)
        self.entry.grid(row=0, column=0, padx=5)
        self.entry.bind("<Return>", lambda event: self.check_answer(self.entry.get()))

        mic_btn = ctk.CTkButton(input_frame, text="🎙️", width=42, height=42, font=("Arial", 16), fg_color="#ec4899", hover_color="#db2777", corner_radius=21, command=self.listen_voice)
        mic_btn.grid(row=0, column=1, padx=5)
        self.entry.focus()

        self.status_label = ctk.CTkLabel(self, text="", font=("Arial", 14, "bold"))
        self.status_label.pack(pady=2)

    def use_fifty_fifty(self):
        if self.consumables.get("p_fifty", 0) > 0:
            wrong_buttons = [b for opt, b in self.option_buttons if opt != self.correct_tr and b.cget("state") != "disabled"]
            if len(wrong_buttons) >= 2:
                to_disable = random.sample(wrong_buttons, 2)
                for b in to_disable:
                    b.configure(state="disabled", fg_color="#1e293b", text="❌")

                self.consumables["p_fifty"] -= 1
                self.btn_fifty.configure(text=f"📜 50/50 ({self.consumables['p_fifty']})")
                self.controller.sync_data()
                AudioEngine.play_sound("slash")
        else:
            self.status_label.configure(text="⚠️ 50/50 Parşömenin kalmadı! Marketten alabilirsin.", text_color="#facc15")

    def use_feather(self):
        if self.consumables.get("p_feather", 0) > 0:
            if self.controller.lives < MAX_LIVES:
                self.controller.lives += 1
                self.consumables["p_feather"] -= 1
                self.lives_label.configure(text=f"{'❤️ ' * self.controller.lives}")
                self.btn_feather.configure(text=f"🪶 +1 Can ({self.consumables['p_feather']})")
                self.controller.sync_data()
                AudioEngine.play_sound("win")
            else:
                self.status_label.configure(text="❤️ Canın zaten maksimumda!", text_color="#facc15")
        else:
            self.status_label.configure(text="⚠️ Anka Tüyün kalmadı!", text_color="#facc15")

    def use_time_freeze(self):
        if self.consumables.get("p_freeze", 0) > 0:
            self.controller.rush_time_left += 15
            self.consumables["p_freeze"] -= 1
            if hasattr(self, "rush_timer_lbl"):
                self.rush_timer_lbl.configure(text=f"⏱️ {self.controller.rush_time_left}s")
            self.btn_freeze.configure(text=f"❄️ +15s ({self.consumables['p_freeze']})")
            self.controller.sync_data()
            AudioEngine.play_sound("win")
        else:
            self.status_label.configure(text="⚠️ Zaman İksirin kalmadı!", text_color="#facc15")

    def listen_voice(self):
        self.status_label.configure(text="🎙️ Dinleniyor...", text_color="#ec4899")
        self.update()

        def on_success(recognized_text):
            self.after(0, lambda: self.check_answer(recognized_text))

        def on_error(err_msg):
            self.after(0, lambda: self.status_label.configure(text=err_msg, text_color="#ef4444"))

        AudioEngine.record_and_recognize(on_success, on_error)

    def check_answer(self, user_input):
        is_correct = GameLogic.clean_str(user_input) == GameLogic.clean_str(self.current_word["tr"])

        if is_correct:
            self.controller.consecutive_wrongs = 0
            now = time.time()
            if now - self.controller.last_correct_time < 5.0:
                self.controller.combo_count += 1
                AudioEngine.play_sound("combo")
            else:
                self.controller.combo_count = 1
                AudioEngine.play_sound("correct")

            self.controller.last_correct_time = now
            earned = 15 + (self.controller.combo_count * 5)
            if self.golden_active:
                earned *= 3

            self.controller.coins += earned
            if self.controller.is_rush_mode:
                self.controller.rush_score += 1

            self.controller.process_correct_mistake_streak(self.current_word)
            self.controller.sync_data()

            self.status_label.configure(text=f"✅ DOĞRU! (+{earned} C) 🔥x{self.controller.combo_count}", text_color="#4ade80")

            if self.controller.is_rush_mode:
                self.after(250, lambda: self.controller.show_screen("GameScreen"))
            else:
                self.controller.maybe_trigger_surprise(self)
                self.controller.word_index += 1
                words = self.controller.levels.get(str(self.controller.current_level), {}).get("words", [])

                if self.controller.word_index >= len(words):
                    if str(self.controller.current_level).isdigit() and int(self.controller.current_level) == self.controller.unlocked_level:
                        self.controller.unlocked_level += 1
                    self.controller.sync_data()
                    self.after(500, lambda: self.controller.show_screen("MapScreen"))
                else:
                    self.after(300, lambda: self.controller.show_screen("GameScreen"))
        else:
            self.controller.combo_count = 0
            self.controller.consecutive_wrongs += 1

            if not self.controller.is_rush_mode:
                self.controller.lives -= 1
                self.controller.coins = max(0, self.controller.coins - 5)
                self.controller.add_to_mistakes(self.current_word)
                if self.controller.lives == MAX_LIVES - 1:
                    self.controller.last_regen_time = time.time()

            self.controller.sync_data()

            if not self.controller.is_rush_mode and self.controller.lives <= 0:
                self.status_label.configure(text="💀 CANIN BİTTİ!", text_color="#ef4444")
                self.after(1500, lambda: self.controller.show_screen("MapScreen"))
            else:
                self.status_label.configure(text="❌ YANLIŞ!", text_color="#f87171")
                self.after(600, lambda: self.controller.show_screen("GameScreen"))

    def update_rush_timer(self):
        if getattr(self.controller, "is_rush_mode", False) and hasattr(self, "rush_timer_lbl") and self.winfo_exists():
            if self.controller.rush_time_left > 0:
                self.controller.rush_time_left -= 1
                self.rush_timer_lbl.configure(text=f"⏱️ {self.controller.rush_time_left}s")
                self.after(1000, self.update_rush_timer)
            else:
                AudioEngine.play_sound("win")
                earned_coins = self.controller.rush_score * 10
                self.controller.coins += earned_coins
                self.controller.sync_data()
                self.controller.show_screen("MapScreen")