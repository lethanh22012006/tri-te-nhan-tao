import pygame
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_neon_rect, load_image_transparent

class InventoryUI:
    def __init__(self):
        self.font = load_inter_font(16)
        self.font_bold = load_inter_font(18)
        self.active = False
        
        # Grid parameters
        self.cols = 5
        self.rows = 4
        self.slot_size = 60
        self.slot_margin = 10
        
        # UI Rects
        self.panel_w = 400
        self.panel_h = 420
        
        self.selected_slot = None  # index in player.inventory
        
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
                    print(f"Error preloading {filename} for Inventory UI: {e}")
        
        # Crafting recipes
        self.recipes = [
            {
                "id": "crude_weapon",
                "name": "Vũ khí thô sơ",
                "req": {"wood": 10, "stone": 10},
                "type": "weapon",
                "desc": "Vũ khí tự vệ cơ bản bằng gỗ đá. (SMC +10)"
            },
            {
                "id": "heat_armor",
                "name": "Giáp chống nóng",
                "req": {"hide": 10, "bone": 10},
                "type": "armor",
                "desc": "Cách nhiệt hoàn hảo trong Sa mạc cực nóng."
            },
            {
                "id": "metal_weapon",
                "name": "Kiếm thép",
                "req": {"ore": 10, "coal": 10},
                "type": "weapon",
                "desc": "Rèn bởi thợ rèn tại Núi băng. (SMC +25)"
            },
            {
                "id": "ultimate_weapon",
                "name": "Vũ khí tối thượng",
                "req": {"key_fragment_1": 1, "key_fragment_2": 1, "key_fragment_3": 1, "key_fragment_4": 1},
                "type": "weapon",
                "desc": "Chế tác từ 4 mảnh cổ vật để diệt Rồng lửa."
            }
        ]

    def update(self, events, player):
        if not self.active:
            return
            
        for ev in events:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                
                # Check clicks inside inventory grid
                grid_clicked = self.check_grid_click(mouse_pos, player)
                if grid_clicked is not None:
                    self.selected_slot = grid_clicked
                    
                # Check action buttons clicks
                self.check_action_clicks(mouse_pos, player)
                
                # Check crafting buttons clicks
                self.check_craft_clicks(mouse_pos, player)

    def draw(self, surface, player):
        if not self.active:
            return
            
        w, h = surface.get_size()
        
        # Draw transparent glassmorphic panel (Center Screen)
        px = (w - self.panel_w) // 2 - 100
        py = (h - self.panel_h) // 2
        
        # Panel Background with Neon Border
        panel_rect = pygame.Rect(px, py, self.panel_w, self.panel_h)
        draw_neon_rect(surface, panel_rect, (10, 12, 22), (0, 255, 200), border_width=2, corner_radius=10)
        
        # Title
        title_surf = self.font_bold.render("BA LÔ SINH TỒN", True, (0, 255, 200))
        surface.blit(title_surf, (px + 20, py + 20))
        
        # Grid Drawing
        grid_start_x = px + 25
        grid_start_y = py + 60
        
        for r in range(self.rows):
            for c in range(self.cols):
                slot_idx = r * self.cols + c
                slot_x = grid_start_x + c * (self.slot_size + self.slot_margin)
                slot_y = grid_start_y + r * (self.slot_size + self.slot_margin)
                
                # Draw Slot Border
                slot_rect = pygame.Rect(slot_x, slot_y, self.slot_size, self.slot_size)
                if self.selected_slot == slot_idx:
                    draw_neon_rect(surface, slot_rect, (20, 35, 30), (0, 255, 200), border_width=2, corner_radius=6)
                else:
                    pygame.draw.rect(surface, (25, 28, 38), slot_rect, border_radius=6)
                    pygame.draw.rect(surface, (50, 55, 75), slot_rect, 1, border_radius=6)
                
                # Render item if slot is occupied
                if slot_idx < len(player.inventory):
                    item = player.inventory[slot_idx]
                    self.draw_item_icon(surface, slot_x + 30, slot_y + 30, item["id"])
                    
                    # Quantity count
                    cnt_surf = self.font.render(str(item["count"]), True, C_WHITE)
                    surface.blit(cnt_surf, (slot_x + self.slot_size - 18, slot_y + self.slot_size - 18))
                    
        # Renders Right Details / Actions Panel
        action_x = px + self.panel_w - 140
        action_y = py + 60
        self.draw_details_panel(surface, action_x, action_y, player)
        
        # 2. Crafting Panel (Right side next to inventory)
        craft_w = 340
        craft_x = px + self.panel_w + 20
        
        craft_rect = pygame.Rect(craft_x, py, craft_w, self.panel_h)
        draw_neon_rect(surface, craft_rect, (10, 12, 22), (255, 215, 0), border_width=2, corner_radius=10)
        
        title_craft = self.font_bold.render("LÒ CHẾ TẠO CỦA HUB", True, (255, 215, 0))
        surface.blit(title_craft, (craft_x + 20, py + 20))
        
        # Recipes draw
        ry = py + 60
        for recipe in self.recipes:
            recipe_bg = pygame.Rect(craft_x + 15, ry, craft_w - 30, 75)
            pygame.draw.rect(surface, (22, 25, 38), recipe_bg, border_radius=6)
            pygame.draw.rect(surface, (45, 50, 70), recipe_bg, 1, border_radius=6)
            
            # Recipe Name
            rec_title = self.font_bold.render(recipe["name"], True, C_WHITE)
            surface.blit(rec_title, (craft_x + 25, ry + 6))
            # Description
            desc_surf = self.font.render(recipe["desc"], True, (170, 180, 195))
            surface.blit(desc_surf, (craft_x + 25, ry + 26))
            
            # Reqs list
            req_text = "Cần: "
            can_craft = True
            for req_id, req_cnt in recipe["req"].items():
                p_has = player.count_item(req_id)
                col_str = " (đủ)" if p_has >= req_cnt else f" ({p_has}/{req_cnt})"
                req_text += f"{req_id.capitalize()}{col_str} "
                if p_has < req_cnt:
                    can_craft = False
            
            req_surf = self.font.render(req_text, True, (0, 255, 100) if can_craft else (255, 80, 80))
            surface.blit(req_surf, (craft_x + 25, ry + 48))
            
            # Craft Button
            btn_rect = pygame.Rect(craft_x + craft_w - 95, ry + 15, 70, 32)
            btn_col = (0, 200, 100) if can_craft else (80, 80, 90)
            pygame.draw.rect(surface, btn_col, btn_rect, border_radius=6)
            
            btn_txt = self.font_bold.render("RÈN", True, C_WHITE)
            surface.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))
            
            ry += 82

    def check_grid_click(self, mouse_pos, player):
        w, h = pygame.display.get_surface().get_size()
        px = (w - self.panel_w) // 2 - 100
        py = (h - self.panel_h) // 2
        
        grid_start_x = px + 25
        grid_start_y = py + 60
        
        for r in range(self.rows):
            for c in range(self.cols):
                slot_x = grid_start_x + c * (self.slot_size + self.slot_margin)
                slot_y = grid_start_y + r * (self.slot_size + self.slot_margin)
                slot_rect = pygame.Rect(slot_x, slot_y, self.slot_size, self.slot_size)
                
                if slot_rect.collidepoint(mouse_pos):
                    slot_idx = r * self.cols + c
                    if slot_idx < len(player.inventory):
                        return slot_idx
        return None

    def check_action_clicks(self, mouse_pos, player):
        if self.selected_slot is None or self.selected_slot >= len(player.inventory):
            return
            
        w, h = pygame.display.get_surface().get_size()
        px = (w - self.panel_w) // 2 - 100
        py = (h - self.panel_h) // 2
        
        action_x = px + self.panel_w - 140
        action_y = py + 60
        
        item = player.inventory[self.selected_slot]
        
        # Primary Action (Use/Equip)
        prim_rect = pygame.Rect(action_x, action_y + 120, 110, 32)
        if prim_rect.collidepoint(mouse_pos):
            self.execute_item_action(item, player)
            if self.selected_slot >= len(player.inventory):
                self.selected_slot = None
                
        # Drop Action
        drop_rect = pygame.Rect(action_x, action_y + 160, 110, 32)
        if drop_rect.collidepoint(mouse_pos):
            player.remove_item(item["id"], 1)
            if self.selected_slot >= len(player.inventory):
                self.selected_slot = None

    def execute_item_action(self, item, player):
        if item["id"] == "food":
            player.hunger = min(player.max_hunger, player.hunger + 35)
            player.health = min(player.max_health, player.health + 10)
            player.remove_item("food", 1)
        elif item["id"] == "water":
            player.thirst = min(player.max_thirst, player.thirst + 45)
            player.remove_item("water", 1)
        elif item["id"] == "herb":
            player.health = min(player.max_health, player.health + 15)
            player.remove_item("herb", 1)
        elif item["type"] == "weapon":
            player.equipped_weapon = item["id"]
        elif item["type"] == "armor":
            player.equipped_armor = item["id"]

    def check_craft_clicks(self, mouse_pos, player):
        w, h = pygame.display.get_surface().get_size()
        px = (w - self.panel_w) // 2 - 100
        py = (h - self.panel_h) // 2
        
        craft_w = 340
        craft_x = px + self.panel_w + 20
        
        ry = py + 60
        for recipe in self.recipes:
            btn_rect = pygame.Rect(craft_x + craft_w - 95, ry + 15, 70, 32)
            
            if btn_rect.collidepoint(mouse_pos):
                can_craft = True
                for req_id, req_cnt in recipe["req"].items():
                    if player.count_item(req_id) < req_cnt:
                        can_craft = False
                        break
                        
                if can_craft:
                    for req_id, req_cnt in recipe["req"].items():
                        player.remove_item(req_id, req_cnt)
                    player.add_item(recipe["id"], recipe["name"], 1, recipe["type"])
                    break
                    
            ry += 82

    def draw_details_panel(self, surface, x, y, player):
        if self.selected_slot is None or self.selected_slot >= len(player.inventory):
            pygame.draw.rect(surface, (20, 22, 32), (x, y, 110, 110), border_radius=6)
            pygame.draw.rect(surface, (45, 50, 70), (x, y, 110, 110), 1, border_radius=6)
            lbl = self.font.render("Chọn vật phẩm", True, (130, 140, 155))
            surface.blit(lbl, (x + 8, y + 45))
            return
            
        item = player.inventory[self.selected_slot]
        
        # Details Box background
        pygame.draw.rect(surface, (20, 22, 32), (x, y, 110, 110), border_radius=6)
        pygame.draw.rect(surface, (45, 50, 70), (x, y, 110, 110), 1, border_radius=6)
        
        # Display selected details
        lbl_name = self.font_bold.render(item["name"], True, C_WHITE)
        surface.blit(lbl_name, (x + 8, y + 8))
        
        lbl_type = self.font.render(f"Loại: {item['type']}", True, (170, 180, 195))
        surface.blit(lbl_type, (x + 8, y + 35))
        
        act_text = "SỬ DỤNG"
        if item["type"] in ["weapon", "armor"]:
            act_text = "TRANG BỊ"
            
        # Draw buttons
        prim_rect = pygame.Rect(x, y + 120, 110, 32)
        pygame.draw.rect(surface, (0, 180, 255), prim_rect, border_radius=6)
        lbl_act = self.font_bold.render(act_text, True, C_WHITE)
        surface.blit(lbl_act, lbl_act.get_rect(center=prim_rect.center))
        
        drop_rect = pygame.Rect(x, y + 160, 110, 32)
        pygame.draw.rect(surface, (230, 50, 50), drop_rect, border_radius=6)
        lbl_drop = self.font_bold.render("BỎ", True, C_WHITE)
        surface.blit(lbl_drop, lbl_drop.get_rect(center=drop_rect.center))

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
            # Ma Kiếm Hắc Ám - Heavy crimson obsidian blade
            pygame.draw.line(surface, (180, 20, 50), (cx - 12, cy + 12), (cx + 12, cy - 12), 6)
            pygame.draw.line(surface, (30, 20, 25), (cx - 10, cy + 10), (cx + 10, cy - 10), 3)
            pygame.draw.circle(surface, (255, 0, 0), (int(cx + 12), int(cy - 12)), 3)
        elif item_id == "glock_pistol":
            # Súng Lục Glock - Dark handgun
            pygame.draw.rect(surface, (60, 65, 75), (cx - 8, cy - 6, 18, 6), border_radius=1)
            pygame.draw.rect(surface, (40, 45, 55), (cx - 8, cy, 6, 12), border_radius=1)
            pygame.draw.circle(surface, (255, 100, 0), (int(cx + 10), int(cy - 3)), 2) # Laser pointer/sight
        elif item_id == "wave_sword":
            # Bích Hải Kiếm - Azure wave sword
            pygame.draw.line(surface, (0, 190, 255), (cx - 12, cy + 12), (cx + 12, cy - 12), 3)
            pygame.draw.circle(surface, (0, 255, 200), (int(cx - 8), int(cy + 8)), 4) # Sapphire pommel
        elif item_id == "tidal_dagger":
            # Đoản Đao Lam Bảo - Curved blue dagger
            pts = [(cx - 8, cy + 8), (cx - 2, cy + 2), (cx + 6, cy - 4), (cx + 10, cy - 10), (cx + 4, cy - 6), (cx - 2, cy - 2)]
            pygame.draw.polygon(surface, (0, 150, 255), pts)
            pygame.draw.circle(surface, (0, 255, 255), (int(cx + 10), int(cy - 10)), 2)
        elif item_id == "steel_shuriken":
            # Phi Tiêu Thép - Four-pointed metal shuriken
            pygame.draw.line(surface, (170, 180, 190), (cx - 10, cy), (cx + 10, cy), 3)
            pygame.draw.line(surface, (170, 180, 190), (cx, cy - 10), (cx, cy + 10), 3)
            pygame.draw.circle(surface, (220, 220, 225), (int(cx), int(cy)), 4)
        elif item_id == "royal_helmet":
            # Golden medieval helmet with a silver feather/plume
            pygame.draw.circle(surface, (215, 165, 0), (int(cx), int(cy + 2)), 9)
            pygame.draw.rect(surface, (255, 215, 0), (cx - 9, cy + 2, 18, 8), border_radius=2)
            pygame.draw.rect(surface, (30, 30, 35), (cx - 6, cy, 12, 3))
            pygame.draw.line(surface, (220, 220, 225), (cx, cy - 7), (cx + 6, cy - 13), 2)
            pygame.draw.line(surface, (240, 240, 245), (cx + 1, cy - 8), (cx + 5, cy - 12), 1)
        elif item_id == "titan_armor":
            # High-tech dark steel chestplate with neon cyan lines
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
