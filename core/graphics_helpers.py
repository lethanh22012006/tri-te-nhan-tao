import pygame
import math
import random
import os
from collections import Counter

# Theme Palettes
THEME_PALETTES = {
    "forest": {"top": (12, 35, 12), "bottom": (3, 12, 3), "wall": (8, 24, 12), "edge": (57, 255, 20)},
    "desert": {"top": (50, 38, 20), "bottom": (22, 14, 8), "wall": (95, 72, 35), "edge": (255, 180, 60)},
    "ice":    {"top": (10, 32, 58), "bottom": (3, 10, 24), "wall": (25, 45, 75), "edge": (120, 220, 255)},
    "ruins":  {"top": (32, 16, 48), "bottom": (12, 5, 20), "wall": (60, 40, 70), "edge": (220, 100, 255)},
    "lava":   {"top": (75, 15, 8),  "bottom": (28, 4, 0),  "wall": (110, 35, 15), "edge": (255, 80, 0)},
}

def draw_vertical_gradient(surface, top_color, bottom_color):
    """Draws a vertical gradient background on the surface."""
    w, h = surface.get_size()
    # To optimize, we can draw line by line or use a scaled surface
    grad_surf = pygame.Surface((1, h))
    for y in range(h):
        # Linear interpolation
        t = y / h
        r = int(top_color[0] * (1 - t) + bottom_color[0] * t)
        g = int(top_color[1] * (1 - t) + bottom_color[1] * t)
        b = int(top_color[2] * (1 - t) + bottom_color[2] * t)
        grad_surf.set_at((0, y), (r, g, b))
    
    # Scale to full surface size
    pygame.transform.scale(grad_surf, (w, h), surface)

def draw_neon_rect(surface, rect, base_color, edge_color, border_width=2, corner_radius=6):
    """Draws a solid rect with a glowing neon border."""
    # Draw inner solid rect
    pygame.draw.rect(surface, base_color, rect, border_radius=corner_radius)
    
    # Draw glowing border (multiple passes for glow effect)
    # 1. Outer faint glow
    glow_color = (*edge_color, 80) if len(edge_color) == 3 else edge_color
    glow_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(glow_surf, glow_color, (0, 0, rect.width, rect.height), border_width + 2, border_radius=corner_radius)
    surface.blit(glow_surf, rect.topleft)
    
    # 2. Main bright edge
    pygame.draw.rect(surface, edge_color, rect, border_width, border_radius=corner_radius)

class Particle:
    def __init__(self, x, y, dx, dy, color, size, lifespan, shape="circle"):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.color = color
        self.size = size
        self.max_lifespan = lifespan
        self.lifespan = lifespan
        self.shape = shape

    def update(self, dt):
        self.x += self.dx * dt
        self.y += self.dy * dt
        self.lifespan -= dt

    def draw(self, surface):
        if self.lifespan <= 0:
            return
        
        # Calculate fade alpha
        alpha = int(255 * (self.lifespan / self.max_lifespan))
        if alpha <= 0:
            return
            
        color_with_alpha = (*self.color, alpha) if len(self.color) == 3 else (self.color[0], self.color[1], self.color[2], alpha)
        
        # Draw soft glowing particle
        p_surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        if self.shape == "circle":
            pygame.draw.circle(p_surf, color_with_alpha, (self.size, self.size), self.size)
        elif self.shape == "square":
            pygame.draw.rect(p_surf, color_with_alpha, (0, 0, self.size * 2, self.size * 2))
        elif self.shape == "leaf":
            # Leaf shape (ellipse or diamond)
            pygame.draw.ellipse(p_surf, color_with_alpha, (0, int(self.size * 0.5), self.size * 2, self.size))
            
        surface.blit(p_surf, (int(self.x - self.size), int(self.y - self.size)))

class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.max_particles = 120

    def add_particle(self, x, y, dx, dy, color, size, lifespan, shape="circle"):
        if len(self.particles) < self.max_particles:
            self.particles.append(Particle(x, y, dx, dy, color, size, lifespan, shape))

    def update(self, dt):
        for p in self.particles[:]:
            p.update(dt)
            if p.lifespan <= 0:
                self.particles.remove(p)

    def draw(self, surface):
        for p in self.particles:
            p.draw(surface)

    def clear(self):
        self.particles.clear()

def load_image_transparent(path, size=None, tolerance=40):
    """Load an image and remove a solid background (detected from corners / near-white)."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    ext = os.path.splitext(path)[1].lower()
    if ext == ".png":
        try:
            surf = pygame.image.load(path).convert_alpha()
            if size:
                surf = pygame.transform.smoothscale(surf, size)
            return surf
        except Exception:
            pass

    try:
        from PIL import Image

        im = Image.open(path).convert("RGBA")
        w, h = im.size
        corner_samples = [
            im.getpixel((0, 0)),
            im.getpixel((w - 1, 0)),
            im.getpixel((0, h - 1)),
            im.getpixel((w - 1, h - 1)),
        ]
        bg = Counter(sample[:3] for sample in corner_samples).most_common(1)[0][0]

        pixels = im.load()
        for y in range(h):
            for x in range(w):
                r, g, b, _a = pixels[x, y]
                near_bg = max(abs(r - bg[0]), abs(g - bg[1]), abs(b - bg[2])) <= tolerance
                near_white = r >= 245 and g >= 245 and b >= 245
                if near_bg or near_white:
                    pixels[x, y] = (r, g, b, 0)

        if size:
            im = im.resize(size, Image.Resampling.LANCZOS)
        surf = pygame.image.frombytes(im.tobytes(), im.size, "RGBA").convert_alpha()
        return surf
    except Exception:
        img = pygame.image.load(path).convert()
        bg = img.get_at((0, 0))
        img.set_colorkey(bg)
        surf = img.convert_alpha()
        if size:
            surf = pygame.transform.smoothscale(surf, size)
        return surf


# Global Font Cache
_font_cache = {}

def load_inter_font(size):
    """Loads a sans-serif font, using Roboto-Regular.ttf as primary to support full Vietnamese unicode."""
    global _font_cache
    if size in _font_cache:
        return _font_cache[size]
        
    # Check bundled Roboto font file first (guarantees perfect Vietnamese Unicode support)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for folder in ["assets", os.path.join(base_dir, "assets")]:
        font_path = os.path.join(folder, "Roboto-Regular.ttf")
        if os.path.exists(font_path):
            try:
                font = pygame.font.Font(font_path, size)
                _font_cache[size] = font
                return font
            except Exception:
                pass

    # Fallback to system fonts if the font file is missing
    font_names = ["Segoe UI", "Arial", "Tahoma", "Calibri", "sans-serif"]
    font = None
    for name in font_names:
        try:
            font = pygame.font.SysFont(name, size)
            if font:
                break
        except Exception:
            continue
            
    if not font:
        font = pygame.font.Font(None, size)
        
    _font_cache[size] = font
    return font
