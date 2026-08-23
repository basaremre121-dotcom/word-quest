# screens/achievement_screen.py
import customtkinter as ctk
from audio_engine import AudioEngine


class AchievementScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        self.controller.init_achievements()

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Harita", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("MapScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        coin_lbl = ctk.CTkLabel(top_bar, text=f"🪙 {self.controller.coins} Coin", font=("Arial", 14, "bold"), text_color="#facc15")
        coin_lbl.pack(side="left", padx=15)

        title_lbl = ctk.CTkLabel(top_bar, text="🏆 BAŞARIMLAR", font=("Arial", 18, "bold"), text_color="#facc15")
        title_lbl.pack(side="right", padx=15, pady=8)

        desc_lbl = ctk.CTkLabel(self, text="Özel hedefleri tamamla, kalıcı unvan rozetleri ve devasa ödüller kazan!", font=("Arial", 13), text_color="#94a3b8")
        desc_lbl.pack(pady=5)

        ach_scroll = ctk.CTkScrollableFrame(self, width=580, height=600, fg_color="#1e293b", corner_radius=18)
        ach_scroll.pack(pady=10)

        user_data = self.controller.users.get(self.controller.current_user, {})
        achievements = user_data.get("achievements", {})

        for a_id, a_info in achievements.items():
            current = a_info.get("current", 0)
            target = a_info.get("target", 1)
            claimed = a_info.get("claimed", False)
            reward = a_info.get("reward", 50)
            title = a_info.get("title", "Başarım")
            desc = a_info.get("desc", "")
            icon = a_info.get("icon", "🏆")

            is_completed = current >= target
            progress_ratio = min(1.0, current / target)

            card = ctk.CTkFrame(ach_scroll, fg_color="#0f172a", corner_radius=15, border_width=1, border_color="#facc15" if is_completed else "#334155")
            card.pack(fill="x", padx=10, pady=8)

            info_box = ctk.CTkFrame(card, fg_color="transparent")
            info_box.pack(side="left", padx=15, pady=12, fill="x", expand=True)

            name_lbl = ctk.CTkLabel(info_box, text=f"{icon} {title}", font=("Arial", 15, "bold"), text_color="#facc15" if is_completed else "#38bdf8")
            name_lbl.pack(anchor="w")

            desc_lbl = ctk.CTkLabel(info_box, text=desc, font=("Arial", 12), text_color="#94a3b8")
            desc_lbl.pack(anchor="w", pady=(2, 6))

            prog_bar = ctk.CTkProgressBar(info_box, width=300, height=10, progress_color="#facc15")
            prog_bar.set(progress_ratio)
            prog_bar.pack(anchor="w")

            stat_lbl = ctk.CTkLabel(info_box, text=f"İlerleme: {current}/{target}  |  🪙 Ödül: +{reward} Coin", font=("Arial", 11, "bold"), text_color="#38bdf8")
            stat_lbl.pack(anchor="w", pady=(4, 0))

            btn_box = ctk.CTkFrame(card, fg_color="transparent")
            btn_box.pack(side="right", padx=15)

            if claimed:
                status_lbl = ctk.CTkLabel(btn_box, text="✅ Tamamlandı", font=("Arial", 12, "bold"), text_color="#64748b")
                status_lbl.pack()
            elif is_completed:
                claim_btn = ctk.CTkButton(btn_box, text="🎁 Ödülü Al", font=("Arial", 13, "bold"), fg_color="#f59e0b", hover_color="#d97706", width=95, height=36, corner_radius=18, command=lambda aid=a_id, r=reward: self.claim_achievement(aid, r))
                claim_btn.pack()
            else:
                pending_lbl = ctk.CTkLabel(btn_box, text=f"%{int(progress_ratio * 100)}", font=("Arial", 14, "bold"), text_color="#94a3b8")
                pending_lbl.pack()

    def claim_achievement(self, ach_id, reward):
        user_data = self.controller.users[self.controller.current_user]
        user_data["achievements"][ach_id]["claimed"] = True
        self.controller.coins += reward
        self.controller.sync_data()
        AudioEngine.play_sound("win")
        self.controller.show_screen("AchievementScreen")