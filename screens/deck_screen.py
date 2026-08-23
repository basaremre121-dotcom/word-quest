# screens/deck_screen.py
import customtkinter as ctk
import re
from data_manager import DataManager
from audio_engine import AudioEngine


class MyDeckScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Harita", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("MapScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        add_btn = ctk.CTkButton(top_bar, text="➕ Yeni Ekle", font=("Arial", 13, "bold"), fg_color="#10b981", hover_color="#059669", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("AddWordScreen"))
        add_btn.pack(side="left", padx=10)

        title_lbl = ctk.CTkLabel(top_bar, text="📚 Benim Destem", font=("Arial", 18, "bold"), text_color="#38bdf8")
        title_lbl.pack(side="right", padx=15, pady=8)

        if "0" not in self.controller.levels:
            self.controller.levels["0"] = {"name": "Level 0: Benim Kelimelerim", "words": []}

        custom_words = self.controller.levels["0"]["words"]
        total_w = len(custom_words)
        learned_w = sum(1 for w in custom_words if w.get("learned", False))
        progress_ratio = (learned_w / total_w) if total_w > 0 else 0.0

        progress_frame = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=12)
        progress_frame.pack(fill="x", padx=20, pady=5)

        prog_lbl = ctk.CTkLabel(progress_frame, text=f"📊 Öğrenme İlerlemesi: %{int(progress_ratio * 100)} ({learned_w}/{total_w})", font=("Arial", 13, "bold"), text_color="#10b981")
        prog_lbl.pack(pady=(8, 2))

        prog_bar = ctk.CTkProgressBar(progress_frame, width=540, height=12, progress_color="#10b981")
        prog_bar.set(progress_ratio)
        prog_bar.pack(pady=(2, 8))

        deck_frame = ctk.CTkScrollableFrame(self, width=580, height=520, fg_color="#1e293b", corner_radius=15)
        deck_frame.pack(pady=10)

        if not custom_words:
            empty_lbl = ctk.CTkLabel(deck_frame, text="Destende henüz kelime yok!\n'➕ Yeni Ekle' butonundan tekli veya toplu kelime ekleyebilirsin.", font=("Arial", 14), text_color="#94a3b8")
            empty_lbl.pack(pady=80)
        else:
            for idx, item in enumerate(custom_words):
                is_learned = item.get("learned", False)
                item_frame = ctk.CTkFrame(deck_frame, fg_color="#0f172a", corner_radius=10)
                item_frame.pack(fill="x", padx=10, pady=5)

                w_text = f"🇬🇧 {item['en'].capitalize()} ➔ 🇹🇷 {item['tr'].capitalize()}"
                if is_learned:
                    w_text += "  ✅"

                w_lbl = ctk.CTkLabel(item_frame, text=w_text, font=("Arial", 14, "bold"), text_color="#10b981" if is_learned else "#a7f3d0")
                w_lbl.pack(side="left", padx=15, pady=10)

                btn_sub = ctk.CTkFrame(item_frame, fg_color="transparent")
                btn_sub.pack(side="right", padx=10)

                learn_btn = ctk.CTkButton(btn_sub, text="Unut" if is_learned else "Öğrendim", width=75, height=28, corner_radius=14, fg_color="#64748b" if is_learned else "#10b981", command=lambda i=idx: self.toggle_learn(i))
                learn_btn.grid(row=0, column=0, padx=3)

                del_btn = ctk.CTkButton(btn_sub, text="🗑️", width=35, height=28, corner_radius=14, fg_color="#ef4444", hover_color="#dc2626", command=lambda i=idx: self.delete_word(i))
                del_btn.grid(row=0, column=1, padx=3)

    def toggle_learn(self, idx):
        self.controller.levels["0"]["words"][idx]["learned"] = not self.controller.levels["0"]["words"][idx].get("learned", False)
        DataManager.save_levels(self.controller.levels)
        self.controller.show_screen("MyDeckScreen")

    def delete_word(self, idx):
        del self.controller.levels["0"]["words"][idx]
        DataManager.save_levels(self.controller.levels)
        self.controller.show_screen("MyDeckScreen")


class AddWordScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Destem", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("MyDeckScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        title_lbl = ctk.CTkLabel(top_bar, text="➕ Kelime Ekle", font=("Arial", 18, "bold"), text_color="#10b981")
        title_lbl.pack(side="right", padx=15, pady=8)

        self.tabview = ctk.CTkTabview(self, width=600, height=580, corner_radius=18)
        self.tabview.pack(pady=10)

        self.tab_bulk = self.tabview.add("📋 Toplu Ekle (Çoklu)")
        self.tab_single = self.tabview.add("✏️ Tek Tek Ekle")

        # Toplu Ekleme
        info_bulk = ctk.CTkLabel(
            self.tab_bulk,
            text="Her satıra bir kelime gelecek şekilde yapıştırın:\nFormat: İngilizce - Türkçe (veya ':' / ',' / '=')",
            font=("Arial", 13),
            text_color="#94a3b8",
            justify="center"
        )
        info_bulk.pack(pady=(10, 5))

        self.bulk_textbox = ctk.CTkTextbox(self.tab_bulk, width=540, height=320, font=("Consolas", 14), corner_radius=12)
        self.bulk_textbox.pack(pady=10)
        self.bulk_textbox.insert("1.0", "# Örnek girişler:\napple - elma\nbicycle : bisiklet\nrun, kosmak\nlaptop = dizustu bilgisayar\n")

        self.bulk_status = ctk.CTkLabel(self.tab_bulk, text="", font=("Arial", 14, "bold"))
        self.bulk_status.pack(pady=5)

        bulk_save_btn = ctk.CTkButton(
            self.tab_bulk,
            text="🚀 Tüm Kelimeleri İçe Aktar",
            font=("Arial", 15, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            height=45,
            corner_radius=22,
            command=self.save_bulk_words
        )
        bulk_save_btn.pack(pady=10)

        # Tek Tek Ekleme
        self.en_entry = ctk.CTkEntry(self.tab_single, width=340, height=45, placeholder_text="İngilizce Kelime (Örn: Apple)", font=("Arial", 15), justify="center", corner_radius=20)
        self.en_entry.pack(pady=(40, 15))
        self.en_entry.bind("<Return>", lambda event: self.tr_entry.focus())

        self.tr_entry = ctk.CTkEntry(self.tab_single, width=340, height=45, placeholder_text="Türkçe Karşılığı (Örn: Elma)", font=("Arial", 15), justify="center", corner_radius=20)
        self.tr_entry.pack(pady=15)
        self.tr_entry.bind("<Return>", lambda event: self.save_single_word())

        self.single_status = ctk.CTkLabel(self.tab_single, text="", font=("Arial", 14, "bold"))
        self.single_status.pack(pady=15)

        single_save_btn = ctk.CTkButton(
            self.tab_single,
            text="💾 Kaydet (Enter)",
            font=("Arial", 15, "bold"),
            fg_color="#10b981",
            hover_color="#059669",
            height=45,
            corner_radius=22,
            command=self.save_single_word
        )
        single_save_btn.pack(pady=15)

    def save_bulk_words(self):
        raw_text = self.bulk_textbox.get("1.0", "end").strip()
        if not raw_text:
            self.bulk_status.configure(text="⚠️ Metin kutusu boş!", text_color="#facc15")
            return

        lines = raw_text.split("\n")
        added_count = 0

        if "0" not in self.controller.levels:
            self.controller.levels["0"] = {"name": "Level 0: Benim Kelimelerim", "words": []}

        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            parts = re.split(r"[-:,=/\t]", line, maxsplit=1)
            if len(parts) == 2:
                en_part = parts[0].strip().lower()
                tr_part = parts[1].strip().lower()

                if en_part and tr_part:
                    exists = any(w["en"] == en_part for w in self.controller.levels["0"]["words"])
                    if not exists:
                        self.controller.levels["0"]["words"].append({"en": en_part, "tr": tr_part, "learned": False})
                        added_count += 1

        if added_count > 0:
            DataManager.save_levels(self.controller.levels)
            self.controller.track_quest("q_deck", added_count)
            self.controller.track_achievement("ach_deck", added_count, mode="add")
            AudioEngine.play_sound("win")
            self.bulk_status.configure(text=f"✅ Başarılı! Toplam {added_count} yeni kelime destene eklendi.", text_color="#4ade80")
            self.bulk_textbox.delete("1.0", "end")
        else:
            self.bulk_status.configure(text="⚠️ Geçerli formatta yeni kelime bulunamadı veya kelimeler zaten mevcut.", text_color="#facc15")

    def save_single_word(self):
        en_w = self.en_entry.get().strip().lower()
        tr_w = self.tr_entry.get().strip().lower()

        if not en_w or not tr_w:
            self.single_status.configure(text="⚠️ İki alanı da doldurmalısın!", text_color="#facc15")
            return

        if "0" not in self.controller.levels:
            self.controller.levels["0"] = {"name": "Level 0: Benim Kelimelerim", "words": []}

        self.controller.levels["0"]["words"].append({"en": en_w, "tr": tr_w, "learned": False})
        DataManager.save_levels(self.controller.levels)
        self.controller.track_quest("q_deck", 1)
        self.controller.track_achievement("ach_deck", 1, mode="add")

        self.en_entry.delete(0, 'end')
        self.tr_entry.delete(0, 'end')
        self.en_entry.focus()
        AudioEngine.play_sound("win")
        self.single_status.configure(text=f"✅ '{en_w.capitalize()}' başarıyla eklendi!", text_color="#4ade80")