import pygame
import random
import math
from entities.item import Item

class ResourceNode:
    def __init__(self, x, y, node_type):
        self.x = x
        self.y = y
        self.type = node_type
        self.active = True
        
        # Node properties
        if node_type == "tree":
            self.max_health = 3
            self.health = 3
            self.radius = 20
            self.color = (34, 139, 34) # Forest Green
            self.drop_id = "wood"
            self.drop_name = "Gỗ Rừng"
        elif node_type == "rock":
            self.max_health = 4
            self.health = 4
            self.radius = 16
            self.color = (128, 128, 128) # Gray
            self.drop_id = "stone"
            self.drop_name = "Đá Cuội"
        elif node_type == "iron_ore":
            self.max_health = 5
            self.health = 5
            self.radius = 15
            self.color = (200, 220, 255) # Light blue/iron
            self.drop_id = "ore"
            self.drop_name = "Quặng Sắt"
        elif node_type == "coal_node":
            self.max_health = 4
            self.health = 4
            self.radius = 14
            self.color = (30, 30, 35) # Coal black
            self.drop_id = "coal"
            self.drop_name = "Than Đá"
        elif node_type == "berry_bush":
            self.max_health = 2
            self.health = 2
            self.radius = 15
            self.color = (220, 20, 60) # Crimson berry
            self.drop_id = "food"
            self.drop_name = "Quả Mọng"
        elif node_type == "herb_bush":
            self.max_health = 1
            self.health = 1
            self.radius = 12
            self.color = (50, 205, 50) # Lime herb
            self.drop_id = "herb"
            self.drop_name = "Thảo Dược"
        else:
            self.max_health = 2
            self.health = 2
            self.radius = 15
            self.color = (255, 255, 255)
            self.drop_id = "wood"
            self.drop_name = "Gỗ"
            
        self.shake_timer = 0.0

    def update(self, dt):
        if self.shake_timer > 0:
            self.shake_timer -= dt

    def take_damage(self, amount):
        if not self.active:
            return None
            
        self.health -= amount
        self.shake_timer = 0.2 # Shake for 0.2s
        
        if self.health <= 0:
            self.active = False
            # Generate dropped item
            drop_cnt = random.randint(2, 4) if self.type in ["tree", "rock"] else random.randint(1, 2)
            drops = []
            for _ in range(drop_cnt):
                rx = self.x + random.uniform(-15, 15)
                ry = self.y + random.uniform(-15, 15)
                drops.append(Item(rx, ry, self.drop_id, self.drop_name, "resource", self.color))
            return drops
        return None

    def draw(self, surface):
        if not self.active:
            return
            
        # Add visual shake offset
        ox, oy = 0, 0
        if self.shake_timer > 0:
            ox = random.uniform(-2, 2)
            oy = random.uniform(-2, 2)
            
        cx, cy = int(self.x + ox), int(self.y + oy)
        time_ms = pygame.time.get_ticks()
        
        if self.type == "tree":
            # 1. Root shadow
            pygame.draw.ellipse(surface, (15, 35, 15), (cx - 15, cy + 18, 30, 8))
            # 2. Detailed wooden trunk
            pygame.draw.rect(surface, (80, 50, 20), (cx - 4, cy, 8, 22))
            pygame.draw.rect(surface, (100, 65, 30), (cx - 2, cy, 4, 22)) # Highlight line
            pygame.draw.line(surface, (50, 30, 10), (cx - 4, cy + 4), (cx - 4, cy + 18), 1) # Bark crack
            pygame.draw.line(surface, (50, 30, 10), (cx + 3, cy + 8), (cx + 3, cy + 20), 1)
            # 3. Layered foliage with organic leaf clusters
            pygame.draw.circle(surface, (15, 75, 15), (cx, cy - 8), self.radius + 1) # Shadow base
            pygame.draw.circle(surface, (25, 110, 25), (cx, cy - 8), self.radius)
            pygame.draw.circle(surface, (34, 139, 34), (cx - 7, cy - 12), self.radius - 3)
            pygame.draw.circle(surface, (60, 180, 60), (cx + 7, cy - 10), self.radius - 3)
            pygame.draw.circle(surface, (90, 210, 90), (cx, cy - 16), self.radius - 6) # Top sun highlight
            
        elif self.type == "rock":
            # Jagged polygonal stone boulder
            pts = [(cx - 15, cy + 12), (cx - 13, cy - 6), (cx - 3, cy - 14), (cx + 10, cy - 10), (cx + 15, cy + 12)]
            # Shadow fill
            pygame.draw.polygon(surface, (80, 80, 90), pts)
            # Main color fill
            pygame.draw.polygon(surface, self.color, [(cx - 13, cy + 10), (cx - 11, cy - 4), (cx - 2, cy - 12), (cx + 8, cy - 8), (cx + 13, cy + 10)])
            # Highlight facets
            pygame.draw.polygon(surface, (155, 155, 165), [(cx - 2, cy - 12), (cx + 8, cy - 8), (cx + 3, cy - 1), (cx - 2, cy - 4)])
            # Crack lines
            pygame.draw.line(surface, (70, 70, 80), (cx - 5, cy - 4), (cx - 10, cy + 6), 2)
            pygame.draw.line(surface, (70, 70, 80), (cx + 2, cy - 2), (cx + 8, cy + 8), 1)
            
        elif self.type == "iron_ore":
            # Jagged iron boulder
            pts = [(cx - 13, cy + 10), (cx - 10, cy - 8), (cx + 8, cy - 10), (cx + 13, cy + 10)]
            pygame.draw.polygon(surface, (90, 90, 100), pts) # Base stone
            pygame.draw.polygon(surface, (115, 115, 125), [(cx - 11, cy + 8), (cx - 8, cy - 6), (cx + 6, cy - 8), (cx + 11, cy + 8)])
            
            # Iron veins
            pygame.draw.line(surface, (200, 220, 255), (cx - 8, cy - 2), (cx + 8, cy + 2), 2)
            
            # Shiny iron crystals
            pygame.draw.circle(surface, self.color, (cx - 4, cy - 4), 4)
            pygame.draw.circle(surface, self.color, (cx + 5, cy + 3), 3)
            
            # Sparkling star highlights (+ shape) pulsing
            if (time_ms // 300) % 2 == 0:
                pygame.draw.line(surface, (255, 255, 255), (cx - 4, cy - 8), (cx - 4, cy), 1)
                pygame.draw.line(surface, (255, 255, 255), (cx - 8, cy - 4), (cx, cy - 4), 1)
                pygame.draw.line(surface, (255, 255, 255), (cx + 5, cy), (cx + 5, cy + 6), 1)
                pygame.draw.line(surface, (255, 255, 255), (cx + 2, cy + 3), (cx + 8, cy + 3), 1)
            else:
                pygame.draw.circle(surface, (255, 255, 255), (cx - 4, cy - 4), 1)
                pygame.draw.circle(surface, (255, 255, 255), (cx + 5, cy + 3), 1)
                
        elif self.type == "coal_node":
            # Sharp coal crystals
            pts = [(cx - 11, cy + 9), (cx - 6, cy - 8), (cx + 6, cy - 7), (cx + 11, cy + 9)]
            pygame.draw.polygon(surface, (25, 25, 28), pts)
            pygame.draw.polygon(surface, self.color, [(cx - 9, cy + 7), (cx - 5, cy - 6), (cx + 5, cy - 5), (cx + 9, cy + 7)])
            
            # Anthracite crystal facet highlights
            pygame.draw.line(surface, (70, 70, 75), (cx - 5, cy - 6), (cx, cy + 2), 2)
            pygame.draw.line(surface, (70, 70, 75), (cx + 5, cy - 5), (cx - 2, cy + 4), 1)
            
            # Small white sparkle dots pulsing over time
            sparkle_pos = [(cx - 5, cy - 2), (cx + 4, cy - 4), (cx + 2, cy + 5)]
            active_sparkle = (time_ms // 200) % len(sparkle_pos)
            pygame.draw.circle(surface, (255, 255, 255), sparkle_pos[active_sparkle], 1)
            
        elif self.type == "berry_bush":
            # Multi-layered green bush lobes
            pygame.draw.circle(surface, (20, 100, 20), (cx, cy), self.radius)
            pygame.draw.circle(surface, (34, 139, 34), (cx - 6, cy - 3), self.radius - 3)
            pygame.draw.circle(surface, (50, 160, 50), (cx + 6, cy - 2), self.radius - 4)
            pygame.draw.circle(surface, (80, 200, 80), (cx, cy - 6), self.radius - 6)
            
            # Glowing ripe berries (with highlight dot & shadow)
            berry_coords = [(cx - 7, cy - 5), (cx + 6, cy + 1), (cx + 1, cy - 8), (cx - 2, cy + 5)]
            for bx, by in berry_coords:
                # Shadow ring
                pygame.draw.circle(surface, (80, 0, 10), (bx, by), 4)
                # Crimson body
                pygame.draw.circle(surface, self.color, (bx, by), 3)
                # Highlight dot
                pygame.draw.circle(surface, (255, 255, 255), (bx - 1, by - 1), 1)
                
        elif self.type == "herb_bush":
            # Spreading organic fern leaves with veins
            leaf_angles = [0, 45, 90, 135, 180, 225, 270, 315]
            for angle_deg in leaf_angles:
                angle = math.radians(angle_deg + int(math.sin(time_ms * 0.005 + angle_deg) * 5))
                lx = cx + int(math.cos(angle) * 11)
                ly = cy + int(math.sin(angle) * 11)
                # Leaf shape
                pygame.draw.line(surface, (34, 139, 34), (cx, cy), (lx, ly), 3)
                pygame.draw.line(surface, self.color, (cx, cy), (lx, ly), 1) # Vein highlight
            # Small delicate purple herb flower in center
            pygame.draw.circle(surface, (255, 215, 0), (cx, cy), 3) # Golden core
            for offset_angle in range(0, 360, 72):
                rad = math.radians(offset_angle)
                px = cx + int(math.cos(rad) * 4)
                py = cy + int(math.sin(rad) * 4)
                pygame.draw.circle(surface, (186, 85, 211), (px, py), 2) # Purple petal
