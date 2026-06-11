import pygame
import math
import random
from core.settings import *

class Monster:
    def __init__(self, x, y, m_type):
        self.x = x
        self.y = y
        self.type = m_type
        self.active = True
        
        # Configure variables depending on monster type
        if m_type == "wolf":
            self.max_health = 30
            self.health = 30
            self.speed = 2.8
            self.radius = 12
            self.color = (130, 130, 140)
            self.damage = 15  # contact damage per second
            self.detect_range = 300
        elif m_type == "snake":
            self.max_health = 15
            self.health = 15
            self.speed = 0.5
            self.radius = 8
            self.color = (50, 180, 50)
            self.damage = 10
            self.detect_range = 150
            self.stealth = True
        elif m_type == "scorpion":
            self.max_health = 40
            self.health = 40
            self.speed = 2.0
            self.radius = 11
            self.color = (180, 100, 30)
            self.damage = 20
            self.detect_range = 220
        elif m_type == "sand_monster":
            self.max_health = 60
            self.health = 60
            self.speed = 1.5
            self.radius = 15
            self.color = (210, 180, 120)
            self.damage = 25
            self.detect_range = 180
        elif m_type == "yeti_boss":
            self.max_health = 800
            self.health = 800
            self.speed = 1.2
            self.radius = 30
            self.color = (230, 240, 255)
            self.damage = 35
            self.detect_range = 400
        elif m_type == "yeti_minion":
            self.max_health = 50
            self.health = 50
            self.speed = 1.6
            self.radius = 14
            self.color = (200, 220, 240)
            self.damage = 20
            self.detect_range = 250
        elif m_type == "skeleton":
            self.max_health = 60
            self.health = 60
            self.speed = 1.6
            self.radius = 12
            self.color = (220, 220, 200)
            self.damage = 22
            self.detect_range = 250
        elif m_type == "death_knight":
            self.max_health = 120
            self.health = 120
            self.speed = 1.3
            self.radius = 18
            self.color = (60, 30, 80)
            self.damage = 30
            self.detect_range = 300
        elif m_type == "fire_dragon":
            self.max_health = 2000
            self.health = 2000
            self.speed = 1.0
            self.radius = 60
            self.color = (255, 60, 0)
            self.damage = 50
            self.detect_range = 1000
        elif m_type == "boss_level_1":
            self.max_health = 150
            self.health = 150
            self.speed = 1.6
            self.radius = 25
            self.color = (0, 200, 100)
            self.damage = 20
            self.detect_range = 350
        elif m_type == "boss_level_2":
            self.max_health = 300
            self.health = 300
            self.speed = 1.4
            self.radius = 30
            self.color = (230, 180, 50)
            self.damage = 25
            self.detect_range = 400
        elif m_type == "boss_level_4":
            self.max_health = 500
            self.health = 500
            self.speed = 1.5
            self.radius = 32
            self.color = (150, 50, 200)
            self.damage = 30
            self.detect_range = 400
        else:
            self.max_health = 20
            self.health = 20
            self.speed = 1.5
            self.radius = 10
            self.color = (255, 0, 0)
            self.damage = 10
            self.detect_range = 150
            
        self.wander_timer = 0
        self.target_x, self.target_y = x, y
        self.damage_flash_timer = 0.0
        self.slow_timer = 0.0
        
        # Fireball attacks for Bosses
        self.fireballs = []
        self.attack_cooldown = 0.0
        
        self.path = None
        self.path_timer = 0.0
        
        # Laser attacks for fire_dragon
        self.laser_timer = 0.0
        self.laser_target = (0, 0)

        # Sprite loading
        sprite_map = {
            "wolf": r"assets/Quái_vật/quái con màn 1.png",
            "snake": r"assets/Quái_vật/quái con màn 1.png",
            "scorpion": r"assets/Quái_vật/quái con màn 2.png",
            "sand_monster": r"assets/Quái_vật/quái con màn 2.png",
            "yeti_minion": r"assets/Quái_vật/quái con màn 3.png",
            "skeleton": r"assets/Quái_vật/quái con màn 4.png",
            "death_knight": r"assets/Quái_vật/quái con màn 4.png",
            "boss_level_1": r"assets/Quái_vật/Boss màn 1.png",
            "boss_level_2": r"assets/Quái_vật/Boss màn 2.png",
            "yeti_boss": r"assets/Quái_vật/Boss màn 3.png",
            "boss_level_4": r"assets/Quái_vật/Boss màn 4.png",
            "fire_dragon": r"assets/Quái_vật/Boss màn 5.png"
        }
        
        self.image = None
        if m_type in sprite_map:
            try:
                raw_img = pygame.image.load(sprite_map[m_type]).convert_alpha()
                size = int(self.radius * 2.8)
                self.image = pygame.transform.scale(raw_img, (size, size))
            except Exception as e:
                print(f"Failed to load sprite for {m_type}: {e}")

    def update(self, player, walls, dt, theme=None):
        if not self.active:
            return
            
        # Fireballs update
        for fb in self.fireballs[:]:
            fb['x'] += fb['dx'] * 350 * dt
            fb['y'] += fb['dy'] * 350 * dt
            # Collision with walls (optimized using cached grid coordinates)
            from bh_shared import get_blocked_cells
            blocked_cells = get_blocked_cells(walls, 32)
            hit_wall = False
            p_gx1 = int((fb['x'] - 4) // 32)
            p_gx2 = int((fb['x'] + 4) // 32)
            p_gy1 = int((fb['y'] - 4) // 32)
            p_gy2 = int((fb['y'] + 4) // 32)
            for gx in range(p_gx1, p_gx2 + 1):
                for gy in range(p_gy1, p_gy2 + 1):
                    if (gx, gy) in blocked_cells:
                        hit_wall = True
                        break
                if hit_wall:
                    break
            if hit_wall:
                self.fireballs.remove(fb)
                continue
                
            # Distance from player
            dist_p = math.hypot(fb['x'] - player.x, fb['y'] - player.y)
            if dist_p < player.radius + 4:
                dmg = fb['damage']
                if player.equipped_armor == "titan_armor":
                    dmg *= 0.2
                elif player.equipped_armor == "royal_helmet":
                    dmg *= 0.5
                elif player.equipped_armor == "heat_armor":
                    dmg *= 0.8
                if getattr(player, 'autopilot', False):
                    dmg *= 0.1  # 90% damage reduction for autopilot
                player.health = max(0, player.health - dmg)
                player.damage_flash_timer = 0.25 # Projectile damage flash
                self.fireballs.remove(fb)
                
        # Cooldown update
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
            
        # Damage flash update
        if getattr(self, 'damage_flash_timer', 0.0) > 0:
            self.damage_flash_timer = max(0.0, self.damage_flash_timer - dt)
            
        # Slow timer update
        if getattr(self, 'slow_timer', 0.0) > 0:
            self.slow_timer = max(0.0, self.slow_timer - dt)

        # Pathfinding timer update
        if hasattr(self, 'path_timer') and self.path_timer > 0:
            self.path_timer -= dt

        # Distance to player
        dx_p = player.x - self.x
        dy_p = player.y - self.y
        dist_to_p = math.hypot(dx_p, dy_p)
        
        current_speed = self.speed * 0.5 if getattr(self, 'slow_timer', 0.0) > 0.0 else self.speed

        # Update laser timer
        if hasattr(self, 'laser_timer') and self.laser_timer > 0:
            self.laser_timer -= dt
            
            # Helper to calculate distance from point to segment
            def dist_to_segment(p, a, b):
                ab = (b[0] - a[0], b[1] - a[1])
                ap = (p[0] - a[0], p[1] - a[1])
                ab_len_sq = ab[0]**2 + ab[1]**2
                if ab_len_sq == 0:
                    return math.hypot(ap[0], ap[1])
                t = max(0.0, min(1.0, (ap[0] * ab[0] + ap[1] * ab[1]) / ab_len_sq))
                closest = (a[0] + t * ab[0], a[1] + t * ab[1])
                return math.hypot(p[0] - closest[0], p[1] - closest[1])
                
            if dist_to_segment((player.x, player.y), (self.x, self.y), self.laser_target) < player.radius + 12:
                dmg = 60 * dt
                if player.equipped_armor == "titan_armor":
                    dmg *= 0.2
                elif player.equipped_armor == "royal_helmet":
                    dmg *= 0.5
                elif player.equipped_armor == "heat_armor":
                    dmg *= 0.8
                if getattr(player, 'autopilot', False):
                    dmg *= 0.1
                player.health = max(0, player.health - dmg)
                player.damage_flash_timer = 0.15

        # Dragon behavior (Boss logic)
        if self.type == "fire_dragon":
            # Fireballs AND laser shot towards player periodically
            if dist_to_p < self.detect_range and self.attack_cooldown <= 0:
                # 1. Fire laser
                self.laser_timer = 0.8
                ldx = player.x - self.x
                ldy = player.y - self.y
                ldist = math.hypot(ldx, ldy)
                if ldist > 0:
                    self.laser_target = (self.x + (ldx / ldist) * 2000, self.y + (ldy / ldist) * 2000)
                    try:
                        from core.sound_manager import SoundManager
                        SoundManager.get_instance().play_sfx("laser")
                    except Exception:
                        pass
                
                # 2. Fire fireballs (circular spread)
                self.shoot_fireball(player)
                
                self.attack_cooldown = random.uniform(1.2, 1.8)
            # Hover / Move slowly towards player (Smooth 2D delta-time physics)
            if dist_to_p > 150:
                move_x = (dx_p / dist_to_p) * current_speed * 60 * dt
                move_y = (dy_p / dist_to_p) * current_speed * 60 * dt
                
                # Apply movement with wall collisions
                self.x += move_x
                m_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if m_rect.colliderect(w):
                        if move_x > 0 and (self.x - move_x + self.radius <= w.left + 2):
                            self.x = w.left - self.radius
                        elif move_x < 0 and (self.x - move_x - self.radius >= w.right - 2):
                            self.x = w.right + self.radius
                        m_rect.x = self.x - self.radius
                        
                self.y += move_y
                m_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
                for w in walls:
                    if m_rect.colliderect(w):
                        if move_y > 0 and (self.y - move_y + self.radius <= w.top + 2):
                            self.y = w.top - self.radius
                        elif move_y < 0 and (self.y - move_y - self.radius >= w.bottom - 2):
                            self.y = w.bottom + self.radius
                        m_rect.y = self.y - self.radius
            return
            
        # Yeti Boss fireball logic
        if self.type == "yeti_boss" and dist_to_p < self.detect_range and self.attack_cooldown <= 0:
            self.shoot_iceball(player)
            self.attack_cooldown = random.uniform(2.0, 4.0)

        # boss_level_1 shooting logic
        if self.type == "boss_level_1" and dist_to_p < self.detect_range and self.attack_cooldown <= 0:
            self.shoot_poison(player)
            self.attack_cooldown = random.uniform(2.0, 3.5)
            
        # boss_level_2 shooting logic
        if self.type == "boss_level_2" and dist_to_p < self.detect_range and self.attack_cooldown <= 0:
            self.shoot_fireball_level2(player)
            self.attack_cooldown = random.uniform(1.5, 3.0)
            
        # boss_level_4 shooting logic
        if self.type == "boss_level_4" and dist_to_p < self.detect_range and self.attack_cooldown <= 0:
            self.shoot_cursedball(player)
            self.attack_cooldown = random.uniform(1.2, 2.5)

        # Snake logic
        if self.type == "snake":
            if dist_to_p < self.detect_range:
                self.stealth = False
                if self.attack_cooldown <= 0:
                    self.shoot_poison(player)
                    self.attack_cooldown = random.uniform(1.5, 2.5)
            else:
                self.stealth = True

        # Basic AI: Wander vs Chase (with DFS when close to player)
        # Monsters in all levels must chase immediately when inside the player's 320px vision.
        if dist_to_p < 320:
            if theme in ["forest", "desert", "ice", "ruins"]:
                # Initialize path attributes if not present
                if not hasattr(self, 'path'):
                    self.path = None
                if not hasattr(self, 'path_timer'):
                    self.path_timer = 0.0
                
                # Recalculate path if needed
                need_recalc = False
                if not self.path or len(self.path) < 2:
                    need_recalc = True
                elif self.path_timer <= 0:
                    need_recalc = True
                
                if need_recalc:
                    from bh_shared import find_path_dfs, find_path_astar
                    max_x = 2000
                    max_y = 1500
                    if walls:
                        max_x = max(w.right for w in walls)
                        max_y = max(w.bottom for w in walls)
                    
                    cell_size = 64 if theme == "ruins" else 32
                    grid_w = int(max_x // cell_size) + 1
                    grid_h = int(max_y // cell_size) + 1
                    
                    # Recalculate path with A* for shortest/most natural chase path
                    path = find_path_astar((self.x, self.y), (player.x, player.y), grid_w, grid_h, walls, cell_size)
                    
                    self.path = path
                    if path is None:
                        self.path_timer = 0.5  # Failure cooldown
                    else:
                        self.path_timer = random.uniform(0.3, 0.5)
                
                # Pop reached nodes
                cell_size = 64 if theme == "ruins" else 32
                pop_threshold = 24 if cell_size == 64 else 16
                if self.path and len(self.path) > 1:
                    next_node = self.path[1]
                    dist_to_next = math.hypot(self.x - next_node[0], self.y - next_node[1])
                    if dist_to_next < pop_threshold:
                        self.path.pop(0)
                
                # Set target coordinates
                if self.path and len(self.path) > 1:
                    self.target_x, self.target_y = self.path[1][0], self.path[1][1]
                else:
                    self.target_x, self.target_y = player.x, player.y
            else:
                # Level 5 (lava) or other: chase player in straight line without pathfinding (lag-free!)
                self.target_x, self.target_y = player.x, player.y
                self.path = None
                
            move_speed = current_speed
        else:
            # Clear path if player is too far
            self.path = None
            
            # Standard wander/chase AI
            if dist_to_p < self.detect_range:
                # Chase player in straight line
                self.target_x, self.target_y = player.x, player.y
                move_speed = current_speed
            else:
                # Wander randomly
                self.wander_timer -= dt
                if self.wander_timer <= 0:
                    self.target_x = self.x + random.uniform(-100, 100)
                    self.target_y = self.y + random.uniform(-100, 100)
                    self.wander_timer = random.uniform(2.0, 5.0)
                move_speed = current_speed * 0.5
            
        # Move towards target (Smooth 2D delta-time physics)
        dx_t = self.target_x - self.x
        dy_t = self.target_y - self.y
        dist_t = math.hypot(dx_t, dy_t)
        
        if dist_t > 5:
            move_x = (dx_t / dist_t) * move_speed * 60 * dt
            move_y = (dy_t / dist_t) * move_speed * 60 * dt
            
            # Simple collision with walls
            self.x += move_x
            m_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if m_rect.colliderect(w):
                    if move_x > 0 and (self.x - move_x + self.radius <= w.left + 2):
                        self.x = w.left - self.radius
                    elif move_x < 0 and (self.x - move_x - self.radius >= w.right - 2):
                        self.x = w.right + self.radius
                    m_rect.x = self.x - self.radius
                    
            self.y += move_y
            m_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
            for w in walls:
                if m_rect.colliderect(w):
                    if move_y > 0 and (self.y - move_y + self.radius <= w.top + 2):
                        self.y = w.top - self.radius
                    elif move_y < 0 and (self.y - move_y - self.radius >= w.bottom - 2):
                        self.y = w.bottom + self.radius
                    m_rect.y = self.y - self.radius
                    
        # Apply damage to player on touch
        if dist_to_p < player.radius + self.radius:
            # Apply defense if player has armor
            raw_dmg = self.damage * dt
            if player.equipped_armor == "titan_armor":
                raw_dmg *= 0.2
            elif player.equipped_armor == "royal_helmet":
                raw_dmg *= 0.5
            elif player.equipped_armor == "heat_armor":
                raw_dmg *= 0.8
            if getattr(player, 'autopilot', False):
                raw_dmg *= 0.1  # 90% contact damage reduction for autopilot
            player.health = max(0, player.health - raw_dmg)
            player.damage_flash_timer = 0.15

    def shoot_fireball(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            main_angle = math.atan2(dy, dx)
            # 60-way spread circular pattern
            for i in range(60):
                angle_rad = main_angle + math.radians(i * (360.0 / 60.0))
                self.fireballs.append({
                    'x': self.x,
                    'y': self.y,
                    'dx': math.cos(angle_rad),
                    'dy': math.sin(angle_rad),
                    'damage': 30,
                    'color': (255, 60, 0)
                })
            
    def shoot_iceball(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.fireballs.append({
                'x': self.x,
                'y': self.y,
                'dx': dx / dist,
                'dy': dy / dist,
                'damage': 15,
                'color': (150, 220, 255)
            })

    def shoot_poison(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.fireballs.append({
                'x': self.x,
                'y': self.y,
                'dx': dx / dist,
                'dy': dy / dist,
                'damage': 10,
                'color': (138, 43, 226) # Purple poison
            })

    def shoot_fireball_level2(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            main_angle = math.atan2(dy, dx)
            for angle_offset in [-0.2, 0, 0.2]:
                self.fireballs.append({
                    'x': self.x,
                    'y': self.y,
                    'dx': math.cos(main_angle + angle_offset),
                    'dy': math.sin(main_angle + angle_offset),
                    'damage': 20,
                    'color': (255, 140, 0)
                })

    def shoot_cursedball(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.fireballs.append({
                'x': self.x,
                'y': self.y,
                'dx': dx / dist,
                'dy': dy / dist,
                'damage': 25,
                'color': (186, 85, 211)
            })

    def take_damage(self, amount):
        self.health -= amount
        self.damage_flash_timer = 0.15 # Flash red on hit!
        if self.health <= 0:
            self.active = False
            return self.get_drops()
        return None
        
    def get_drops(self):
        # Returns item definitions to drop
        # Format: (item_id, item_name, count, type, color)
        if self.type == "wolf":
            return [("food", "Thịt Sói", 2, "consumable", (255, 80, 80)),
                    ("hide", "Da Sói", 1, "resource", (180, 120, 80)),
                    ("gold", "Vàng", random.randint(5, 15), "gold", (255, 215, 0))]
        elif self.type == "snake":
            return [("herb", "Thảo Dược", 2, "resource", (50, 200, 50)),
                    ("gold", "Vàng", random.randint(5, 15), "gold", (255, 215, 0))]
        elif self.type == "scorpion" or self.type == "sand_monster":
            gold_amt = random.randint(10, 20)
            return [("bone", "Xương Thú", random.randint(1, 3), "resource", (240, 240, 240)),
                    ("hide", "Da Sần Sùi", random.randint(1, 2), "resource", (150, 100, 70)),
                    ("gold", "Vàng", gold_amt, "gold", (255, 215, 0))]
        elif self.type == "yeti_boss":
            return [("coal", "Than Đá", 5, "resource", (40, 40, 45)),
                    ("key_fragment_3", "Mảnh Chìa Khóa 3", 1, "key", (255, 215, 0)),
                    ("gold", "Vàng", random.randint(100, 200), "gold", (255, 215, 0))]
        elif self.type == "yeti_minion":
            return [("coal", "Than Đá", 1, "resource", (40, 40, 45)),
                    ("stone", "Đá Núi", 2, "resource", (140, 140, 150)),
                    ("gold", "Vàng", random.randint(15, 25), "gold", (255, 215, 0))]
        elif self.type == "skeleton" or self.type == "death_knight":
            # Key fragment 4 drops from Cursed ruins bosses/enemies
            drops = [("ore", "Quặng Sắt", random.randint(1, 2), "resource", (200, 220, 255)),
                     ("gold", "Vàng", random.randint(20, 40), "gold", (255, 215, 0))]
            if random.random() < 0.25:
                drops.append(("key_fragment_4", "Mảnh Chìa Khóa 4", 1, "key", (255, 215, 0)))
            return drops
        elif self.type == "boss_level_1":
            return [("wood", "Gỗ Cổ Thụ", 5, "resource", (139, 69, 19)),
                    ("key_fragment_1", "Mảnh Chìa Khóa 1", 1, "key", (255, 215, 0)),
                    ("gold", "Vàng", random.randint(50, 100), "gold", (255, 215, 0))]
        elif self.type == "boss_level_2":
            return [("water", "Nước Thánh", 3, "resource", (0, 191, 255)),
                    ("key_fragment_2", "Mảnh Chìa Khóa 2", 1, "key", (255, 215, 0)),
                    ("gold", "Vàng", random.randint(80, 150), "gold", (255, 215, 0))]
        elif self.type == "boss_level_4":
            return [("ore", "Quặng Hắc Kim", 5, "resource", (75, 0, 130)),
                    ("key_fragment_4", "Mảnh Chìa Khóa 4", 1, "key", (255, 215, 0)),
                    ("gold", "Vàng", random.randint(150, 300), "gold", (255, 215, 0))]
        elif self.type == "fire_dragon":
            return [("gold", "Vàng", random.randint(300, 600), "gold", (255, 215, 0))]
        return []

    def draw(self, surface):
        if not self.active:
            return
            
        # Draw laser beam if active
        if self.type == "fire_dragon" and hasattr(self, 'laser_timer') and self.laser_timer > 0:
            pulse = random.randint(1, 4)
            pygame.draw.line(surface, (255, 0, 50), (int(self.x), int(self.y)), (int(self.laser_target[0]), int(self.laser_target[1])), 6 + pulse)
            pygame.draw.line(surface, (255, 255, 255), (int(self.x), int(self.y)), (int(self.laser_target[0]), int(self.laser_target[1])), 2)
            
        # Draw slowed ice blue aura
        if getattr(self, 'slow_timer', 0.0) > 0.0:
            pulse = int(math.sin(pygame.time.get_ticks() * 0.015) * 2)
            pygame.draw.circle(surface, (0, 180, 255), (int(self.x), int(self.y)), self.radius + 3 + pulse, 1)
            # Draw small icy flecks
            for i in range(3):
                angle = pygame.time.get_ticks() * 0.005 + i * 2.0
                fx = self.x + math.sin(angle) * (self.radius + 5)
                fy = self.y + math.cos(angle) * (self.radius + 5)
                pygame.draw.line(surface, (150, 230, 255), (fx - 1, fy), (fx + 1, fy), 1)
            
        time_ms = pygame.time.get_ticks()
        
        # 1. Draw fireballs/projectiles
        for fb in self.fireballs:
            pygame.draw.circle(surface, fb['color'], (int(fb['x']), int(fb['y'])), 7)
            pygame.draw.circle(surface, (255, 255, 255), (int(fb['x']), int(fb['y'])), 3)
            
        # 2. Draw monster body structure based on type
        if getattr(self, 'image', None):
            rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(self.image, rect)
        elif getattr(self, 'stealth', False):
            # Stealthy snake transparency look
            pygame.draw.circle(surface, (10, 50, 10, 80), (int(self.x), int(self.y)), self.radius, 1)
            # Faint red glowing eyes
            pygame.draw.circle(surface, (180, 0, 0), (int(self.x - 2), int(self.y - 2)), 1)
            pygame.draw.circle(surface, (180, 0, 0), (int(self.x + 2), int(self.y - 2)), 1)
            
        elif self.type == "snake":
            # Winding snake segments trail
            for offset in range(3, -1, -1):
                seg_x = self.x - offset * 4
                seg_y = self.y + int(math.sin(time_ms * 0.012 - offset * 1.0) * 4)
                pygame.draw.circle(surface, (10, 50, 10), (int(seg_x), int(seg_y)), self.radius - offset + 1)
                pygame.draw.circle(surface, (46, 175, 70) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100), (int(seg_x), int(seg_y)), self.radius - offset)
            # Head detail
            pygame.draw.circle(surface, (20, 80, 30), (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, (255, 30, 30), (int(self.x - 2), int(self.y - 2)), 2)
            pygame.draw.circle(surface, (255, 30, 30), (int(self.x + 2), int(self.y - 2)), 2)
            # Flickering tongue
            if (time_ms // 150) % 2 == 0:
                pygame.draw.line(surface, (255, 40, 40), (self.x, self.y - 1), (self.x, self.y - 7), 1)
                pygame.draw.line(surface, (255, 40, 40), (self.x, self.y - 7), (self.x - 2, self.y - 10), 1)
                pygame.draw.line(surface, (255, 40, 40), (self.x, self.y - 7), (self.x + 2, self.y - 10), 1)
                
        elif self.type == "wolf":
            # Fur head shadow
            pygame.draw.circle(surface, (20, 20, 25), (int(self.x), int(self.y)), self.radius + 2)
            # Wolf head fur
            body_col = (110, 110, 120) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            # Wolf pointed ears
            pygame.draw.polygon(surface, (80, 80, 90), [(self.x - 7, self.y - 4), (self.x - 11, self.y - 13), (self.x - 2, self.y - 7)])
            pygame.draw.polygon(surface, (80, 80, 90), [(self.x + 7, self.y - 4), (self.x + 11, self.y - 13), (self.x + 2, self.y - 7)])
            # Muzzle / snout
            pygame.draw.polygon(surface, (50, 50, 55), [(self.x - 3, self.y + 1), (self.x + 3, self.y + 1), (self.x, self.y + 10)])
            # Feral glowing eyes
            pygame.draw.circle(surface, (255, 40, 40), (int(self.x - 3), int(self.y - 3)), 2)
            pygame.draw.circle(surface, (255, 40, 40), (int(self.x + 3), int(self.y - 3)), 2)
            
        elif self.type == "scorpion":
            # Segmented tail and stinger
            tail_w = math.sin(time_ms * 0.01) * 3
            pygame.draw.line(surface, (120, 60, 15), (self.x, self.y), (self.x + tail_w, self.y - 9), 3)
            pygame.draw.circle(surface, (200, 50, 255), (int(self.x + tail_w), int(self.y - 10)), 3) # Poison bulb
            
            # Scorpion body
            body_col = (180, 100, 30) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            
            # Front curved pincers
            pygame.draw.ellipse(surface, (140, 70, 20), (self.x - 13, self.y - 7, 7, 10))
            pygame.draw.ellipse(surface, (140, 70, 20), (self.x + 6, self.y - 7, 7, 10))
            
        elif self.type == "sand_monster":
            # Spinning layered vortex of sand
            body_col = (210, 180, 120) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            for idx in range(3):
                angle = time_ms * 0.008 + idx * 1.5
                rx = self.x + math.sin(angle) * 3
                ry = self.y + idx * 4 - 6
                width = self.radius * 2 - idx * 4
                height = 7
                col = (
                    max(0, body_col[0] - idx * 30),
                    max(0, body_col[1] - idx * 25),
                    max(0, body_col[2] - idx * 20)
                )
                pygame.draw.ellipse(surface, col, (rx - width//2, ry - height//2, width, height))
            # Dark core glowing eyes
            pygame.draw.circle(surface, (255, 110, 0), (int(self.x - 3), int(self.y - 2)), 2)
            pygame.draw.circle(surface, (255, 110, 0), (int(self.x + 3), int(self.y - 2)), 2)
            
        elif self.type == "yeti_minion":
            # Yeti minion body
            body_col = (230, 245, 255) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, (170, 200, 220), (int(self.x), int(self.y)), self.radius + 1)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            # Horns
            pygame.draw.polygon(surface, (255, 255, 255), [(self.x - 6, self.y - 5), (self.x - 11, self.y - 12), (self.x - 3, self.y - 7)])
            pygame.draw.polygon(surface, (255, 255, 255), [(self.x + 6, self.y - 5), (self.x + 11, self.y - 12), (self.x + 3, self.y - 7)])
            # Glowing cyan eyes
            pygame.draw.circle(surface, (0, 255, 255), (int(self.x - 3), int(self.y - 1)), 2)
            pygame.draw.circle(surface, (0, 255, 255), (int(self.x + 3), int(self.y - 1)), 2)
            
        elif self.type == "yeti_boss":
            # Pulsing frost glow aura
            pulse = int(math.sin(time_ms * 0.01) * 3)
            glow_surf = pygame.Surface((self.radius * 3, self.radius * 3), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (0, 180, 255, 35), (self.radius * 1.5, self.radius * 1.5), self.radius + 7 + pulse)
            surface.blit(glow_surf, (self.x - self.radius * 1.5, self.y - self.radius * 1.5))
            
            # Massive body
            body_col = (240, 250, 255) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, (170, 200, 220), (int(self.x), int(self.y)), self.radius + 2)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            # Massive ice horns
            pygame.draw.polygon(surface, (0, 220, 255), [(self.x - 16, self.y - 8), (self.x - 26, self.y - 25), (self.x - 6, self.y - 13)])
            pygame.draw.polygon(surface, (0, 220, 255), [(self.x + 16, self.y - 8), (self.x + 26, self.y - 25), (self.x + 6, self.y - 13)])
            # Glowing cold eyes
            pygame.draw.circle(surface, (255, 0, 50), (int(self.x - 6), int(self.y - 3)), 3)
            pygame.draw.circle(surface, (255, 0, 50), (int(self.x + 6), int(self.y - 3)), 3)
            
        elif self.type == "skeleton":
            # Bony Skull structure
            body_col = (230, 230, 215) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y - 2)), 8)
            pygame.draw.rect(surface, body_col, (int(self.x) - 4, int(self.y) + 4, 8, 5), border_radius=1)
            # Teeth lines
            pygame.draw.line(surface, (30, 30, 30), (self.x - 2, self.y + 6), (self.x - 2, self.y + 8), 1)
            pygame.draw.line(surface, (30, 30, 30), (self.x, self.y + 6), (self.x, self.y + 8), 1)
            pygame.draw.line(surface, (30, 30, 30), (self.x + 2, self.y + 6), (self.x + 2, self.y + 8), 1)
            # Hollow purple magic eyes
            pygame.draw.circle(surface, (180, 50, 255), (int(self.x - 3), int(self.y - 1)), 2)
            pygame.draw.circle(surface, (180, 50, 255), (int(self.x + 3), int(self.y - 1)), 2)
            
        elif self.type == "death_knight":
            # Flowing magical cape in background
            cape_sw = math.sin(time_ms * 0.007) * 3
            pygame.draw.polygon(surface, (70, 30, 95), [(self.x - 11, self.y + 4), (self.x + 11, self.y + 4), (self.x + cape_sw, self.y + 22)])
            # Steel Helm
            body_col = (80, 80, 95) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, (30, 30, 40), (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius - 2)
            # Helm crest
            pygame.draw.polygon(surface, (255, 215, 0), [(self.x - 3, self.y - 12), (self.x + 3, self.y - 12), (self.x, self.y - 20)])
            # T-shaped glowing visor
            pygame.draw.rect(surface, (255, 0, 50), (int(self.x) - 6, int(self.y) - 3, 12, 2))
            pygame.draw.rect(surface, (255, 0, 50), (int(self.x) - 1, int(self.y) - 1, 2, 6))
            
        elif self.type == "fire_dragon":
            # Wings swaying
            wing_sw = math.sin(time_ms * 0.006) * 12
            pygame.draw.polygon(surface, (180, 20, 0), [(self.x - 15, self.y), (self.x - 65, self.y - 18 + wing_sw), (self.x - 35, self.y + 28)])
            pygame.draw.polygon(surface, (120, 10, 0), [(self.x - 15, self.y), (self.x - 55, self.y - 8 + wing_sw), (self.x - 35, self.y + 28)])
            pygame.draw.polygon(surface, (180, 20, 0), [(self.x + 15, self.y), (self.x + 65, self.y - 18 + wing_sw), (self.x + 35, self.y + 28)])
            pygame.draw.polygon(surface, (120, 10, 0), [(self.x + 15, self.y), (self.x + 55, self.y - 8 + wing_sw), (self.x + 35, self.y + 28)])
            
            # Torso body
            body_col = (200, 25, 0) if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, (90, 8, 0), (int(self.x), int(self.y)), self.radius + 3)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            
            # Bouncing tail
            tail_x = self.x + math.sin(time_ms * 0.004) * 15
            pygame.draw.line(surface, (180, 20, 0), (self.x, self.y + 35), (tail_x, self.y + 70), 7)
            pygame.draw.circle(surface, (255, 90, 0), (int(tail_x), int(self.y + 70)), 10)
            
            # Glowing lava chest core
            pulse = int(math.sin(time_ms * 0.015) * 4)
            pygame.draw.circle(surface, (255, 140, 0), (int(self.x), int(self.y + 12)), 12 + pulse)
            pygame.draw.circle(surface, (255, 230, 0), (int(self.x), int(self.y + 12)), 7 + pulse//2)
            
            # Curved horns
            pygame.draw.polygon(surface, (255, 190, 0), [(self.x - 20, self.y - 22), (self.x - 38, self.y - 50), (self.x - 10, self.y - 30)])
            pygame.draw.polygon(surface, (255, 190, 0), [(self.x + 20, self.y - 22), (self.x + 38, self.y - 50), (self.x + 10, self.y - 30)])
            # Slit eyes
            pygame.draw.polygon(surface, (255, 240, 30), [(self.x - 16, self.y - 10), (self.x - 6, self.y - 13), (self.x - 9, self.y - 6)])
            pygame.draw.polygon(surface, (255, 240, 30), [(self.x + 16, self.y - 10), (self.x + 6, self.y - 13), (self.x + 9, self.y - 6)])
            
        else:
            # Default fallback monster
            body_col = self.color if getattr(self, 'damage_flash_timer', 0) == 0 else (255, 100, 100)
            pygame.draw.circle(surface, (20, 10, 10), (int(self.x), int(self.y)), self.radius + 2)
            pygame.draw.circle(surface, body_col, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(surface, (0, 0, 0), (int(self.x - 3), int(self.y - 2)), 2)
            pygame.draw.circle(surface, (0, 0, 0), (int(self.x + 3), int(self.y - 2)), 2)

        # Health bar above monster if damaged
        if self.health < self.max_health:
            bar_w = self.radius * 2
            bar_h = 4
            pygame.draw.rect(surface, (80, 0, 0), (self.x - self.radius, self.y - self.radius - 8, bar_w, bar_h))
            pygame.draw.rect(surface, (0, 255, 0), (self.x - self.radius, self.y - self.radius - 8, bar_w * (self.health / self.max_health), bar_h))
