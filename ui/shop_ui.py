import pygame
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_neon_rect, load_image_transparent
from core.sound_manager import SoundManager

class ShopUI:
    def __init__(self):
        self.font = load_inter_font(14)
        self.font_bold = load_inter_font(16)
        self.font_title = load_inter_font(22)
        self.font_desc = load_inter_font(12)
        self.active = False
        self.message = ""
        self.message_timer = 0.0
        
        # Extended panel size to host shop + backpack side-by-side beautifully
        self.panel_w = 1120
        self.panel_h = 580
        self.selected_index = None
        self.selected_backpack_slot = None  # Track selected item in the shop-backpack panel

        # Preload weapon and armor icons
        self.item_images = {}
        import os
        asset_dir = "assets/Trang_bi"
        image_mapping = {
            "titan_armor": "download (5).png",
            "dark_dreadblade": "download (1).png",
            "royal_helmet": "download (4).png",
            "glock_pistol": "images (1).png",
            "heat_armor": "images (4).png",
            "wave_sword": "download (3).png",
            "metal_weapon": "images (2).png",
            "tidal_dagger": "download (2).png",
            "steel_shuriken": "download.png",
            "crude_weapon": "images (3).png",
            "ultimate_weapon": "images.png",
            "submachine_gun": "download (6).png"
        }
        for item_id, filename in image_mapping.items():
            path = os.path.join(asset_dir, filename)
            if os.path.exists(path):
                try:
                    self.item_images[item_id] = load_image_transparent(path, size=(40, 40))
                except Exception as e:
                    print(f"Error preloading {filename} for Shop UI: {e}")

        # Sorted from highest price to lowest price
        self.items = [
            {
                "id": "titan_armor",
                "name": "Siêu Giáp Titan",
                "desc": "Kháng 80% mọi sát thương. Nội tại: Hồi +2 HP/s",
                "price": 400,
                "type": "armor"
            },
            {
                "id": "dark_dreadblade",
                "name": "Ma Kiếm Hắc Ám",
                "desc": "+180 Sát thương. Nội tại: Hút +10 HP mỗi đòn",
                "price": 300,
                "type": "weapon"
            },
            {
                "id": "submachine_gun",
                "name": "Súng Tiểu Liên SMG",
                "desc": "+90 Sát thương. Tầm xa, đạn bắn liên tục cực nhanh (0.1s)",
                "price": 280,
                "type": "weapon"
            },
            {
                "id": "royal_helmet",
                "name": "Mũ Giáp Hoàng Gia",
                "desc": "Kháng 50% mọi sát thương (Dát vàng rực rỡ)",
                "price": 260,
                "type": "armor"
            },
            {
                "id": "glock_pistol",
                "name": "Súng Lục Glock",
                "desc": "+100 Sát thương. Nội tại: Tầm đánh +50px, laser",
                "price": 220,
                "type": "weapon"
            },
            {
                "id": "heat_armor",
                "name": "Giáp Chống Nóng",
                "desc": "Bảo vệ cơ thể khỏi nóng bức Sa mạc",
                "price": 150,
                "type": "armor"
            },
            {
                "id": "wave_sword",
                "name": "Bích Hải Kiếm",
                "desc": "+60 Sát thương. Nội tại: +80 tốc chạy, x2 stamina",
                "price": 150,
                "type": "weapon"
            },
            {
                "id": "metal_weapon",
                "name": "Kiếm Thép",
                "desc": "+50 Sát thương. Kiếm sắc bén do Thợ rèn đúc",
                "price": 120,
                "type": "weapon"
            },
            {
                "id": "tidal_dagger",
                "name": "Đoản Đao Lam Bảo",
                "desc": "+35 Sát thương. Đánh cực nhanh, 20% chí mạng",
                "price": 90,
                "type": "weapon"
            },
            {
                "id": "steel_shuriken",
                "name": "Phi Tiêu Thép",
                "desc": "+18 Sát thương. Làm chậm quái 50% trong 3s, phi tiêu bay",
                "price": 40,
                "type": "weapon"
            },
            {
                "id": "food",
                "name": "Thịt Súp Hồi HP",
                "desc": "+10 HP và tăng mạnh +35 điểm no",
                "price": 40,
                "type": "consumable"
            },
            {
                "id": "water",
                "name": "Nước Lạnh Giải Khát",
                "desc": "+45 điểm khát, giữ cơ thể luôn tỉnh táo",
                "price": 30,
                "type": "consumable"
            }
        ]

    def open(self):
        self.active = True
        self.message = "Chào mừng bạn đến với Cửa Hàng Vũ Khí & Giáp!"
        self.message_timer = 3.0
        self.selected_backpack_slot = None

    def close(self):
        self.active = False
        self.selected_index = None
        self.selected_backpack_slot = None
        self.message = ""
        self.message_timer = 0.0

    def update(self, events, player):
        if not self.active:
            return

        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                # Check clicks inside shop item listing
                self.check_item_click(mouse_pos, player)
                
                # Check clicks inside backpack grid
                self.check_backpack_click(mouse_pos, player)
                
                # Check clicks inside backpack action buttons
                self.check_backpack_actions(mouse_pos, player)

        if self.message_timer > 0.0:
            self.message_timer -= 1 / FPS
            if self.message_timer <= 0.0:
                self.message = ""
                self.message_timer = 0.0

    def draw(self, surface, player):
        if not self.active:
            return

        w, h = surface.get_size()
        px = (w - self.panel_w) // 2
        py = (h - self.panel_h) // 2

        # Main shop frame background
        panel_rect = pygame.Rect(px, py, self.panel_w, self.panel_h)
        draw_neon_rect(surface, panel_rect, (10, 12, 22), (0, 255, 200), border_width=3, corner_radius=12)

        # Header Title
        title = self.font_title.render("CỬA HÀNG VŨ KHÍ & PHỤ KIỆN LỚN", True, (0, 255, 200))
        surface.blit(title, (px + 24, py + 20))

        # Gold indicator
        gold_text = f"Tài sản: {player.gold} vàng"
        gold_surf = self.font_bold.render(gold_text, True, (255, 215, 0))
        surface.blit(gold_surf, (px + 744 - gold_surf.get_width(), py + 24))

        # 2-Column Grid Layout for Shop Items
        item_w = 348
        item_h = 68
        
        for index, item in enumerate(self.items):
            col = index % 2
            row = index // 2
            ix = px + 24 + col * (item_w + 24)
            iy = py + 64 + row * (item_h + 10)
            
            item_rect = pygame.Rect(ix, iy, item_w, item_h)
            
            # Draw item box background
            pygame.draw.rect(surface, (18, 22, 32), item_rect, border_radius=8)
            
            # Highlighting and border
            border_col = (0, 180, 255) if item["type"] == "weapon" else (100, 180, 120)
            if self.selected_index == index:
                draw_neon_rect(surface, item_rect, (24, 30, 48), (0, 255, 200), border_width=2, corner_radius=8)
            else:
                pygame.draw.rect(surface, border_col, item_rect, 1, border_radius=8)

            # Draw modern box for icon
            icon_box = pygame.Rect(ix + 10, iy + 10, 48, 48)
            pygame.draw.rect(surface, (12, 14, 22), icon_box, border_radius=6)
            pygame.draw.rect(surface, (45, 50, 70), icon_box, 1, border_radius=6)
            
            # Render item icon inside the box
            self.draw_item_icon(surface, ix + 34, iy + 34, item["id"])

            # Draw name (shifted to the right)
            name_col = (0, 255, 200) if item["type"] == "weapon" else C_WHITE
            name_surf = self.font_bold.render(item["name"], True, name_col)
            surface.blit(name_surf, (ix + 68, iy + 8))

            # Draw description (small & wrapped, shifted to the right)
            desc_surf = self.font_desc.render(item["desc"], True, (170, 185, 200))
            surface.blit(desc_surf, (ix + 68, iy + 28))

            # Draw price (shifted to the right)
            price_surf = self.font_bold.render(f"Giá: {item['price']} vàng", True, (255, 215, 0))
            surface.blit(price_surf, (ix + 68, iy + 46))

            # Draw Buy Button
            buy_rect = pygame.Rect(ix + item_w - 76, iy + 15, 64, 38)
            can_afford = player.gold >= item["price"]
            btn_col = (0, 200, 100) if can_afford else (70, 75, 85)
            pygame.draw.rect(surface, btn_col, buy_rect, border_radius=6)
            
            btn_txt = self.font_bold.render("Mua", True, C_WHITE)
            surface.blit(btn_txt, btn_txt.get_rect(center=buy_rect.center))

        # -------------------------------------------------------------
        # RIGHT PANEL: BACKPACK (BA LÔ CỦA BẠN)
        # -------------------------------------------------------------
        # Draw backpack box
        bp_rect = pygame.Rect(px + 776, py + 64, 320, 480)
        draw_neon_rect(surface, bp_rect, (14, 16, 26), (255, 215, 0), border_width=2, corner_radius=10)

        # Backpack header title
        bp_title = self.font_bold.render("BA LÔ CỦA BẠN", True, (255, 215, 0))
        surface.blit(bp_title, (px + 792, py + 80))

        # Backpack slot inventory occupancy
        occupancy_text = f"{len(player.inventory)}/{player.max_slots}"
        occ_surf = self.font.render(occupancy_text, True, (160, 170, 185))
        surface.blit(occ_surf, (px + 1080 - occ_surf.get_width(), py + 80))

        # Draw grid (4 cols x 5 rows)
        grid_start_x = px + 776 + (320 - 232) // 2 # Centered
        grid_start_y = py + 115
        
        for r in range(5):
            for c in range(4):
                slot_idx = r * 4 + c
                slot_x = grid_start_x + c * (52 + 8)
                slot_y = grid_start_y + r * (52 + 8)
                slot_rect = pygame.Rect(slot_x, slot_y, 52, 52)
                
                # Highlight selection
                if self.selected_backpack_slot == slot_idx:
                    draw_neon_rect(surface, slot_rect, (20, 35, 30), (0, 255, 200), border_width=2, corner_radius=6)
                else:
                    pygame.draw.rect(surface, (25, 28, 38), slot_rect, border_radius=6)
                    pygame.draw.rect(surface, (50, 55, 75), slot_rect, 1, border_radius=6)

                # Draw item if valid
                if slot_idx < len(player.inventory):
                    item = player.inventory[slot_idx]
                    self.draw_item_icon(surface, slot_x + 26, slot_y + 26, item["id"])
                    
                    # Draw quantity count
                    cnt_surf = self.font.render(str(item["count"]), True, C_WHITE)
                    surface.blit(cnt_surf, (slot_x + 52 - cnt_surf.get_width() - 4, slot_y + 52 - cnt_surf.get_height() - 2))
                    
                    # Draw Equip flag "E"
                    is_equipped = False
                    if item["type"] == "weapon" and player.equipped_weapon == item["id"]:
                        is_equipped = True
                    elif item["type"] == "armor" and player.equipped_armor == item["id"]:
                        is_equipped = True
                        
                    if is_equipped:
                        eq_surf = self.font.render("E", True, (0, 255, 100))
                        surface.blit(eq_surf, (slot_x + 4, slot_y + 2))

        # Selected backpack item detail panel
        detail_rect = pygame.Rect(px + 786, py + 418, 300, 115)
        pygame.draw.rect(surface, (18, 20, 30), detail_rect, border_radius=8)
        pygame.draw.rect(surface, (45, 50, 70), detail_rect, 1, border_radius=8)

        if self.selected_backpack_slot is None or self.selected_backpack_slot >= len(player.inventory):
            no_sel = self.font.render("Chọn vật phẩm để sử dụng/trang bị", True, (130, 140, 155))
            surface.blit(no_sel, no_sel.get_rect(center=detail_rect.center))
        else:
            item = player.inventory[self.selected_backpack_slot]
            
            # Title
            name_surf = self.font_bold.render(item["name"], True, (255, 215, 0))
            surface.blit(name_surf, (px + 796, py + 426))
            
            # Subtitle
            type_str = "Trang bị" if item["type"] in ["weapon", "armor"] else "Tiêu dùng"
            type_surf = self.font_desc.render(f"Phân loại: {type_str}", True, (150, 160, 175))
            surface.blit(type_surf, (px + 796, py + 448))

            # Action button setup
            act_label = "SỬ DỤNG"
            if item["type"] in ["weapon", "armor"]:
                act_label = "TRANG BỊ"

            # Use/Equip Button
            use_btn_rect = pygame.Rect(px + 796, py + 488, 134, 30)
            pygame.draw.rect(surface, (0, 180, 255), use_btn_rect, border_radius=4)
            use_txt = self.font_bold.render(act_label, True, C_WHITE)
            surface.blit(use_txt, use_txt.get_rect(center=use_btn_rect.center))

            # Discard Button
            drop_btn_rect = pygame.Rect(px + 796 + 146, py + 488, 134, 30)
            pygame.draw.rect(surface, (230, 50, 50), drop_btn_rect, border_radius=4)
            drop_txt = self.font_bold.render("BỎ", True, C_WHITE)
            surface.blit(drop_txt, drop_txt.get_rect(center=drop_btn_rect.center))

        # Bottom UI controls
        help_text = self.font.render("Nhấn phím [B] hoặc ESC để thoát cửa hàng", True, (150, 160, 175))
        surface.blit(help_text, (px + 24, py + self.panel_h - 26))

        # Toast / info message
        if self.message:
            msg_surf = self.font_bold.render(self.message, True, (255, 200, 80))
            msg_rect = msg_surf.get_rect(center=(w // 2, py + self.panel_h - 24))
            surface.blit(msg_surf, msg_rect)

    def check_item_click(self, mouse_pos, player):
        px = (pygame.display.get_surface().get_width() - self.panel_w) // 2
        py = (pygame.display.get_surface().get_height() - self.panel_h) // 2
        item_w = 348
        item_h = 68
        
        for index, item in enumerate(self.items):
            col = index % 2
            row = index // 2
            ix = px + 24 + col * (item_w + 24)
            iy = py + 64 + row * (item_h + 10)
            item_rect = pygame.Rect(ix, iy, item_w, item_h)
            
            if item_rect.collidepoint(mouse_pos):
                self.selected_index = index
                SoundManager.get_instance().play_sfx("click")
                self.attempt_purchase(player, item)
                return

    def check_backpack_click(self, mouse_pos, player):
        px = (pygame.display.get_surface().get_width() - self.panel_w) // 2
        py = (pygame.display.get_surface().get_height() - self.panel_h) // 2
        
        grid_start_x = px + 776 + (320 - 232) // 2
        grid_start_y = py + 115
        
        for r in range(5):
            for c in range(4):
                slot_x = grid_start_x + c * (52 + 8)
                slot_y = grid_start_y + r * (52 + 8)
                slot_rect = pygame.Rect(slot_x, slot_y, 52, 52)
                
                if slot_rect.collidepoint(mouse_pos):
                    slot_idx = r * 4 + c
                    if slot_idx < len(player.inventory):
                        self.selected_backpack_slot = slot_idx
                        SoundManager.get_instance().play_sfx("click")
                    else:
                        self.selected_backpack_slot = None
                    return

    def check_backpack_actions(self, mouse_pos, player):
        if self.selected_backpack_slot is None or self.selected_backpack_slot >= len(player.inventory):
            return
            
        px = (pygame.display.get_surface().get_width() - self.panel_w) // 2
        py = (pygame.display.get_surface().get_height() - self.panel_h) // 2
        
        item = player.inventory[self.selected_backpack_slot]
        
        # Use button
        use_btn_rect = pygame.Rect(px + 796, py + 488, 134, 30)
        if use_btn_rect.collidepoint(mouse_pos):
            SoundManager.get_instance().play_sfx("click")
            self.execute_item_action(item, player)
            if self.selected_backpack_slot >= len(player.inventory):
                self.selected_backpack_slot = None
            return
            
        # Discard button
        drop_btn_rect = pygame.Rect(px + 796 + 146, py + 488, 134, 30)
        if drop_btn_rect.collidepoint(mouse_pos):
            SoundManager.get_instance().play_sfx("click")
            player.remove_item(item["id"], 1)
            if self.selected_backpack_slot >= len(player.inventory):
                self.selected_backpack_slot = None
            return

    def execute_item_action(self, item, player):
        if item["id"] == "food":
            player.hunger = min(player.max_hunger, player.hunger + 35)
            player.health = min(player.max_health, player.health + 10)
            player.remove_item("food", 1)
            self.message = "Đã ăn Thịt Súp Hồi HP!"
            self.message_timer = 2.0
        elif item["id"] == "water":
            player.thirst = min(player.max_thirst, player.thirst + 45)
            player.remove_item("water", 1)
            self.message = "Đã uống Nước Lạnh Giải Khát!"
            self.message_timer = 2.0
        elif item["id"] == "herb":
            player.health = min(player.max_health, player.health + 15)
            player.remove_item("herb", 1)
            self.message = "Đã dùng Thảo Dược Hồi HP!"
            self.message_timer = 2.0
        elif item["type"] == "weapon":
            player.equipped_weapon = item["id"]
            self.message = f"Đã trang bị {item['name']}!"
            self.message_timer = 2.0
        elif item["type"] == "armor":
            player.equipped_armor = item["id"]
            self.message = f"Đã trang bị {item['name']}!"
            self.message_timer = 2.0

    def attempt_purchase(self, player, item):
        if player.gold < item["price"]:
            self.message = "Không đủ vàng để mua vật phẩm này!"
            self.message_timer = 2.5
            return

        # Add to player inventory
        added = player.add_item(item["id"], item["name"], 1, item["type"])
        if not added:
            self.message = "Ba lô của bạn đã đầy!"
            self.message_timer = 2.5
            return

        # Deduct gold
        player.gold -= item["price"]
        self.message = f"Mua thành công: {item['name']}!"
        self.message_timer = 2.5
        SoundManager.get_instance().play_sfx("coin")

        # Quality of Life auto-equip weapons or armors
        if item["type"] == "weapon":
            player.equipped_weapon = item["id"]
            self.message += " (Đã tự động trang bị)"
        elif item["type"] == "armor":
            player.equipped_armor = item["id"]
            self.message += " (Đã tự động trang bị)"

    def draw_item_icon(self, surface, cx, cy, item_id):
        if item_id in self.item_images:
            img = self.item_images[item_id]
            surface.blit(img, img.get_rect(center=(cx, cy)))
            return
        if item_id == "wood":
            pygame.draw.rect(surface, (120, 80, 40), (cx - 12, cy - 6, 24, 12), border_radius=3)
        elif item_id == "stone":
            points = [(cx - 8, cy + 6), (cx - 3, cy - 8), (cx + 8, cy - 6), (cx + 6, cy + 8)]
            pygame.draw.polygon(surface, (140, 140, 150), points)
        elif item_id == "food":
            pygame.draw.circle(surface, (230, 50, 50), (int(cx), int(cy + 2)), 9)
            pygame.draw.line(surface, (50, 150, 50), (cx, cy - 6), (cx + 4, cy - 10), 2)
        elif item_id == "water":
            points = [(cx, cy - 10), (cx - 8, cy + 6), (cx + 8, cy + 6)]
            pygame.draw.polygon(surface, (0, 180, 255), points)
        elif item_id == "herb":
            pygame.draw.ellipse(surface, (50, 200, 50), (cx - 6, cy - 10, 12, 20))
        elif item_id == "hide":
            pygame.draw.rect(surface, (180, 120, 80), (cx - 10, cy - 10, 20, 20), border_radius=4)
        elif item_id == "ore":
            pygame.draw.circle(surface, (200, 220, 255), (int(cx), int(cy)), 9)
        elif item_id == "coal":
            pygame.draw.circle(surface, (30, 30, 35), (int(cx), int(cy)), 9)
        elif item_id == "crude_weapon":
            pygame.draw.line(surface, (200, 180, 140), (cx - 10, cy + 10), (cx + 10, cy - 10), 5)
        elif item_id == "metal_weapon":
            pygame.draw.line(surface, (200, 200, 220), (cx - 12, cy + 12), (cx + 12, cy - 12), 4)
            pygame.draw.circle(surface, (0, 200, 255), (int(cx + 12), int(cy - 12)), 3)
        elif item_id == "ultimate_weapon":
            pygame.draw.line(surface, (255, 100, 0), (cx - 12, cy + 12), (cx + 12, cy - 12), 5)
            pygame.draw.circle(surface, (255, 255, 0), (int(cx + 12), int(cy - 12)), 4)
        elif item_id == "dark_dreadblade":
            pygame.draw.line(surface, (180, 20, 50), (cx - 12, cy + 12), (cx + 12, cy - 12), 6)
            pygame.draw.line(surface, (30, 20, 25), (cx - 10, cy + 10), (cx + 10, cy - 10), 3)
            pygame.draw.circle(surface, (255, 0, 0), (int(cx + 12), int(cy - 12)), 3)
        elif item_id == "glock_pistol":
            pygame.draw.rect(surface, (60, 65, 75), (cx - 8, cy - 6, 18, 6), border_radius=1)
            pygame.draw.rect(surface, (40, 45, 55), (cx - 8, cy, 6, 12), border_radius=1)
            pygame.draw.circle(surface, (255, 100, 0), (int(cx + 10), int(cy - 3)), 2)
        elif item_id == "wave_sword":
            pygame.draw.line(surface, (0, 190, 255), (cx - 12, cy + 12), (cx + 12, cy - 12), 3)
            pygame.draw.circle(surface, (0, 255, 200), (int(cx - 8), int(cy + 8)), 4)
        elif item_id == "tidal_dagger":
            pts = [(cx - 8, cy + 8), (cx - 2, cy + 2), (cx + 6, cy - 4), (cx + 10, cy - 10), (cx + 4, cy - 6), (cx - 2, cy - 2)]
            pygame.draw.polygon(surface, (0, 150, 255), pts)
            pygame.draw.circle(surface, (0, 255, 255), (int(cx + 10), int(cy - 10)), 2)
        elif item_id == "steel_shuriken":
            pygame.draw.line(surface, (170, 180, 190), (cx - 10, cy), (cx + 10, cy), 3)
            pygame.draw.line(surface, (170, 180, 190), (cx, cy - 10), (cx, cy + 10), 3)
            pygame.draw.circle(surface, (220, 220, 225), (int(cx), int(cy)), 4)
        elif item_id == "royal_helmet":
            pygame.draw.circle(surface, (215, 165, 0), (int(cx), int(cy + 2)), 9)
            pygame.draw.rect(surface, (255, 215, 0), (cx - 9, cy + 2, 18, 8), border_radius=2)
            pygame.draw.rect(surface, (30, 30, 35), (cx - 6, cy, 12, 3))
            pygame.draw.line(surface, (220, 220, 225), (cx, cy - 7), (cx + 6, cy - 13), 2)
            pygame.draw.line(surface, (240, 240, 245), (cx + 1, cy - 8), (cx + 5, cy - 12), 1)
        elif item_id == "titan_armor":
            pygame.draw.rect(surface, (50, 55, 65), (cx - 10, cy - 8, 20, 16), border_radius=4)
            pygame.draw.rect(surface, (35, 38, 45), (cx - 8, cy - 6, 16, 12), border_radius=3)
            pygame.draw.circle(surface, (20, 22, 32), (int(cx), int(cy - 9)), 4)
            pygame.draw.line(surface, (0, 255, 255), (cx - 4, cy - 2), (cx - 4, cy + 3), 2)
            pygame.draw.line(surface, (0, 255, 255), (cx + 4, cy - 2), (cx + 4, cy + 3), 2)
            pygame.draw.circle(surface, (255, 255, 255), (int(cx), int(cy - 2)), 2)
        elif item_id == "heat_armor":
            pygame.draw.rect(surface, (200, 120, 0), (cx - 10, cy - 10, 20, 20), border_radius=5)
            pygame.draw.rect(surface, (255, 255, 255), (cx - 6, cy - 6, 12, 12), 1)
        elif "key_fragment" in item_id:
            pygame.draw.rect(surface, (255, 215, 0), (cx - 5, cy - 10, 10, 20), border_radius=3)
            pygame.draw.circle(surface, (255, 215, 0), (int(cx), int(cy - 5)), 6, 2)
