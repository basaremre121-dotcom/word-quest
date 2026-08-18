import customtkinter as ctk
from config import SHOP_ITEMS
from audio_engine import AudioEngine


class ShopScreen(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        top_bar = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=15)
        top_bar.pack(fill="x", padx=20, pady=12)

        back_btn = ctk.CTkButton(top_bar, text="🔙 Harita", font=("Arial", 14, "bold"), fg_color="#0284c7", hover_color="#0369a1", width=100, height=38, corner_radius=18, command=lambda: controller.show_screen("MapScreen"))
        back_btn.pack(side="left", padx=10, pady=8)

        coin_lbl = ctk.CTkLabel(top_bar, text=f"🪙 {self.controller.coins} Coin", font=("Arial", 15, "bold"), text_color="#facc15")
        coin_lbl.pack(side="left", padx=15)

        title_lbl = ctk.CTkLabel(top_bar, text="🛍️ Market & Mağaza", font=("Arial", 18, "bold"), text_color="#facc15")
        title_lbl.pack(side="right", padx=15, pady=8)

        shop_frame = ctk.CTkScrollableFrame(self, width=580, height=620, fg_color="#1e293b", corner_radius=15)
        shop_frame.pack(pady=10)

        user_data = self.controller.users.get(self.controller.current_user, {})
        user_inventory = user_data.setdefault("inventory", ["a1", "t1"])
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})

        for category_name, items in SHOP_ITEMS.items():
            cat_lbl = ctk.CTkLabel(shop_frame, text=category_name, font=("Arial", 16, "bold"), text_color="#38bdf8")
            cat_lbl.pack(anchor="w", padx=15, pady=(15, 5))

            for item in items:
                row = ctk.CTkFrame(shop_frame, fg_color="#0f172a", corner_radius=12)
                row.pack(fill="x", padx=10, pady=4)

                item_id = item["id"]
                item_type = item["type"]

                if item_type == "consumable":
                    count = consumables.get(item_id, 0)
                    item_text = f"{item['name']} (Sahip: {count}) — 🪙 {item['price']} C"
                    btn_text = "+1 Al"
                    btn_bg = "#10b981"
                else:
                    is_owned = item_id in user_inventory
                    item_text = f"{item['name']} — 🪙 {item['price']} C"
                    btn_text = "Kullan" if is_owned else "Satın Al"
                    btn_bg = "#0284c7" if is_owned else "#10b981"

                item_lbl = ctk.CTkLabel(row, text=item_text, font=("Arial", 13, "bold"))
                item_lbl.pack(side="left", padx=12, pady=8)

                action_btn = ctk.CTkButton(
                    row, text=btn_text, font=("Arial", 12, "bold"),
                    fg_color=btn_bg, width=85, height=32, corner_radius=16,
                    command=lambda it=item: self.buy_or_equip(it)
                )
                action_btn.pack(side="right", padx=10, pady=5)

    def buy_or_equip(self, item):
        user_data = self.controller.users[self.controller.current_user]
        inventory = user_data.setdefault("inventory", ["a1", "t1"])
        consumables = user_data.setdefault("consumables", {"p_fifty": 1, "p_freeze": 1, "p_feather": 1})

        if item["type"] == "consumable":
            if self.controller.coins >= item["price"]:
                self.controller.coins -= item["price"]
                consumables[item["id"]] = consumables.get(item["id"], 0) + 1
                self.controller.sync_data()
                AudioEngine.play_sound("win")
                self.controller.show_screen("ShopScreen")
            else:
                AudioEngine.play_sound("wrong")
        else:
            if item["id"] in inventory:
                if item["type"] == "avatar":
                    user_data["active_avatar"] = item["name"]
                elif item["type"] == "title":
                    user_data["active_title"] = item["name"]
                self.controller.sync_data()
                self.controller.show_screen("ShopScreen")
            else:
                if self.controller.coins >= item["price"]:
                    self.controller.coins -= item["price"]
                    inventory.append(item["id"])
                    if item["type"] == "avatar":
                        user_data["active_avatar"] = item["name"]
                    elif item["type"] == "title":
                        user_data["active_title"] = item["name"]

                    self.controller.sync_data()
                    AudioEngine.play_sound("win")
                    self.controller.show_screen("ShopScreen")
                else:
                    AudioEngine.play_sound("wrong")