import pygame
import math
from bh_shared import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 5
        self.radius = 12
        self.color = C_NEON_CYAN
        self.path = []
        self.health = 100
        self.noise = 0

    def update(self, keys, walls):
        moving = False
        dx, dy = 0, 0
        
        if self.path:
            target = self.path[0]
            dx_p = target[0] - self.x
            dy_p = target[1] - self.y
            dist_p = math.hypot(dx_p, dy_p)
            if dist_p < self.speed:
                self.x, self.y = target
                self.path.pop(0)
            else:
                dx, dy = (dx_p / dist_p) * self.speed, (dy_p / dist_p) * self.speed
                moving = True
        else:
            if keys[pygame.K_w] or keys[pygame.K_UP]: dy -= self.speed; moving = True
            if keys[pygame.K_s] or keys[pygame.K_DOWN]: dy += self.speed; moving = True
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: dx -= self.speed; moving = True
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += self.speed; moving = True
            if dx != 0 and dy != 0: dx *= 0.707; dy *= 0.707

        if moving:
            self.x += dx
            rx = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if rx.colliderect(w):
                    if dx > 0: self.x = w.left - self.radius
                    elif dx < 0: self.x = w.right + self.radius
            self.y += dy
            ry = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if ry.colliderect(w):
                    if dy > 0: self.y = w.top - self.radius
                    elif dy < 0: self.y = w.bottom + self.radius
            self.noise = min(100, self.noise + 2)
        else:
            self.noise = max(0, self.noise - 1)

    def draw(self, surface):
        # Vẽ thân nhân vật (Body)
        pygame.draw.circle(surface, (30, 30, 50), (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius - 2)
        
        # Vẽ Ba lô (Backpack - Đặc trưng của Infiltrator)
        pygame.draw.rect(surface, (20, 20, 30), (int(self.x) - 8, int(self.y) - 4, 16, 12), border_radius=2)
        
        # Vẽ Đầu (Head)
        pygame.draw.circle(surface, (255, 200, 150), (int(self.x), int(self.y) - 4), 6)
        
        # Vẽ Tai nghe/Kính (Cyber goggles)
        pygame.draw.rect(surface, self.color, (int(self.x) - 5, int(self.y) - 6, 10, 3), border_radius=1)

        if self.path and len(self.path) > 1:
            pygame.draw.lines(surface, (C_NEON_GREEN[0], C_NEON_GREEN[1], C_NEON_GREEN[2], 100), False, [(int(p[0]), int(p[1])) for p in self.path], 1)

class Guard:
    def __init__(self, x, y, waypoints, vision_range=300):
        self.x = x
        self.y = y
        self.speed = 2.0
        self.waypoints = waypoints
        self.current_wp = 0
        self.angle = 0
        self.vision_range = vision_range
        self.color = C_NEON_RED

    def update(self):
        if not self.waypoints: return
        target = self.waypoints[self.current_wp]
        dx, dy = target[0]-self.x, target[1]-self.y
        d = math.hypot(dx, dy)
        if d < 5: self.current_wp = (self.current_wp + 1) % len(self.waypoints)
        else:
            self.x += (dx/d)*self.speed; self.y += (dy/d)*self.speed
            self.angle = math.degrees(math.atan2(-dy, dx))
            if self.angle < 0: self.angle += 360

    def draw(self, surface):
        # Vẽ thân lính (Body)
        pygame.draw.circle(surface, (40, 40, 40), (int(self.x), int(self.y)), 14)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 12)
        
        # Vẽ Giáp vai (Shoulder pads)
        pygame.draw.rect(surface, (60, 60, 70), (int(self.x)-15, int(self.y)-5, 30, 10), border_radius=3)
        
        # Vẽ Mũ bảo hiểm (Helmet)
        pygame.draw.circle(surface, (20, 20, 25), (int(self.x), int(self.y)), 8)
        
        # Vẽ Đèn pin (Flashlight hand)
        rad = math.radians(self.angle)
        hand_x = self.x + math.cos(rad) * 12
        hand_y = self.y - math.sin(rad) * 12
        pygame.draw.circle(surface, (100, 100, 100), (int(hand_x), int(hand_y)), 5)
        pygame.draw.circle(surface, (255, 255, 200), (int(hand_x), int(hand_y)), 3)

    def check_detect(self, px, py, walls):
        if point_in_cone((px, py), (self.x, self.y), self.angle-30, self.angle+30, self.vision_range):
            p1, p2 = (self.x, self.y), (px, py)
            for w in walls:
                if w.clipline(p1, p2): return False
            return True
        return False

class Camera:
    def __init__(self, x, y, start_angle, end_angle, speed):
        self.x, self.y = x, y
        self.angle = start_angle
        self.start, self.end = start_angle, end_angle
        self.speed, self.dir = speed, 1
        self.vision_range = 250

    def update(self):
        self.angle += self.speed * self.dir
        if self.angle >= self.end or self.angle <= self.start: self.dir *= -1

    def draw(self, surface):
        pygame.draw.circle(surface, C_GRAY, (int(self.x), int(self.y)), 6)

    def check_detect(self, px, py, walls):
        if point_in_cone((px, py), (self.x, self.y), self.angle-20, self.angle+20, self.vision_range):
            p1, p2 = (self.x, self.y), (px, py)
            for w in walls:
                if w.clipline(p1, p2): return False
            return True
        return False

class RobotGuard(Guard):
    def __init__(self, x, y, waypoints):
        super().__init__(x, y, waypoints, vision_range=400)
        self.speed = 3.5
        self.color = C_NEON_CYAN

    def draw(self, surface):
        # Vẽ Robot (Mechanical 2D look)
        # Khung chính
        pygame.draw.rect(surface, (40, 40, 50), (int(self.x)-15, int(self.y)-15, 30, 30), border_radius=5)
        pygame.draw.rect(surface, self.color, (int(self.x)-12, int(self.y)-12, 24, 24), border_radius=4)
        
        # Mắt cảm biến (Sensor eye)
        rad = math.radians(self.angle)
        eye_x = self.x + math.cos(rad) * 8
        eye_y = self.y - math.sin(rad) * 8
        pygame.draw.circle(surface, C_NEON_RED, (int(eye_x), int(eye_y)), 4)
        
        # Chi tiết máy móc
        pygame.draw.rect(surface, (20, 20, 30), (int(self.x)-10, int(self.y)+4, 20, 4))
        pygame.draw.rect(surface, C_WHITE, (int(self.x)-6, int(self.y)-6, 12, 12), 1)
