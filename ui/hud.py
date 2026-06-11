import pygame
import math
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_neon_rect

class HUD:
    def __init__(self):
        self.font = load_inter_font(16)
        self.font_large = load_inter_font(20)
        self.font_small = load_inter_font(12)
        self.font_tiny = load_inter_font(10)
        self.heart_color = (255, 60, 60)
        self.hunger_color = (255, 140, 0)
        self.thirst_color = (0, 180, 255)
        self.stamina_color = (57, 255, 20)
        self.temp_color = (255, 215, 0)
        self.settings_btn_rect = pygame.Rect(1210, 650, 50, 50)
        self.bag_btn_rect = pygame.Rect(20, 650, 50, 50)

    def draw(self, surface, player, level_name, state="LEVEL"):
        w, h = surface.get_size()
        
        # Position buttons dynamically to avoid resize/resolution issues
        self.settings_btn_rect.x = w - 70
        self.settings_btn_rect.y = h - 70
        self.settings_btn_rect.width = 50
        self.settings_btn_rect.height = 50
        
        self.bag_btn_rect.x = 20
        self.bag_btn_rect.y = h - 70
        self.bag_btn_rect.width = 50
        self.bag_btn_rect.height = 50

        # Draw Settings Gear Icon in the Bottom Right
        btn_rect = self.settings_btn_rect
        mouse_pos = pygame.mouse.get_pos()
        hovered = btn_rect.collidepoint(mouse_pos)
        
        if hovered:
            bg_color = (15, 30, 45)
            border_color = (0, 255, 200)
            gear_color = (0, 255, 200)
            # Faint neon glow inflating the button slightly
            draw_neon_rect(surface, btn_rect.inflate(4, 4), (10, 12, 22), (0, 255, 200, 100), border_width=1, corner_radius=8)
        else:
            bg_color = (10, 12, 22)
            border_color = (60, 75, 95)
            gear_color = (180, 200, 215)
            
        draw_neon_rect(surface, btn_rect, bg_color, border_color, border_width=1, corner_radius=8)
        
        # Draw Gear teeth and body inside
        cx = btn_rect.centerx
        cy = btn_rect.centery
        r_outer = 12
        r_inner = 8
        r_center = 3
        
        import math
        # Draw 8 teeth
        for i in range(8):
            angle = i * (math.pi / 4)
            # If hovered, slowly rotate the gear teeth for premium feel!
            if hovered:
                angle += pygame.time.get_ticks() * 0.002
            cos_a = math.cos(angle)
            sin_a = math.sin(angle)
            p1 = (cx + r_inner * cos_a, cy + r_inner * sin_a)
            p2 = (cx + r_outer * cos_a, cy + r_outer * sin_a)
            pygame.draw.line(surface, gear_color, p1, p2, 4)
            
        # Draw main gear ring
        pygame.draw.circle(surface, gear_color, (cx, cy), r_inner, 2)
        # Center hole
        pygame.draw.circle(surface, gear_color, (cx, cy), r_center, 1)

        # Draw Backpack (Bag) Icon at Bottom Left
        bag_rect = self.bag_btn_rect
        bag_hovered = bag_rect.collidepoint(mouse_pos)
        
        if bag_hovered:
            bag_bg = (15, 30, 45)
            bag_border = (0, 255, 200)
            bag_icon_color = (0, 255, 200)
            # Soft neon glow inflating the button slightly
            draw_neon_rect(surface, bag_rect.inflate(4, 4), (10, 12, 22), (0, 255, 200, 100), border_width=1, corner_radius=8)
        else:
            bag_bg = (10, 12, 22)
            bag_border = (60, 75, 95)
            bag_icon_color = (180, 200, 215)
            
        draw_neon_rect(surface, bag_rect, bag_bg, bag_border, border_width=1, corner_radius=8)
        
        # Draw backpack vector icon inside bag_rect
        bx_c = bag_rect.centerx
        by_c = bag_rect.centery
        
        # Body of the bag
        body_rect = pygame.Rect(bx_c - 12, by_c - 6, 24, 18)
        pygame.draw.rect(surface, bag_icon_color, body_rect, border_radius=4)
        
        # Top flap of the bag
        flap_rect = pygame.Rect(bx_c - 8, by_c - 12, 16, 6)
        pygame.draw.rect(surface, bag_icon_color, flap_rect, border_radius=2)
        
        # Horizontal buckle line
        pygame.draw.line(surface, bag_icon_color, (bx_c - 4, by_c - 9), (bx_c + 4, by_c - 9), 2)
        
        # Straps (drawn in background color to carve them out)
        pygame.draw.line(surface, bag_bg, (bx_c - 6, by_c - 6), (bx_c - 6, by_c + 12), 2)
        pygame.draw.line(surface, bag_bg, (bx_c + 6, by_c - 6), (bx_c + 6, by_c + 12), 2)

        # Only draw health/survival statistics when inside a level
        if state == "LEVEL":
            # 1. Glassmorphic stat container (Bottom Left, moved up to make room for bag button)
            hud_w, hud_h = 300, 160
            hud_x, hud_y = 20, h - hud_h - 80
            
            # Draw background panel with semi-transparency
            hud_rect = pygame.Rect(hud_x, hud_y, hud_w, hud_h)
            draw_neon_rect(surface, hud_rect, (10, 12, 22), (0, 255, 200), border_width=2, corner_radius=10)
            
            # Helper to draw a progress bar
            def draw_stat_bar(y_offset, val, max_val, color, label):
                bar_w = 120
                bar_h = 10
                bx = hud_x + 85
                by = hud_y + y_offset
                
                # Label
                lbl_surf = self.font.render(label, True, C_WHITE)
                surface.blit(lbl_surf, (hud_x + 15, by - 4))
                
                # Bar background
                pygame.draw.rect(surface, (40, 42, 54), (bx, by, bar_w, bar_h), border_radius=3)
                # Bar fill
                if max_val > 0:
                    fill_w = int(bar_w * (val / max_val))
                    if fill_w > 0:
                        # Draw soft glow behind bar
                        glow_rect = pygame.Rect(bx, by, fill_w, bar_h)
                        pygame.draw.rect(surface, color, glow_rect, border_radius=3)
                        
                        # Highlight top of the bar
                        pygame.draw.line(surface, (255, 255, 255, 150), (bx, by), (bx + fill_w, by), 1)
                    
                # Value text (positioned cleanly to the right of the bar)
                val_text = f"{int(val)}/{int(max_val)}"
                val_surf = self.font.render(val_text, True, C_WHITE)
                surface.blit(val_surf, (bx + bar_w + 12, by - 4))
 
            # Draw Stats
            draw_stat_bar(25, player.health, player.max_health, self.heart_color, "HP")
            draw_stat_bar(58, player.hunger, player.max_hunger, self.hunger_color, "ĐÓI")
            draw_stat_bar(91, player.thirst, player.max_thirst, self.thirst_color, "KHÁT")
            draw_stat_bar(124, player.stamina, player.max_stamina, self.stamina_color, "THỂ LỰC")
 
            # 2. Temperature Indicator (Top Left or floating near HUD)
            temp_x = hud_x + hud_w + 15
            temp_y = hud_y + 15
            temp_w, temp_h = 110, 40
            
            temp_rect = pygame.Rect(temp_x, temp_y, temp_w, temp_h)
            draw_neon_rect(surface, temp_rect, (10, 12, 22), self.temp_color, border_width=1, corner_radius=6)
            
            # Color based on cold vs hot
            status_color = (255, 255, 255)
            if player.temperature > 39.0:
                status_color = (255, 50, 0) # Hot!
                status_desc = "QUÁ NÓNG!"
            elif player.temperature < 33.0:
                status_color = (0, 180, 255) # Cold!
                status_desc = "QUÁ LẠNH!"
            else:
                status_desc = "BÌNH THƯỜNG"
                
            temp_text = f"Nhiệt: {player.temperature:.1f}°C"
            lbl_temp = self.font.render(temp_text, True, status_color)
            lbl_desc = self.font.render(status_desc, True, status_color)
            surface.blit(lbl_temp, (temp_x + 10, temp_y + 5))
            surface.blit(lbl_desc, (temp_x + 10, temp_y + 25))
 
        # 3. Equipped Weapon/Armor details (Top Right)
        eq_w, eq_h = 300, 52
        eq_x = w - eq_w - 20
        eq_y = 20
        
        eq_rect = pygame.Rect(eq_x, eq_y, eq_w, eq_h)
        draw_neon_rect(surface, eq_rect, (10, 12, 22), (0, 255, 220), border_width=1, corner_radius=8)
        
        wp_name = "Không"
        if player.equipped_weapon == "crude_weapon": wp_name = "Vũ khí thô sơ"
        elif player.equipped_weapon == "metal_weapon": wp_name = "Kiếm thép"
        elif player.equipped_weapon == "ultimate_weapon": wp_name = "Kiếm rồng"
        elif player.equipped_weapon == "dark_dreadblade": wp_name = "Ma Kiếm Hắc Ám"
        elif player.equipped_weapon == "glock_pistol": wp_name = "Súng Lục Glock"
        elif player.equipped_weapon == "wave_sword": wp_name = "Bích Hải Kiếm"
        elif player.equipped_weapon == "tidal_dagger": wp_name = "Đoản Đao Lam Bảo"
        elif player.equipped_weapon == "steel_shuriken": wp_name = "Phi Tiêu Thép"
        elif player.equipped_weapon == "submachine_gun": wp_name = "Súng Tiểu Liên SMG"
        
        ar_name = "Không"
        if player.equipped_armor == "heat_armor": ar_name = "Giáp chống nóng"
        elif player.equipped_armor == "royal_helmet": ar_name = "Mũ Hoàng Gia"
        elif player.equipped_armor == "titan_armor": ar_name = "Siêu Giáp Titan"
        
        # Center of each column
        col_w = eq_w // 2
        
        # Vertical divider line
        pygame.draw.line(surface, (45, 55, 70), (eq_x + col_w, eq_y + 8), (eq_x + col_w, eq_y + eq_h - 8), 1)
        
        # Weapon Side (Left half)
        lbl_wp_hdr = self.font_tiny.render("VŨ KHÍ", True, (0, 255, 220))
        surface.blit(lbl_wp_hdr, (eq_x + col_w // 2 - lbl_wp_hdr.get_width() // 2, eq_y + 8))
        
        lbl_wp_val = self.font_small.render(wp_name, True, C_WHITE)
        surface.blit(lbl_wp_val, (eq_x + col_w // 2 - lbl_wp_val.get_width() // 2, eq_y + 26))
        
        # Armor Side (Right half)
        lbl_ar_hdr = self.font_tiny.render("GIÁP", True, (255, 204, 0))
        surface.blit(lbl_ar_hdr, (eq_x + col_w + col_w // 2 - lbl_ar_hdr.get_width() // 2, eq_y + 8))
        
        lbl_ar_val = self.font_small.render(ar_name, True, C_WHITE)
        surface.blit(lbl_ar_val, (eq_x + col_w + col_w // 2 - lbl_ar_val.get_width() // 2, eq_y + 26))
 
        # 4. Quest Progression & Keys Info (Bottom Right)
        q_w, q_h = 420, 50
        q_x = w - q_w - 20
        q_y = h - q_h - 80 # Moved up from -20 to avoid Settings button overlap
        
        q_rect = pygame.Rect(q_x, q_y, q_w, q_h)
        draw_neon_rect(surface, q_rect, (10, 12, 22), (255, 215, 0), border_width=1, corner_radius=8)
        
        # Active Quest
        active_q = "Nhiệm vụ: Tìm các NPC ở Hub"
        if player.active_quests:
            active_q = f"Q: {player.active_quests[-1]}"
        lbl_aq = self.font.render(active_q, True, C_WHITE)
        text_y = q_y + (q_h - lbl_aq.get_height()) // 2
        surface.blit(lbl_aq, (q_x + 15, text_y))
        
        # 5. Level Name (Top center title)
        title_surf = self.font_large.render(level_name, True, C_WHITE)
        t_rect = title_surf.get_rect(center=(w // 2, 30))
        # Shadow / Glow
        shadow_surf = self.font_large.render(level_name, True, (0, 0, 0))
        surface.blit(shadow_surf, (t_rect.x + 2, t_rect.y + 2))
        surface.blit(title_surf, t_rect)

        # 6. Premium glassmorphic Gold Box (Top Left, (20, 20))
        gb_x, gb_y = 20, 20
        gb_w, gb_h = 170, 48
        
        # Translucent background with glowing gold neon border
        draw_neon_rect(surface, pygame.Rect(gb_x, gb_y, gb_w, gb_h), (10, 12, 22), (255, 215, 0), border_width=1, corner_radius=8)
        
        # Draw pulsing gold coin icon with "$" symbol
        time_ms = pygame.time.get_ticks()
        pulse_scale = 1.0 + 0.08 * math.sin(time_ms * 0.007)
        coin_r = int(12 * pulse_scale)
        coin_cx = gb_x + 22
        coin_cy = gb_y + gb_h // 2
        
        # Draw coin circle with gradient look (multiple circles)
        pygame.draw.circle(surface, (218, 165, 32), (coin_cx, coin_cy), coin_r) # Darker gold
        pygame.draw.circle(surface, (255, 215, 0), (coin_cx, coin_cy), int(coin_r * 0.85)) # Shiny gold
        
        # Draw "$" symbol in the coin center
        coin_font = self.font
        symbol_surf = coin_font.render("$", True, (10, 12, 22))
        symbol_rect = symbol_surf.get_rect(center=(coin_cx, coin_cy))
        surface.blit(symbol_surf, symbol_rect)
        
        # Large, formatted typography (with thousands separator) and balanced labels
        formatted_gold = f"{player.gold:,}" # format with commas, e.g. 1,000
        gold_value_surf = self.font_large.render(formatted_gold, True, (255, 225, 100)) # bright gold text
        
        # Draw value next to the coin
        value_x = coin_cx + coin_r + 10
        value_y = gb_y + (gb_h - gold_value_surf.get_height()) // 2
        surface.blit(gold_value_surf, (value_x, value_y))

        # 7. Autopilot Indicator
        if getattr(player, 'autopilot', False):
            ap_surf = self.font_large.render("AUTOPILOT: ON (Nhấn P để tắt)", True, (255, 50, 200))
            ap_rect = ap_surf.get_rect(center=(w // 2, 60))
            surface.blit(ap_surf, ap_rect)
