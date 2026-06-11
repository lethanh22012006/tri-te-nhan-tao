import pygame
import math
import random
from levels.level_base import LevelBase
from entities.npc import NPC
from entities.monster import Monster

class Level5(LevelBase):
    def __init__(self, screen_w, screen_h):
        super().__init__(screen_w, screen_h, "Màn 5: Hang Ổ Rồng Lửa")
        self.theme = "lava"
        
        self.env_temp = 45.0  # Lava cave hot
        
        # All NPCs gather at spawn point to support the hero
        self.guide = NPC(100, 200, "guide", "Người Dẫn Đường", (50, 200, 50))
        self.blacksmith = NPC(100, 320, "blacksmith", "Thợ Rèn", (255, 150, 0))
        self.healer = NPC(100, 440, "healer", "Thầy Thuốc", (255, 100, 100))
        self.sage = NPC(100, 560, "sage", "Nhà Hiền Triết", (200, 100, 255))
        
        for npc in [self.guide, self.blacksmith, self.healer, self.sage]:
            npc.setup_dialogues()
            self.npcs.append(npc)
            
        # 1. Các hồ dung nham cản đường vật lý (Physical Lava Pools) - Scattered across map
        self.lava_rects = [
            pygame.Rect(400, 50, 250, 80),
            pygame.Rect(500, 580, 300, 80),
            pygame.Rect(900, 200, 200, 100),
            pygame.Rect(1100, 900, 320, 90),
            pygame.Rect(1400, 400, 240, 120),
            pygame.Rect(1700, 800, 200, 150)
        ]
        self.walls.extend(self.lava_rects)
        
        # Lava cracks coordinates
        self.cracks = [
            [(200, 300), (280, 340), (320, 280)],
            [(750, 150), (840, 180), (880, 120)],
            [(350, 500), (420, 480), (490, 540)],
            [(1000, 400), (1080, 440), (1120, 380)],
            [(1200, 800), (1280, 840), (1320, 780)],
            [(1400, 300), (1480, 340), (1520, 280)],
            [(1600, 900), (1680, 940), (1720, 880)],
            [(1800, 600), (1880, 640), (1920, 580)]
        ]
        
        # Minor support fire monsters guarding the cavern
        self.monsters.append(Monster(600, 300, "scorpion"))
        self.monsters.append(Monster(800, 1100, "sand_monster"))
        self.monsters.append(Monster(1200, 500, "scorpion"))
        self.monsters.append(Monster(1600, 300, "sand_monster"))
        self.monsters.append(Monster(450, 450, "scorpion"))
        self.monsters.append(Monster(700, 750, "sand_monster"))
        self.monsters.append(Monster(1000, 200, "scorpion"))
        self.monsters.append(Monster(1300, 950, "sand_monster"))
        self.monsters.append(Monster(1500, 550, "scorpion"))
        self.monsters.append(Monster(1750, 850, "sand_monster"))
        
        # Spawn the Final Boss: Fire Dragon! Relocated deep into sào huyệt
        self.dragon = Monster(1500, 750, "fire_dragon")
        self.monsters.append(self.dragon)
        
        self.exit_door = None  # Appears ONLY when Dragon is defeated
        self.dialogue_triggered = False

    def update(self, player, keys, dt):
        state = super().update(player, keys, dt)
        
        # Check if dragon is dead
        if not self.dragon.active and self.exit_door is None:
            # Create ending portal
            self.exit_door = pygame.Rect(self.W - 100, self.H // 2 - 40, 60, 80)
            
        # If exit portal triggered, set state to victory!
        if self.exit_door and self.exit_door.collidepoint(player.x, player.y):
            self.state = "victory"
            return "victory"
            
        return state

    def check_initial_dialogue(self, dialog_ui):
        if not self.dialogue_triggered:
            self.dialogue_triggered = True
            # Give player starting aid
            dialog_ui.start_dialogue(
                self.sage.name,
                self.sage.get_dialogue("l5_intro"),
                self.sage.color
            )

    def add_custom_lights(self):
        # Lava pools light
        for lr in self.lava_rects:
            self.lighting.add_light(lr.center, 150, (255, 60, 0), 100)
            
        # Exit door portal glow
        if self.exit_door:
            self.lighting.add_light(self.exit_door.center, 100, (255, 215, 0), 140)
            
    def draw(self, surface, player):
        # Let base draw background gradient, grids, neon walls
        super().draw(surface, player)
        
        time_ms = pygame.time.get_ticks()
        cam_x = self.camera_offset_x
        cam_y = self.camera_offset_y
        
        # 1. Draw glowing lava cracks on ground (applied camera offsets)
        for poly in self.cracks:
            screen_poly = [(pt[0] - cam_x, pt[1] - cam_y) for pt in poly]
            if any(0 <= pt[0] <= 1280 and 0 <= pt[1] <= 720 for pt in screen_poly):
                pulse = 180 + int(math.sin(time_ms * 0.004 + poly[0][0]) * 75)
                pygame.draw.lines(surface, (pulse, pulse // 3, 0), False, screen_poly, 2)
            
        # 2. Draw lava pools (applied camera offsets)
        for lr in self.lava_rects:
            screen_x = lr.x - cam_x
            screen_y = lr.y - cam_y
            if -lr.width <= screen_x <= 1280 and -lr.height <= screen_y <= 720:
                # Bright orange/red lava fill
                pygame.draw.rect(surface, (180, 45, 0), (screen_x, screen_y, lr.width, lr.height), border_radius=10)
                # Glowing neon red/orange border pulsating
                glow_w = 2 + int(math.sin(time_ms * 0.006 + lr.x) * 1.5)
                pygame.draw.rect(surface, (255, 120, 0), (screen_x, screen_y, lr.width, lr.height), glow_w, border_radius=10)
                
                # Lava sparks popping out (world coords inside lava pool)
                if random.random() < 0.04:
                    spx = random.randint(lr.left, lr.right)
                    spy = random.randint(lr.top, lr.bottom)
                    self.particle_system.add_particle(spx, spy, random.uniform(-20, 20), random.uniform(-40, -10), (255, 160, 0), 3, 1.2)

        # 3. Draw exit portal when dragon is defeated (applied camera offsets)
        if self.exit_door:
            ex = self.exit_door.centerx - cam_x
            ey = self.exit_door.centery - cam_y
            if -100 <= ex <= 1380 and -100 <= ey <= 820:
                # Draw nested rotating ellipses for swirling portal effect
                for i in range(3):
                    angle = time_ms * 0.005 + i * (math.pi / 3)
                    rx = 20 + int(math.sin(angle) * 8)
                    ry = 30 + int(math.cos(angle) * 8)
                    port_surf = pygame.Surface((rx * 2, ry * 2), pygame.SRCALPHA)
                    pygame.draw.ellipse(port_surf, (255, 215, 0, 100 - i * 20), (0, 0, rx * 2, ry * 2), 2)
                    surface.blit(port_surf, (ex - rx, ey - ry))
                
                # Portal labeling
                from core.graphics_helpers import load_inter_font
                font = load_inter_font(12)
                lbl = font.render("CỔNG RA", True, (255, 215, 0))
                surface.blit(lbl, lbl.get_rect(center=(ex, ey - 45)))
