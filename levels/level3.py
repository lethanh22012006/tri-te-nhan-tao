import pygame
import math
import random
from levels.level_base import LevelBase
from entities.npc import NPC
from entities.monster import Monster
from entities.item import Item

class Level3(LevelBase):
    def __init__(self, screen_w, screen_h):
        super().__init__(screen_w, screen_h, "Màn 3: Núi Băng Giá")
        self.theme = "ice"
        
        # Cold temperature
        self.env_temp = 12.0
        
        # Blacksmith at Ice mountain
        self.blacksmith = NPC(150, 200, "blacksmith", "Thợ Rèn", (255, 150, 0),
                              image_path=r"anh/anh giao dien/người hướng dẫn màn 3.png",
                              image_crop=(0.62, 0.03, 0.35, 0.90))
        self.blacksmith.setup_dialogues()
        self.npcs.append(self.blacksmith)
        
        # Fireplaces to keep player warm (x, y, radius)
        self.fireplaces = [
            {"x": 150, "y": 200, "r": 150}, # Near Blacksmith
            {"x": 1000, "y": 750, "r": 150}, # Center
            {"x": 1800, "y": 750, "r": 150} # Near end portal
        ]
        
        # 1. Thêm các tảng băng trôi cản đường vật lý (Physical Glaciers)
        self.glaciers = [
            pygame.Rect(600, 300, 120, 180),
            pygame.Rect(1200, 800, 180, 120),
            pygame.Rect(300, 800, 150, 150),
            pygame.Rect(800, 1100, 120, 200),
            pygame.Rect(1500, 350, 200, 140),
            pygame.Rect(1700, 1000, 130, 160)
        ]
        self.walls.extend(self.glaciers)
        
        # Glowing Ice Crystals coordinates
        self.crystals = [
            (240, 220), (580, 260), (340, 480), (740, 500), (940, 300), (1050, 460),
            (1200, 600), (1350, 950), (1500, 300), (1650, 800), (1850, 500), (1900, 1100)
        ]
        
        # Spawn mining nodes
        self.spawn_nodes("iron_ore", 22)
        self.spawn_nodes("coal_node", 18)
        
        # Spawn yeti minions and the Yeti Boss!
        self.monsters.append(Monster(1000, 750, "yeti_minion"))
        self.monsters.append(Monster(800, 400, "yeti_minion"))
        self.monsters.append(Monster(1400, 500, "yeti_minion"))
        self.monsters.append(Monster(1600, 900, "yeti_minion"))
        self.monsters.append(Monster(600, 600, "yeti_minion"))
        self.monsters.append(Monster(1200, 200, "yeti_minion"))
        self.monsters.append(Monster(500, 1100, "yeti_minion"))
        self.monsters.append(Monster(1100, 1100, "yeti_minion"))
        self.monsters.append(Monster(1500, 1200, "yeti_minion"))
        self.monsters.append(Monster(1800, 750, "yeti_boss")) # Yeti Boss drops Key Fragment 3
        
        self.exit_door = pygame.Rect(self.W - 60, self.H // 2 - 40, 40, 80)
        self.dialogue_triggered = False

    def update(self, player, keys, dt):
        # Override temperature dynamics near fireplaces
        near_fire = False
        for f in self.fireplaces:
            dist = math.hypot(player.x - f["x"], player.y - f["y"])
            if dist < f["r"]:
                near_fire = True
                break
                
        # If near fire, override env_temp to warm up!
        if near_fire:
            self.env_temp = 37.0
        else:
            self.env_temp = 12.0
            
        state = super().update(player, keys, dt)
        
        # Level completed
        if state == "clear" and "key_fragment_3" not in player.key_fragments:
            player.key_fragments.append("key_fragment_3")
            player.completed_quests.append("Màn 3 hoàn thành")
            
        return state

    def check_initial_dialogue(self, dialog_ui):
        if not self.dialogue_triggered:
            self.dialogue_triggered = True
            dialog_ui.start_dialogue(
                self.blacksmith.name,
                self.blacksmith.get_dialogue("l3_intro"),
                self.blacksmith.color
            )

    def add_custom_lights(self):
        # Ice crystals light
        for cx, cy in self.crystals:
            self.lighting.add_light((cx, cy), 30, (0, 180, 255), 50)
            
        # Fireplaces safe zone light source
        for f in self.fireplaces:
            self.lighting.add_light((f["x"], f["y"]), f["r"], (255, 120, 30), 180)

    def draw(self, surface, player):
        # Let base draw background gradient, grids, neon glaciers/walls, lighting onto self.map_surface and blit to surface
        super().draw(surface, player)
        
        cam_x = self.camera_offset_x
        cam_y = self.camera_offset_y
        
        # Draw translucent crystal glaciers
        for g_rect in self.glaciers:
            # Translate position
            screen_x = g_rect.x - cam_x
            screen_y = g_rect.y - cam_y
            
            # Only draw if visible on screen
            if -g_rect.width <= screen_x <= 1280 and -g_rect.height <= screen_y <= 720:
                g_surf = pygame.Surface(g_rect.size, pygame.SRCALPHA)
                pygame.draw.rect(g_surf, (140, 215, 255, 170), (0, 0, g_rect.width, g_rect.height), border_radius=10)
                pygame.draw.rect(g_surf, (220, 245, 255, 220), (0, 0, g_rect.width, g_rect.height), 2, border_radius=10) # White shine edge
                pygame.draw.line(g_surf, (255, 255, 255, 180), (0, 0), (g_rect.width, g_rect.height), 1)
                surface.blit(g_surf, (screen_x, screen_y))
            
        # Generate icicles decorations at borders dynamically across the map
        icicles = []
        for x in range(150, self.W, 300):
            icicles.append([(x, 0), (x + 30, 45 + int(math.sin(x) * 15)), (x + 60, 0)])
        for x in range(300, self.W, 400):
            icicles.append([(x, self.H), (x + 40, self.H - 60 - int(math.cos(x) * 15)), (x + 80, self.H)])
            
        for poly in icicles:
            screen_poly = [(pt[0] - cam_x, pt[1] - cam_y) for pt in poly]
            # Check if any point is visible
            if any(0 <= pt[0] <= 1280 and 0 <= pt[1] <= 720 for pt in screen_poly):
                pygame.draw.polygon(surface, (12, 35, 60), screen_poly)
                pygame.draw.polygon(surface, (0, 200, 255), screen_poly, 1) # Neon cyan border
            
        time_ms = pygame.time.get_ticks()

        # 1. Glowing Ice Crystals (shining blue/white diamonds) on the ground
        for cx, cy in self.crystals:
            screen_cx = cx - cam_x
            screen_cy = cy - cam_y
            if 0 <= screen_cx <= 1280 and 0 <= screen_cy <= 720:
                pulse = int(math.sin(time_ms * 0.007 + cx) * 2)
                points = [
                    (screen_cx, screen_cy - 8 - pulse),
                    (screen_cx + 6 + pulse, screen_cy),
                    (screen_cx, screen_cy + 8 + pulse),
                    (screen_cx - 6 - pulse, screen_cy)
                ]
                pygame.draw.polygon(surface, (200, 240, 255), points)
                pygame.draw.polygon(surface, (0, 180, 255), points, 1)

        # 2. Frosty Wind gusts
        for i in range(3):
            wy = 150 + i * 180 + int(math.sin(time_ms * 0.001 + i * 50) * 10)
            screen_wy = wy - cam_y
            wx = int((time_ms * 0.08 + i * 400) % (self.W + 200)) - 100
            screen_wx = wx - cam_x
            if -100 <= screen_wx <= 1280 and 0 <= screen_wy <= 720:
                pygame.draw.line(surface, (230, 245, 255, 40), (screen_wx, screen_wy), (screen_wx + 100, screen_wy), 1)

        # Draw fireplaces with animations
        for f in self.fireplaces:
            screen_fx = f["x"] - cam_x
            screen_fy = f["y"] - cam_y
            
            # Check visibility
            if -f["r"] <= screen_fx <= 1280 + f["r"] and -f["r"] <= screen_fy <= 720 + f["r"]:
                # Outer warm circle glow
                glow = pygame.Surface((f["r"]*2, f["r"]*2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 100, 0, 30), (f["r"], f["r"]), f["r"])
                surface.blit(glow, (screen_fx - f["r"], screen_fy - f["r"]))
                
                # Fire center animation
                pulse = int(math.sin(time_ms * 0.015) * 3)
                pygame.draw.circle(surface, (255, 150, 0), (screen_fx, screen_fy), 15 + pulse)
                pygame.draw.circle(surface, (255, 255, 0), (screen_fx, screen_fy), 8 + pulse // 2)
                pygame.draw.circle(surface, (120, 80, 40), (screen_fx, screen_fy), 20, 3) # Wood logs
