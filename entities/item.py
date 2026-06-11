import pygame
import math
import os

class Item:
    def __init__(self, x, y, item_id, name, item_type="resource", color=(255, 255, 255), amount=1):
        self.x = x
        self.y = y
        self.id = item_id
        self.name = name
        self.type = item_type
        self.color = color
        self.amount = amount
        self.radius = 10
        self.rect = pygame.Rect(x - self.radius, y - self.radius, self.radius*2, self.radius*2)
        self.collected = False
        self.pulse = 0.0
        
        self.image = None
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            if self.id == "wood":
                img_path = os.path.join(base_dir, "anh", "anh man 1", "vat pham 1.png")
                raw_img = pygame.image.load(img_path).convert_alpha()
                self.image = pygame.transform.scale(raw_img, (30, 30))
            elif self.id == "stone":
                img_path = os.path.join(base_dir, "anh", "anh man 1", "vat pham 2.png")
                raw_img = pygame.image.load(img_path).convert_alpha()
                self.image = pygame.transform.scale(raw_img, (30, 30))
        except:
            pass

    def update(self, dt):
        # Pulsing neon aura
        self.pulse += 5.0 * dt

    def draw(self, surface):
        if self.collected:
            return
            
        # Draw neon pulse ring
        pulse_val = int(abs(math.sin(self.pulse)) * 5) + 1
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius + pulse_val, 1)
        
        # Draw actual item icon representation
        if getattr(self, 'image', None):
            rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(self.image, rect)
        else:
            if self.id == "wood":
                # Detailed log chunk
                pygame.draw.rect(surface, (90, 60, 30), (self.x - 7, self.y - 3, 14, 7), border_radius=1)
                pygame.draw.ellipse(surface, (140, 100, 60), (self.x - 9, self.y - 3, 4, 7)) # Cut wood ring left
                pygame.draw.ellipse(surface, (90, 60, 30), (self.x + 5, self.y - 3, 4, 7)) # Cut wood ring right
                pygame.draw.line(surface, (130, 90, 50), (self.x - 5, self.y), (self.x + 4, self.y), 1) # Grain
            elif self.id == "stone":
                # Jagged gray stone shard
                pts = [(self.x - 6, self.y + 5), (self.x - 7, self.y - 2), (self.x - 1, self.y - 6), (self.x + 6, self.y - 2), (self.x + 5, self.y + 5)]
                pygame.draw.polygon(surface, (120, 120, 130), pts)
                pygame.draw.polygon(surface, (160, 160, 170), pts, 1)
                pygame.draw.line(surface, (180, 180, 190), (self.x - 1, self.y - 6), (self.x, self.y + 1), 1) # Facet line
            elif self.id == "food":
                # Juicy red berry with highlight and stem
                pygame.draw.circle(surface, (200, 20, 40), (int(self.x), int(self.y + 1)), 5)
                pygame.draw.circle(surface, (255, 255, 255), (int(self.x - 2), int(self.y - 1)), 1) # Specular highlight
                pygame.draw.line(surface, (34, 139, 34), (self.x, self.y - 4), (self.x + 3, self.y - 8), 1) # Green stem
            elif self.id == "water":
                # Translucent blue teardrop droplet
                pts = [(self.x, self.y - 7), (self.x - 5, self.y + 4), (self.x + 5, self.y + 4)]
                pygame.draw.polygon(surface, (0, 160, 240), pts)
                pygame.draw.circle(surface, (255, 255, 255), (int(self.x - 1), int(self.y + 1)), 1)
            elif self.id == "herb":
                # Green fern leaf
                pygame.draw.ellipse(surface, (46, 180, 80), (self.x - 4, self.y - 7, 8, 14))
                pygame.draw.line(surface, (15, 80, 30), (self.x, self.y - 7), (self.x, self.y + 7), 1)
                pygame.draw.line(surface, (150, 240, 180), (self.x, self.y - 2), (self.x + 3, self.y - 4), 1)
                pygame.draw.line(surface, (150, 240, 180), (self.x, self.y + 1), (self.x - 3, self.y - 1), 1)
            elif self.id == "hide":
                # Furry pelt roll
                pygame.draw.rect(surface, (160, 100, 60), (self.x - 6, self.y - 6, 12, 12), border_radius=2)
                pygame.draw.rect(surface, (190, 130, 90), (self.x - 4, self.y - 4, 8, 8), border_radius=1)
            elif self.id == "ore":
                # Sparkling silver ore lump
                pts = [(self.x - 5, self.y + 5), (self.x - 6, self.y - 3), (self.x + 1, self.y - 5), (self.x + 6, self.y + 1), (self.x + 3, self.y + 5)]
                pygame.draw.polygon(surface, (100, 110, 125), pts)
                # Shiny cyan crystal inclusion
                pygame.draw.circle(surface, (0, 255, 255), (int(self.x - 1), int(self.y - 1)), 3)
                pygame.draw.circle(surface, (255, 255, 255), (int(self.x - 2), int(self.y - 2)), 1)
            elif self.id == "coal":
                # Sharp black anthracite coal fragment
                pts = [(self.x - 5, self.y + 4), (self.x - 6, self.y - 3), (self.x + 2, self.y - 5), (self.x + 5, self.y + 3)]
                pygame.draw.polygon(surface, (20, 20, 22), pts)
                pygame.draw.polygon(surface, (40, 40, 45), pts, 1)
                pygame.draw.circle(surface, (255, 255, 255), (int(self.x + 1), int(self.y - 2)), 1)
            elif self.id == "gold" or self.type == "gold":
                # Shiny gold coin
                pygame.draw.circle(surface, (218, 165, 32), (int(self.x), int(self.y)), 6)
                pygame.draw.circle(surface, (255, 215, 0), (int(self.x), int(self.y)), 4)
            elif "key_fragment" in self.id:
                # Glowing golden artifact key fragment
                pygame.draw.rect(surface, (255, 200, 0), (self.x - 3, self.y - 6, 6, 13), border_radius=1)
                pygame.draw.circle(surface, (255, 220, 50), (int(self.x), int(self.y - 4)), 4, 1)
                pygame.draw.line(surface, (255, 200, 0), (self.x - 3, self.y + 3), (self.x - 1, self.y + 3), 2) # Key notches
                pygame.draw.line(surface, (255, 200, 0), (self.x - 3, self.y + 5), (self.x - 1, self.y + 5), 2)
            else:
                # Default drop chest
                pygame.draw.rect(surface, (139, 69, 19), (self.x - 6, self.y - 4, 12, 9), border_radius=1)
                pygame.draw.rect(surface, (218, 165, 32), (self.x - 6, self.y - 4, 12, 9), 1, border_radius=1)
