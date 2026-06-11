import pygame
import math
import random
from levels.level_base import LevelBase
from entities.npc import NPC
from entities.monster import Monster
from entities.resource_node import ResourceNode

class Level1(LevelBase):
    def __init__(self, screen_w, screen_h):
        super().__init__(screen_w, screen_h, "Màn 1: Rừng Hoang")
        self.theme = "forest"
        self.bg_image = None
        
        # Load scenery image
        try:
            self.scenery_img = pygame.image.load(r"assets/Cảnh_vật/cảnh vật màn 1.png").convert_alpha()
        except Exception as e:
            print(f"Failed to load scenery for Level 1: {e}")
            self.scenery_img = None
            
        # 1. Chi tiết thiết kế Bản đồ (Tường cản/rừng rậm)
        # Khớp với hình ảnh map rộng (kích thước 2000x1500)
        self.walls.extend([
            # Rừng rậm phía trên
            pygame.Rect(0, 0, self.W, 150),
            
            # Hồ nước bên trái
            pygame.Rect(50, 420, 200, 300),
            
            # Hồ nước giữa phải
            pygame.Rect(650, 480, 220, 240),
            
            # Hồ nước rìa phải (trên & dưới)
            pygame.Rect(950, 420, 260, 100),
            pygame.Rect(950, 600, 260, 120),
            
            # Các hồ nước mới sinh động ở nửa sau bản đồ
            pygame.Rect(1400, 300, 240, 220),
            pygame.Rect(1650, 850, 280, 260),
            
            # Vài vách đá/cây lớn giữa đường cản lối
            pygame.Rect(350, 250, 80, 80),   # Gốc cây to bên trái
            pygame.Rect(750, 200, 80, 80),   # Gốc cây to bên phải
            pygame.Rect(1250, 500, 80, 80),  # Gốc cây to mới 1
            pygame.Rect(1550, 300, 80, 80),  # Gốc cây to mới 2
            pygame.Rect(1100, 1100, 80, 80), # Gốc cây to mới 3
        ])
        
        # 2. Vị trí Đuốc sáng (Phân bố đều khắp bản đồ rộng làm điểm an toàn tránh đêm tối)
        self.torches = [
            (160, 320),   # Đuốc bên trái (khu khởi đầu)
            (700, 600),   # Đuốc giữa dưới
            (1200, 400),  # Đuốc giữa phải trên
            (1700, 800)   # Đuốc gần cổng ra
        ]
        
        # 3. Vùng An Toàn & NPC Dẫn Đường
        self.guide = NPC(200, 350, "guide", "Người Dẫn Đường", (50, 200, 50),
                         image_path=r"anh/anh giao dien/người hướng dẫn màn 1.png")
        self.guide.setup_dialogues()
        self.npcs.append(self.guide)
        
        # 4. Khu vực tài nguyên (Đặt phong phú khắp bản đồ 2000x1500)
        for _ in range(24):
            self.resource_nodes.append(ResourceNode(random.uniform(200, self.W - 100), random.uniform(200, self.H - 100), "tree"))
        for _ in range(20):
            self.resource_nodes.append(ResourceNode(random.uniform(200, self.W - 100), random.uniform(200, self.H - 100), "herb_bush"))
        for _ in range(25):
            self.resource_nodes.append(ResourceNode(random.uniform(200, self.W - 100), random.uniform(200, self.H - 100), "berry_bush"))
        for _ in range(35):
            self.resource_nodes.append(ResourceNode(random.uniform(200, self.W - 100), random.uniform(200, self.H - 100), "rock"))
        for _ in range(14):
            self.resource_nodes.append(ResourceNode(random.uniform(200, self.W - 100), random.uniform(200, self.H - 100), "coal_node"))
            
        # 5. Quái vật AI sinh tồn rải rác khắp bản đồ rộng
        self.monsters.append(Monster(550, 350, "wolf"))
        self.monsters.append(Monster(600, 380, "wolf"))
        self.monsters.append(Monster(530, 400, "wolf"))
        self.monsters.append(Monster(1100, 450, "wolf"))
        self.monsters.append(Monster(1200, 800, "wolf"))
        self.monsters.append(Monster(1500, 600, "wolf"))
        self.monsters.append(Monster(800, 1100, "wolf"))
        self.monsters.append(Monster(950, 1200, "wolf"))
        self.monsters.append(Monster(1350, 1000, "wolf"))
        self.monsters.append(Monster(1600, 1200, "wolf"))
        self.monsters.append(Monster(1700, 400, "wolf"))
        self.monsters.append(Monster(400, 1100, "wolf"))
        
        self.monsters.append(Monster(450, 550, "snake"))
        self.monsters.append(Monster(800, 350, "snake"))
        self.monsters.append(Monster(350, 250, "snake"))
        self.monsters.append(Monster(900, 150, "snake"))
        self.monsters.append(Monster(1300, 200, "snake"))
        self.monsters.append(Monster(1600, 900, "snake"))
        self.monsters.append(Monster(1800, 500, "snake"))
        self.monsters.append(Monster(700, 800, "snake"))
        self.monsters.append(Monster(500, 1300, "snake"))
        self.monsters.append(Monster(1100, 1300, "snake"))
        self.monsters.append(Monster(1400, 1100, "snake"))
        self.monsters.append(Monster(1000, 300, "snake"))
        self.monsters.append(Monster(1500, 200, "snake"))
        self.monsters.append(Monster(1750, 700, "snake"))
        
        # Spawn Stage 1 Boss!
        self.boss = Monster(1600, 520, "boss_level_1")
        self.monsters.append(self.boss)
        
        # Cánh cổng lối ra (portal) ở rìa phải (Khoảng trống giữa 2 hồ nước)
        self.exit_door = None # Appears ONLY when Boss is defeated
        
        self.dialogue_triggered = False
        
        # Cơ chế Ngày/Đêm
        self.time_limit = 120.0 # 120 giây cho một ngày
        self.max_time = 120.0
        self.night_event_triggered = False

    def update(self, player, keys, dt):
        if self.state == "playing":
            # Xử lý Ngày/Đêm
            self.time_limit -= dt
            if self.time_limit <= 0:
                self.time_limit = 0
                self.ambient_darkness = 240 # Rất tối
                
                # Kiểm tra Vùng an toàn (Gần các ngọn đuốc)
                is_safe = False
                for tx, ty in self.torches:
                    dist = math.hypot(player.x - tx, player.y - ty)
                    if dist <= 180: # Tầm sáng của đuốc
                        is_safe = True
                        break
                        
                if not is_safe:
                    player.health -= 6 * dt # Sát thương bóng tối
                    player.damage_flash_timer = 0.15
                    
                # Sự kiện Đêm tối: Sói trở nên cuồng bạo
                if not self.night_event_triggered:
                    self.night_event_triggered = True
                    for m in self.monsters:
                        if m.type == "wolf":
                            m.detect_range = 2000
                            m.speed *= 1.3
                            m.damage *= 1.5
            else:
                # Trời tối dần
                progress = 1.0 - (self.time_limit / self.max_time)
                self.ambient_darkness = 40 + progress * 200
                
            # Spawn portal when boss is defeated
            if not self.boss.active and self.exit_door is None:
                self.exit_door = pygame.Rect(self.W - 60, 520, 40, 80)
                
        # Gọi base update
        state = super().update(player, keys, dt)
        
        if state == "clear":
            collected = player.current_quest.get("collected", {}) if player.current_quest else {}
            wood_count = collected.get("wood", 0)
            stone_count = collected.get("stone", 0)
            
            if wood_count >= 10 and stone_count >= 10:
                if "key_fragment_1" not in player.key_fragments:
                    player.key_fragments.append("key_fragment_1")
                    player.completed_quests.append("Màn 1 hoàn thành")
            else:
                self.state = "playing"
                player.x -= 30 
                
        return self.state

    def check_initial_dialogue(self, dialog_ui):
        if not self.dialogue_triggered:
            self.dialogue_triggered = True
            dialog_ui.start_dialogue(
                self.guide.name,
                self.guide.get_dialogue("l1_intro"),
                self.guide.color
            )

    def draw(self, surface, player):
        # Let base draw background, grid, and neon walls/boundaries
        super().draw(surface, player)
        
        cam_x = self.camera_offset_x
        cam_y = self.camera_offset_y
        time_ms = pygame.time.get_ticks()
        
        # 1. Multi-layered Lakes ripples, glowing shores & water bodies (Scattered across full 2000x1500)
        lakes = [
            pygame.Rect(50, 420, 200, 300),     # Hồ trái
            pygame.Rect(650, 480, 220, 240),    # Hồ giữa
            pygame.Rect(950, 420, 260, 100),    # Hồ phải trên
            pygame.Rect(950, 600, 260, 120),    # Hồ phải dưới
            pygame.Rect(1400, 300, 240, 220),   # Hồ mới 1
            pygame.Rect(1650, 850, 280, 260),   # Hồ mới 2
        ]
        for l_rect in lakes:
            screen_x = l_rect.x - cam_x
            screen_y = l_rect.y - cam_y
            
            # Draw only if visible on the screen viewport
            if -l_rect.width <= screen_x <= 1280 and -l_rect.height <= screen_y <= 720:
                if getattr(self, 'scenery_img', None):
                    # Scale and blit scenery image
                    scaled_img = pygame.transform.scale(self.scenery_img, l_rect.size)
                    surface.blit(scaled_img, (screen_x, screen_y))
                else:
                    water_surf = pygame.Surface(l_rect.size, pygame.SRCALPHA)
                    pygame.draw.rect(water_surf, (15, 65, 95, 200), (0, 0, l_rect.width, l_rect.height), border_radius=12)
                    pygame.draw.rect(water_surf, (0, 200, 255, 140), (0, 0, l_rect.width, l_rect.height), 2, border_radius=12) # Glow shore
                    surface.blit(water_surf, (screen_x, screen_y))
                
                # Draw multiple ripples
                for offset_y in [-30, 0, 30]:
                    wave_y = screen_y + l_rect.height // 2 + offset_y + int(math.sin(time_ms * 0.003 + l_rect.x + offset_y) * 6)
                    if screen_y < wave_y < screen_y + l_rect.height:
                        pygame.draw.line(surface, (0, 200, 255, 160), (screen_x + 15, wave_y), (screen_x + l_rect.width - 15, wave_y), 2)
                
                # Draw cute floating lilypads
                lilypad_offsets = [(40, 50), (l_rect.width - 60, l_rect.height - 50), (l_rect.width // 2, l_rect.height // 2)]
                for ox, oy in lilypad_offsets:
                    lx = screen_x + ox
                    ly = screen_y + oy
                    pygame.draw.circle(surface, (34, 139, 34), (lx, ly), 9)
                    pygame.draw.polygon(surface, (15, 65, 95), [(lx, ly), (lx + 10, ly - 4), (lx + 10, ly + 4)])
            
        # 2. Draw small neon trees decorating the forest canopy top & bottom borders across W=2000
        for tx in range(32, self.W, 64):
            screen_tx = tx - cam_x
            if -30 <= screen_tx <= 1310:
                # Top borders
                pygame.draw.polygon(surface, (12, 40, 20), [(screen_tx, 140 - cam_y), (screen_tx - 15, 100 - cam_y), (screen_tx + 15, 100 - cam_y)])
                pygame.draw.polygon(surface, (20, 60, 30), [(screen_tx, 110 - cam_y), (screen_tx - 10, 80 - cam_y), (screen_tx + 10, 80 - cam_y)])
                # Bottom borders
                pygame.draw.polygon(surface, (12, 40, 20), [(screen_tx, self.H - 40 - cam_y), (screen_tx - 15, self.H - 80 - cam_y), (screen_tx + 15, self.H - 80 - cam_y)])
                pygame.draw.polygon(surface, (20, 60, 30), [(screen_tx, self.H - 70 - cam_y), (screen_tx - 10, self.H - 100 - cam_y), (screen_tx + 10, self.H - 100 - cam_y)])
            
        # 3. Draw detailed age rings on stumps with tree bark textures
        stumps = [
            pygame.Rect(350, 250, 80, 80),
            pygame.Rect(750, 200, 80, 80),
            pygame.Rect(1250, 500, 80, 80),
            pygame.Rect(1550, 300, 80, 80),
            pygame.Rect(1100, 1100, 80, 80),
        ]
        for s_rect in stumps:
            screen_cx = s_rect.centerx - cam_x
            screen_cy = s_rect.centery - cam_y
            
            if 0 <= screen_cx <= 1280 and 0 <= screen_cy <= 720:
                # Bark outer ring
                pygame.draw.circle(surface, (70, 45, 25), (screen_cx, screen_cy), 34)
                pygame.draw.circle(surface, (130, 85, 50), (screen_cx, screen_cy), 30)
                pygame.draw.circle(surface, (90, 55, 30), (screen_cx, screen_cy), 20)
                pygame.draw.circle(surface, (130, 85, 50), (screen_cx, screen_cy), 10)
            
        # 4. Draw glowing forest mushrooms (Green/Cyan/Red pulsing circles)
        mushrooms = [
            (400, 180), (450, 200), (320, 380), (880, 300), (720, 450), (920, 250),
            (1300, 400), (1450, 600), (1600, 200), (1750, 850), (1850, 1100), (1200, 950)
        ]
        for mx, my in mushrooms:
            screen_mx = mx - cam_x
            screen_my = my - cam_y
            
            if 0 <= screen_mx <= 1280 and 0 <= screen_my <= 720:
                pulse = int(math.sin(time_ms * 0.008 + mx) * 2)
                pygame.draw.circle(surface, (0, 255, 150), (screen_mx, screen_my), 5 + pulse)
                pygame.draw.circle(surface, (255, 255, 255), (screen_mx - 1, screen_my - 1), 2)
                # Add dynamic light source for mushrooms
                self.lighting.add_light((mx, my), 25, (0, 255, 150), 40)
            
        # 5. Draw glowing fire effects on torches
        for tx, ty in self.torches:
            screen_tx = tx - cam_x
            screen_ty = ty - cam_y
            
            if 0 <= screen_tx <= 1280 and 0 <= screen_ty <= 720:
                # Flame flickering
                flame_r = 10 + int(math.sin(time_ms * 0.015 + tx) * 3)
                pygame.draw.circle(surface, (255, 100, 0), (screen_tx, screen_ty), flame_r)
                pygame.draw.circle(surface, (255, 200, 0), (screen_tx, screen_ty - 3), flame_r - 4)
                pygame.draw.circle(surface, (255, 255, 200), (screen_tx, screen_ty - 5), flame_r - 7)
                
                # Safe zone light source added to lighting system
                self.lighting.add_light((tx, ty), 250, (255, 150, 50), 180)
