import pygame
import math
import random
from levels.level_base import LevelBase
from entities.npc import NPC
from entities.monster import Monster

class Level2(LevelBase):
    def __init__(self, screen_w, screen_h):
        super().__init__(screen_w, screen_h, "Màn 2: Sa Mạc Nóng Bỏng")
        self.theme = "desert"
        
        # Load scenery images
        try:
            self.scenery_oasis = pygame.image.load(r"assets/Cảnh_vật/Cảnh vật màn 2.png").convert_alpha()
            self.scenery_rock = pygame.image.load(r"assets/Cảnh_vật/Cảnh vật màn 2(2).png").convert_alpha()
            self.scenery_dune = pygame.image.load(r"assets/Cảnh_vật/cảnh vật màn 2(3).png").convert_alpha()
        except Exception as e:
            print(f"Failed to load scenery for Level 2: {e}")
            self.scenery_oasis = None
            self.scenery_rock = None
            self.scenery_dune = None

        # High environmental temp
        self.env_temp = 43.0
        
        # Healer NPC at spawn
        self.healer = NPC(120, 360, "healer", "Thầy Thuốc", (255, 100, 100),
                          image_path=r"anh/anh giao dien/người hướng dẫn màn 2.png")
        self.healer.setup_dialogues()
        self.npcs.append(self.healer)
        
        # 1. Thêm hồ ốc đảo và các vách đá sa mạc cản đường vật lý (Phân bố khắp bản đồ 2000x1500)
        self.oasis_rects = [
            pygame.Rect(40, 400, 160, 140),
            pygame.Rect(1300, 800, 180, 150), # Hồ ốc đảo mới sinh động
            pygame.Rect(800, 1100, 200, 160)   # Ốc đảo lớn phía dưới
        ]
        self.desert_rocks = [
            pygame.Rect(350, 180, 80, 80),
            pygame.Rect(750, 400, 90, 90),
            pygame.Rect(1200, 300, 90, 90),  # Đá sa mạc mới 1
            pygame.Rect(1600, 900, 80, 80),   # Đá sa mạc mới 2
            pygame.Rect(1000, 600, 90, 90),   # Đá sa mạc mới 3
            pygame.Rect(500, 1000, 80, 80),   # Đá sa mạc mới 4
            pygame.Rect(1400, 200, 100, 100), # Đá sa mạc mới 5
            pygame.Rect(1800, 1200, 90, 90)   # Đá sa mạc mới 6
        ]
        self.walls.extend(self.oasis_rects)
        self.walls.extend(self.desert_rocks)
        
        # Spawn water resources as raw drops (found near small oasis / sand)
        self.spawn_resource("water", "Nước Suối", 45, (0, 180, 255))
        
        # Spawn desert nodes phong phú
        self.spawn_nodes("berry_bush", 30)
        self.spawn_nodes("rock", 40)
        
        # Spawn scorpions and sand monsters rải rác khắp bản đồ rộng
        self.monsters.append(Monster(350, 150, "scorpion"))
        self.monsters.append(Monster(550, 450, "scorpion"))
        self.monsters.append(Monster(750, 250, "sand_monster"))
        self.monsters.append(Monster(950, 500, "sand_monster"))
        self.monsters.append(Monster(1350, 850, "scorpion"))
        self.monsters.append(Monster(1550, 450, "sand_monster"))
        self.monsters.append(Monster(1750, 750, "scorpion"))
        self.monsters.append(Monster(1000, 1200, "scorpion"))
        self.monsters.append(Monster(1200, 1000, "sand_monster"))
        self.monsters.append(Monster(1800, 300, "scorpion"))
        self.monsters.append(Monster(600, 1300, "sand_monster"))
        self.monsters.append(Monster(450, 900, "scorpion"))
        self.monsters.append(Monster(850, 750, "sand_monster"))
        self.monsters.append(Monster(1450, 150, "scorpion"))
        self.monsters.append(Monster(1650, 1100, "sand_monster"))
        self.monsters.append(Monster(1100, 250, "scorpion"))
        self.monsters.append(Monster(1500, 1300, "sand_monster"))
        self.monsters.append(Monster(300, 1200, "scorpion"))
        self.monsters.append(Monster(900, 950, "sand_monster"))
        self.monsters.append(Monster(1900, 600, "scorpion"))
        
        # Spawn Stage 2 Boss!
        self.boss = Monster(1700, 750, "boss_level_2")
        self.monsters.append(self.boss)

        self.exit_door = None
        self.dialogue_triggered = False
 
    def update(self, player, keys, dt):
        if self.state == "playing":
            if not self.boss.active and self.exit_door is None:
                self.exit_door = pygame.Rect(self.W - 60, self.H // 2 - 40, 40, 80)

        state = super().update(player, keys, dt)
        
        # Check level completion
        if state == "clear" and "key_fragment_2" not in player.key_fragments:
            player.key_fragments.append("key_fragment_2")
            player.completed_quests.append("Màn 2 hoàn thành")
            
        return state
 
    def check_initial_dialogue(self, dialog_ui):
        if not self.dialogue_triggered:
            self.dialogue_triggered = True
            dialog_ui.start_dialogue(
                self.healer.name,
                self.healer.get_dialogue("l2_intro"),
                self.healer.color
            )
 
    def draw(self, surface, player):
        # Let base draw background gradient, grids, neon walls
        super().draw(surface, player)
        
        cam_x = self.camera_offset_x
        cam_y = self.camera_offset_y
        time_ms = pygame.time.get_ticks()
        
        # Draw oasis pond water bodies
        for o_rect in self.oasis_rects:
            screen_x = o_rect.x - cam_x
            screen_y = o_rect.y - cam_y
            if -o_rect.width <= screen_x <= 1280 and -o_rect.height <= screen_y <= 720:
                if getattr(self, 'scenery_oasis', None):
                    scaled_img = pygame.transform.scale(self.scenery_oasis, o_rect.size)
                    surface.blit(scaled_img, (screen_x, screen_y))
                else:
                    oasis_surf = pygame.Surface(o_rect.size, pygame.SRCALPHA)
                    pygame.draw.rect(oasis_surf, (20, 80, 110, 190), (0, 0, o_rect.width, o_rect.height), border_radius=15)
                    pygame.draw.rect(oasis_surf, (255, 180, 50, 120), (0, 0, o_rect.width, o_rect.height), 2, border_radius=15) # Gold shore
                    surface.blit(oasis_surf, (screen_x, screen_y))
        
        # Draw textured desert rock blocks
        for r_rect in self.desert_rocks:
            screen_x = r_rect.x - cam_x
            screen_y = r_rect.y - cam_y
            if -r_rect.width <= screen_x <= 1280 and -r_rect.height <= screen_y <= 720:
                if getattr(self, 'scenery_rock', None):
                    scaled_img = pygame.transform.scale(self.scenery_rock, r_rect.size)
                    surface.blit(scaled_img, (screen_x, screen_y))
                else:
                    pygame.draw.rect(surface, (140, 95, 60), (screen_x, screen_y, r_rect.width, r_rect.height), border_radius=8)
                    pygame.draw.rect(surface, (190, 140, 95), (screen_x, screen_y, r_rect.width, r_rect.height), 2, border_radius=8) # Sand highlight edge
                    # Rock crack details
                    cx, cy = screen_x + r_rect.width // 2, screen_y + r_rect.height // 2
                    pygame.draw.line(surface, (80, 55, 30), (screen_x + 15, screen_y + 15), (cx, cy), 2)
                    pygame.draw.line(surface, (80, 55, 30), (cx, cy), (screen_x + r_rect.width - 15, screen_y + r_rect.height - 15), 2)
            
        # 1. Background Pyramid Silhouettes
        pyramids = [(300, 280, 160), (750, 240, 200), (1150, 290, 120), (1550, 260, 180), (1900, 280, 140)]
        for px, py, psize in pyramids:
            screen_px = px - cam_x
            screen_py = py - cam_y
            if -psize <= screen_px <= 1280 + psize:
                pygame.draw.polygon(surface, (40, 30, 15), [(screen_px, screen_py), (screen_px - psize//2, screen_py + psize), (screen_px + psize//2, screen_py + psize)])
                pygame.draw.polygon(surface, (25, 18, 10), [(screen_px, screen_py), (screen_px, screen_py + psize), (screen_px + psize//2, screen_py + psize)]) # Shadow side
            
        # 2. Draw moving sand dunes in background
        for offset in range(100, self.W, 350):
            screen_offset = offset - cam_x
            if -250 <= screen_offset <= 1350:
                dune_y = 350 - cam_y + int(math.sin(time_ms * 0.001 + offset) * 8)
                if getattr(self, 'scenery_dune', None):
                    scaled_img = pygame.transform.scale(self.scenery_dune, (220, 80))
                    surface.blit(scaled_img, (screen_offset, dune_y))
                else:
                    pygame.draw.arc(surface, (120, 95, 50), (screen_offset, dune_y, 220, 80), 0, math.pi, 2)
            
        # 3. Sandstorm wind lines drifting across screen
        for i in range(6):
            wy = 200 + i * 150 + int(math.sin(time_ms * 0.002 + i * 100) * 15)
            wx = int((time_ms * 0.15 + i * 350) % (self.W + 200)) - 100
            screen_wx = wx - cam_x
            screen_wy = wy - cam_y
            if -100 <= screen_wx <= 1280 and 0 <= screen_wy <= 720:
                pygame.draw.line(surface, (180, 140, 80, 60), (screen_wx, screen_wy), (screen_wx + 80, screen_wy + 2), 1)
 
        # 4. Draw detailed glowing lotus flowers in oases
        for o_rect in self.oasis_rects:
            lotuses = [
                (o_rect.x + 30, o_rect.y + 40),
                (o_rect.x + o_rect.width - 50, o_rect.y + o_rect.height - 40),
                (o_rect.x + o_rect.width // 2, o_rect.y + o_rect.height // 2)
            ]
            for lx, ly in lotuses:
                screen_lx = lx - cam_x
                screen_ly = ly - cam_y
                if 0 <= screen_lx <= 1280 and 0 <= screen_ly <= 720:
                    pulse = int(math.sin(time_ms * 0.01 + lx) * 2)
                    # Petals
                    for angle in range(0, 360, 45):
                        rad = math.radians(angle)
                        px = screen_lx + int(math.cos(rad) * (6 + pulse))
                        py = screen_ly + int(math.sin(rad) * (6 + pulse))
                        pygame.draw.line(surface, (255, 100, 200), (screen_lx, screen_ly), (px, py), 2)
                    pygame.draw.circle(surface, (255, 220, 100), (screen_lx, screen_ly), 3)
                    self.lighting.add_light((lx, ly), 20, (255, 100, 200), 50)
