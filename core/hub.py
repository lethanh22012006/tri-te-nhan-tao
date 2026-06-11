import pygame
import os
import math
from entities.npc import NPC
from bh_shared import LightingSystem
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_neon_rect, draw_vertical_gradient

class HubScene:
    def __init__(self, screen_w, screen_h):
        self.W = screen_w
        self.H = screen_h
        
        # Load premium background image
        bg_path = "assets/hub_bg.png"
        self.bg = None
        if os.path.exists(bg_path):
            try:
                raw_bg = pygame.image.load(bg_path)
                self.bg = pygame.transform.scale(raw_bg, (screen_w, screen_h))
            except Exception as e:
                print("Lỗi khi tải ảnh nền hub:", e)
                
        # Fireplace position (from background)
        self.fireplace_pos = (screen_w // 2, screen_h // 2 - 50)
        
        # NPCs positions in the wooden cabin
        self.blacksmith = NPC(220, 480, "blacksmith", "Thợ Rèn", (255, 150, 0))
        self.healer = NPC(760, 540, "healer", "Thầy Thuốc", (255, 100, 100))
        self.sage = NPC(1100, 540, "sage", "Nhà Hiền Triết", (200, 100, 255))
        
        self.npcs = [self.blacksmith, self.healer, self.sage]
        for npc in self.npcs:
            npc.setup_dialogues()
            npc.trigger_radius = 80 # Easier interaction range
            
        # Hub boundaries
        self.walls = [
            pygame.Rect(0, 0, self.W, 420), # Top wall / fireplace
            pygame.Rect(0, 0, 40, self.H),  # Left wall
            pygame.Rect(0, 525, self.W, self.H - 525), # Bottom wall (restricts player above the bottom UI bar)
            pygame.Rect(self.W - 40, 0, 40, self.H), # Right wall
            pygame.Rect(600, 480, 200, 100), # Table obstacle
            pygame.Rect(180, 450, 150, 80) # Anvil obstacle
        ]
        
        # Shop counter / vendor stall
        self.shop_rect = pygame.Rect(70, 360, 170, 120)
        self.walls.append(self.shop_rect)
        
        # 5 portal doors
        self.doors = [
            {"rect": pygame.Rect(180, 80, 120, 40), "level_idx": 1, "name": "Rừng Hoang", "req_frag": 0, "col": (50, 220, 50)},
            {"rect": pygame.Rect(380, 80, 120, 40), "level_idx": 2, "name": "Sa Mạc", "req_frag": 1, "col": (255, 150, 50)},
            {"rect": pygame.Rect(580, 80, 120, 40), "level_idx": 3, "name": "Núi Băng", "req_frag": 2, "col": (150, 220, 255)},
            {"rect": pygame.Rect(780, 80, 120, 40), "level_idx": 4, "name": "Thành Cổ", "req_frag": 3, "col": (200, 100, 255)},
            {"rect": pygame.Rect(980, 80, 120, 40), "level_idx": 5, "name": "Hang Rồng", "req_frag": 4, "col": (255, 50, 50)}
        ]
        
        # Lighting System
        self.lighting = LightingSystem(self.W, self.H)

    def update(self, player, keys, dt, events=None):
        # Update player within hub walls
        player.update(keys, self.walls, dt, 37.0) # Hub is comfortable 37.0
        
        # Regenerate player health in the cozy hub
        player.health = min(player.max_health, player.health + 5 * dt)
        player.hunger = min(player.max_hunger, player.hunger + 2 * dt)
        player.thirst = min(player.max_thirst, player.thirst + 2 * dt)
        
        # Check mouse clicks for doors and shop
        if events:
            for ev in events:
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    mpos = ev.pos
                    if self.shop_rect.collidepoint(mpos) and self.shop_rect.inflate(40, 40).collidepoint(player.x, player.y):
                        return "open_shop"
                    for door in self.doors:
                        if door["rect"].collidepoint(mpos):
                            if len(player.key_fragments) >= door["req_frag"]:
                                return f"load_level_{door['level_idx']}"
                
        return "hub"

    def draw(self, surface, player):
        # Background
        if self.bg:
            surface.blit(self.bg, (0, 0))
        else:
            # Wood brown/cabin dark gradient background
            draw_vertical_gradient(surface, (30, 22, 14), (12, 8, 4))
            
        # Draw boundaries/walls (Invisible in-game for a clean, immersive look)
        # We keep the collisions active, but don't draw ugly debug rectangles over the background art.
            
        # Draw portals/doors with glassmorphic look
        font = load_inter_font(14)
        mpos = pygame.mouse.get_pos()
        for door in self.doors:
            unlocked = len(player.key_fragments) >= door["req_frag"]
            col = door["col"] if unlocked else (100, 100, 110)
            
            hover = door["rect"].collidepoint(mpos)
            
            # Create a glassmorphic surface
            glass = pygame.Surface(door["rect"].size, pygame.SRCALPHA)
            
            # Fill background with glass look
            if unlocked:
                bg_alpha = 180 if hover else 100
                pygame.draw.rect(glass, (15, 20, 35, bg_alpha), (0, 0, door["rect"].width, door["rect"].height), border_radius=8)
                border_col = col
                border_w = 2 if hover else 1
            else:
                pygame.draw.rect(glass, (10, 10, 15, 140), (0, 0, door["rect"].width, door["rect"].height), border_radius=8)
                border_col = (70, 70, 80)
                border_w = 1
                
            # Draw glow border on the glass surface
            pygame.draw.rect(glass, border_col, (0, 0, door["rect"].width, door["rect"].height), border_w, border_radius=8)
            surface.blit(glass, door["rect"].topleft)
            
            # Label
            lbl = font.render(door["name"] if unlocked else "KHOÁ", True, C_WHITE if unlocked else (150, 150, 150))
            l_rect = lbl.get_rect(center=door["rect"].center)
            surface.blit(lbl, l_rect)
            
        # Visual representation of shop banner removed to show clean background art.
        # Player can still interact with self.shop_rect table collision by clicking.
        
        # Draw interaction prompts for NPCs
        prompt_font = load_inter_font(15)
        for npc in self.npcs:
            dist = math.hypot(npc.x - player.x, npc.y - player.y)
            if dist < npc.trigger_radius:
                pulse = int(math.sin(pygame.time.get_ticks() * 0.01) * 3)
                
                # Draw a small indicator triangle pointing down to the NPC
                pygame.draw.polygon(surface, (255, 220, 0), [
                    (npc.x, npc.y - 45 + pulse),
                    (npc.x - 6, npc.y - 53 + pulse),
                    (npc.x + 6, npc.y - 53 + pulse)
                ])
                
                lbl = prompt_font.render("Nhấn [E] trò chuyện", True, (255, 220, 0))
                l_rect = lbl.get_rect(center=(npc.x, npc.y - 65 + pulse))
                
                bg_rect = l_rect.inflate(12, 6)
                bg_surf = pygame.Surface(bg_rect.size, pygame.SRCALPHA)
                pygame.draw.rect(bg_surf, (15, 15, 25, 200), (0, 0, bg_rect.width, bg_rect.height), border_radius=4)
                pygame.draw.rect(bg_surf, (255, 220, 0), (0, 0, bg_rect.width, bg_rect.height), 1, border_radius=4)
                surface.blit(bg_surf, bg_rect.topleft)
                surface.blit(lbl, l_rect)
            
        # Draw player
        # player.draw(surface)
        
        # Ambient Lighting aligned with fireplace and tables in the background image
        self.lighting.clear_lights()
        # 1. Forge / blacksmith fireplace warm orange light (Left)
        self.lighting.add_light((220, 420), 240, (255, 120, 30), 160)
        # 2. Alchemist potion table green light (Center-Right)
        self.lighting.add_light((680, 520), 160, (50, 255, 100), 100)
        # 3. Sage mystical book purple light (Far Right)
        self.lighting.add_light((1100, 520), 160, (200, 100, 255), 100)
        
        # Player vision glow
        self.lighting.add_light((int(player.x), int(player.y)), 160, (0, 255, 220), 90)
        
        # Portals glow
        for door in self.doors:
            unlocked = len(player.key_fragments) >= door["req_frag"]
            if unlocked:
                self.lighting.add_light(door["rect"].center, 80, door["col"], 100)
                
        self.lighting.draw(surface, ambient_darkness=80)
