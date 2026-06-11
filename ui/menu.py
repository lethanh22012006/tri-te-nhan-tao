import pygame
import sys
import json
import os
import math
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_vertical_gradient, draw_neon_rect

class MenuUI:
    def __init__(self):
        self.font_title = load_inter_font(72)  # Tăng kích thước font tiêu đề lớn, sắc nét
        self.font_button = load_inter_font(24)
        self.font_sub = load_inter_font(20)    # Tăng nhẹ kích thước phụ đề tiếng Việt
        
        try:
            # Load relative to script location for portability
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            bg_path = os.path.join(base_dir, "anh", "anh giao dien", "giao dien.png")
            self.bg_image = pygame.image.load(bg_path).convert()
        except Exception as e:
            print(f"Error loading UI image: {e}")
            self.bg_image = None
            
        # Selected index in menu options
        self.selected_idx = 0
        self.options = ["CHƠI", "TIẾP TỤC", "ĐI TIẾP", "CÀI ĐẶT", "GIỚI THIỆU", "THOÁT"]
        self.option_rects = []
        
        # Load custom coordinates if available
        self.button_coords = {}
        try:
            if os.path.exists("button_coords.json"):
                with open("button_coords.json", "r", encoding="utf-8") as f:
                    self.button_coords = json.load(f)
        except Exception as e:
            print(f"Lỗi tải tọa độ nút: {e}")
            
        # Click ripple parameters
        self.click_ripple_pos = None
        self.click_ripple_radius = 0.0
        self.click_ripple_max_radius = 600.0
        self.click_ripple_alpha = 255
        
    def draw_main_menu(self, surface, has_save=False, dt=0.016):
        w, h = surface.get_size()
        time_ms = pygame.time.get_ticks()
        
        if self.bg_image:
            scaled_bg = pygame.transform.scale(self.bg_image, (w, h))
            surface.blit(scaled_bg, (0, 0))
        else:
            # Premium dark cybernetic background gradient
            draw_vertical_gradient(surface, (12, 16, 26), (3, 4, 8))
            
            # Subtle grid background lines for a sci-fi feel
            grid_color = (20, 26, 38)
            for i in range(0, w, 64):
                pygame.draw.line(surface, grid_color, (i, 0), (i, h))
            for j in range(0, h, 64):
                pygame.draw.line(surface, grid_color, (0, j), (w, j))
                
        # --- LUÔN VẼ TIÊU ĐỀ GAME LỚN VÀ ĐẸP MẮT (Dù có hình nền hay không) ---
        pulse = int(math.sin(time_ms * 0.005) * 4)
        title_text = "ASTRA SURVIVAL"
        
        # Lấy rect để căn giữa tiêu đề ở vị trí đẹp trên bầu trời (Y = 140)
        title_surf_temp = self.font_title.render(title_text, True, (255, 255, 255))
        t_rect = title_surf_temp.get_rect(center=(w // 2, 140))
        
        # Vẽ các lớp đổ bóng / hào quang neon xếp chồng cực kỳ cao cấp giúp hiển thị rõ trên mọi hình nền
        # 1. Đổ bóng đen sâu bên ngoài cùng làm nổi bật chữ
        for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (-4, 0), (4, 0), (0, -4), (0, 4)]:
            shadow_surf = self.font_title.render(title_text, True, (5, 8, 15))
            surface.blit(shadow_surf, (t_rect.x + dx + pulse, t_rect.y + dy))
            
        # 2. Các lớp hào quang màu xanh neon phát sáng ấm áp
        for offset in range(6, 0, -1):
            glow_color = (0, max(60, 255 - offset * 30), max(80, 220 - offset * 20))
            glow_surf = self.font_title.render(title_text, True, glow_color)
            surface.blit(glow_surf, (t_rect.x + pulse, t_rect.y + offset // 2))
            
        # 3. Lớp chữ chính màu trắng ngọc trai sáng lấp lánh ở trên cùng
        main_title_surf = self.font_title.render(title_text, True, (240, 255, 250))
        surface.blit(main_title_surf, (t_rect.x + pulse, t_rect.y))
        
        # Phụ đề game sắc nét căn giữa Y = 205
        sub_txt = "Game Sinh Tồn Phá Giải Lời Nguyền Cổ Xưa"
        sub_surf = self.font_sub.render(sub_txt, True, (220, 240, 255))
        s_rect = sub_surf.get_rect(center=(w // 2, 205))
        
        # Đổ bóng đen cho phụ đề
        for ox, oy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
            sub_shadow = self.font_sub.render(sub_txt, True, (5, 8, 15))
            surface.blit(sub_shadow, (s_rect.x + ox, s_rect.y + oy))
        surface.blit(sub_surf, s_rect)
        
        # Reset and record options rects
        self.option_rects = []
        
        by = h // 2 + 10
        for i, opt in enumerate(self.options):
            is_enabled = True
                
            # Create click_rect
            if opt in self.button_coords:
                bx = self.button_coords[opt]["x"]
                by_pos = self.button_coords[opt]["y"]
                opt_rect = pygame.Rect(0, 0, 220, 50)
                opt_rect.center = (bx, by_pos)
                click_rect = opt_rect
            else:
                opt_rect = pygame.Rect(0, 0, 220, 44)
                opt_rect.center = (w // 2, by)
                click_rect = opt_rect
                
            self.option_rects.append((click_rect, opt, is_enabled))
            
            # Update hover state
            mouse_pos = pygame.mouse.get_pos()
            if is_enabled and click_rect.collidepoint(mouse_pos):
                self.selected_idx = i
                
            # --- VẼ NỀN KÍNH MỜ (GLASSMORPHISM) ĐỂ CHỮ DỄ ĐỌC VÀ SANG TRỌNG ---
            # Tạo một bề mặt trong suốt hỗ trợ Alpha
            panel_surf = pygame.Surface((click_rect.width + 16, click_rect.height + 8), pygame.SRCALPHA)
            panel_rect = panel_surf.get_rect(center=click_rect.center)
            
            if i == self.selected_idx and is_enabled:
                # Trạng thái đang chọn (Hover): Nền kính mờ xanh đậm phát sáng nhẹ
                pygame.draw.rect(panel_surf, (10, 35, 55, 210), (0, 0, panel_rect.width, panel_rect.height), border_radius=8)
                surface.blit(panel_surf, panel_rect.topleft)
                
                # Viền neon phát sáng xanh cyan sống động
                draw_neon_rect(surface, panel_rect, (0, 0, 0, 0), (0, 255, 220), border_width=3, corner_radius=8)
                color = (0, 255, 220) # Chữ màu xanh cyan phát sáng
            else:
                # Trạng thái bình thường: Nền kính tối mờ rất sâu để cản ánh sáng rực từ cổng dịch chuyển phía sau
                pygame.draw.rect(panel_surf, (8, 12, 22, 230), (0, 0, panel_rect.width, panel_rect.height), border_radius=8)
                surface.blit(panel_surf, panel_rect.topleft)
                
                # Đường viền cyan mỏng nhẹ tinh tế
                pygame.draw.rect(surface, (0, 160, 200, 80), panel_rect, 1, border_radius=8)
                color = (235, 245, 255) # Chữ trắng/bạc cực kỳ nổi bật trên nền tối
                
            opt_surf = self.font_button.render(opt, True, color)
            
            # Đổ bóng nhẹ cho chữ nút
            opt_shadow = self.font_button.render(opt, True, (0, 0, 0))
            
            if opt in self.button_coords:
                t_center = (bx, by_pos)
            else:
                t_center = (w // 2, by)
                
            # Blit chữ bóng đen và chữ chính
            surface.blit(opt_shadow, opt_shadow.get_rect(center=(t_center[0] + 1, t_center[1] + 1)))
            surface.blit(opt_surf, opt_surf.get_rect(center=t_center))
                
            by += 55
            
        # Draw Click Ripple if active
        if self.click_ripple_pos is not None and self.click_ripple_alpha > 0:
            self.click_ripple_radius += dt * 850.0
            self.click_ripple_alpha = max(0, int(255 * (1.0 - (self.click_ripple_radius / self.click_ripple_max_radius))))
            
            if self.click_ripple_alpha > 0:
                ripple_surf = pygame.Surface((w, h), pygame.SRCALPHA)
                # Outer ring
                pygame.draw.circle(
                    ripple_surf, 
                    (0, 255, 200, self.click_ripple_alpha), 
                    self.click_ripple_pos, 
                    int(self.click_ripple_radius), 
                    4
                )
                # Softer inner ring
                if self.click_ripple_radius > 15:
                    pygame.draw.circle(
                        ripple_surf, 
                        (0, 255, 200, self.click_ripple_alpha // 2), 
                        self.click_ripple_pos, 
                        int(self.click_ripple_radius - 12), 
                        8
                    )
                surface.blit(ripple_surf, (0, 0))
                
            if self.click_ripple_radius >= self.click_ripple_max_radius:
                self.click_ripple_pos = None

    def handle_main_menu(self, event, has_save=False):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            for rect, opt, is_enabled in self.option_rects:
                if is_enabled and rect.collidepoint(mouse_pos):
                    # Trigger click ripple
                    self.click_ripple_pos = mouse_pos
                    self.click_ripple_radius = 5.0
                    self.click_ripple_alpha = 255
                    return opt
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                opt = self.options[self.selected_idx]
                # Find rect center
                for rect, o, is_enabled in self.option_rects:
                    if o == opt:
                        self.click_ripple_pos = rect.center
                        break
                if not self.click_ripple_pos:
                    self.click_ripple_pos = (640, 360)
                self.click_ripple_radius = 5.0
                self.click_ripple_alpha = 255
                return opt
        return None
class PauseUI:
    def __init__(self):
        self.font_title = load_inter_font(36)
        self.font_button = load_inter_font(22)
        self.selected_idx = 0
        self.options = ["TIẾP TỤC", "CÀI ĐẶT", "LƯU GAME", "VỀ SẢNH HUB", "THOÁT"]
        self.option_rects = []

    def draw(self, surface):
        w, h = surface.get_size()
        
        # Transparent dark overlay
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((5, 5, 12, 200))
        surface.blit(overlay, (0, 0))
        
        # Pause panel dimensions
        pw, ph = 320, 395
        px = (w - pw) // 2
        py = (h - ph) // 2
        
        # Draw pause panel
        panel_rect = pygame.Rect(px, py, pw, ph)
        draw_neon_rect(surface, panel_rect, (15, 15, 25), (255, 30, 80), border_width=3, corner_radius=12)
        
        # Title
        title_surf = self.font_title.render("TẠM DỪNG", True, (255, 30, 80))
        t_rect = title_surf.get_rect(center=(w // 2, py + 45))
        surface.blit(title_surf, t_rect)
        
        # Reset options rects
        self.option_rects = []
        
        # Draw buttons
        by = py + 110
        for i, opt in enumerate(self.options):
            color = (200, 200, 210)
            btn_rect = pygame.Rect(px + 40, by - 20, pw - 80, 40)
            
            # Hover update
            mouse_pos = pygame.mouse.get_pos()
            if btn_rect.collidepoint(mouse_pos):
                self.selected_idx = i
                
            if i == self.selected_idx:
                draw_neon_rect(surface, btn_rect, (45, 15, 25), (255, 50, 100), border_width=2, corner_radius=6)
                color = (255, 80, 120)
            else:
                pygame.draw.rect(surface, (25, 25, 35), btn_rect, border_radius=6)
                pygame.draw.rect(surface, (50, 50, 65), btn_rect, 1, border_radius=6)
                
            opt_surf = self.font_button.render(opt, True, color)
            opt_rect = opt_surf.get_rect(center=btn_rect.center)
            
            self.option_rects.append((btn_rect, opt))
            surface.blit(opt_surf, opt_rect)
            by += 50

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            for rect, opt in self.option_rects:
                if rect.collidepoint(mouse_pos):
                    return opt
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                return self.options[self.selected_idx]
        return None
