import pygame
import math
from core.settings import *

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 240 # Pixels per second (frame-rate independent)
        self.radius = 14
        self.color = (0, 255, 200) # Neon cyan-green
        self.swing_arc_timer = 0.0
        self.swing_arc_dir = (1, 0)
        self.damage_flash_timer = 0.0
        
        # Load generated vibrant player sprite from local project directory
        sprite_path = r"anh/anh giao dien/nhân vật chính.png"
        try:
            raw_img = pygame.image.load(sprite_path).convert_alpha()
            size = int(self.radius * 2.5)
            self.image = pygame.transform.scale(raw_img, (size, size))
        except Exception as e:
            print(f"Failed to load generated player sprite: {e}")
            self.image = None
            
        # Survival stats
        self.max_health = 100
        self.health = 100
        
        self.max_hunger = 100
        self.hunger = 100
        
        self.max_thirst = 100
        self.thirst = 100
        
        self.max_stamina = 100
        self.stamina = 100
        
        self.temperature = 37.0  # Normal temperature
        self.target_temp = 37.0
        
        # Inventory: list of dictionaries or Item objects
        # Format: {"id": "wood", "name": "Gỗ", "count": 5, "type": "resource"}
        self.inventory = []
        self.max_slots = 20
        
        self.equipped_weapon = None  # None, "crude_weapon", "metal_weapon", "ultimate_weapon"
        self.equipped_armor = None   # None, "heat_armor"
        self.gold = 1000
        
        # Narrative progression keys
        self.key_fragments = [] # 1, 2, 3, 4, 5
        self.active_quests = []
        self.completed_quests = []
        self.current_quest = None
        self.autopilot = False
        self.ai_algorithm = "BFS"
        
    def update(self, keys, walls, dt, env_temp=37.0):
        # Move controls
        dx, dy = 0, 0
        base_speed = 320 if self.equipped_weapon == "wave_sword" else self.speed
        running = keys[pygame.K_LSHIFT] and self.stamina > 10
        current_speed = base_speed * 1.6 if running else base_speed
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= current_speed * dt
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += current_speed * dt
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= current_speed * dt
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += current_speed * dt
            
        # Diagonal speed normalize
        if dx != 0 and dy != 0:
            dx *= 0.707
            dy *= 0.707
            
        # Track facing direction if player is moving
        if dx != 0 or dy != 0:
            dist = math.hypot(dx, dy)
            self.swing_arc_dir = (dx / dist, dy / dist)
            
        # Update swing and damage flash timers
        if getattr(self, 'swing_arc_timer', 0.0) > 0:
            self.swing_arc_timer = max(0.0, self.swing_arc_timer - dt)
            
        if getattr(self, 'damage_flash_timer', 0.0) > 0:
            self.damage_flash_timer = max(0.0, self.damage_flash_timer - dt)
            
        # Stamina consumption
        if running and (dx != 0 or dy != 0):
            self.stamina = max(0, self.stamina - 20 * dt)
        else:
            recovery_rate = 24 if self.equipped_weapon == "wave_sword" else 12
            self.stamina = min(self.max_stamina, self.stamina + recovery_rate * dt)
            
        # Apply movement with wall collisions
        self.x += dx
        px_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
        for w in walls:
            if px_rect.colliderect(w):
                if dx > 0:
                    self.x = w.left - self.radius
                elif dx < 0:
                    self.x = w.right + self.radius
                px_rect.x = self.x - self.radius
                
        self.y += dy
        py_rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)
        for w in walls:
            if py_rect.colliderect(w):
                if dy > 0:
                    self.y = w.top - self.radius
                elif dy < 0:
                    self.y = w.bottom + self.radius
                py_rect.y = self.y - self.radius
                
        # Survival decay
        # Hunger decreases by 0.5/sec
        self.hunger = max(0, self.hunger - 0.4 * dt)
        # Thirst decreases by 0.7/sec
        self.thirst = max(0, self.thirst - 0.6 * dt)
        
        # Temperature adjustment
        # If wearing heat armor, reduce environmental heat effect
        self.target_temp = env_temp
        if self.equipped_armor == "heat_armor" and env_temp > 37.0:
            self.target_temp = 37.0 + (env_temp - 37.0) * 0.2
            
        # Smoothly drift temp
        self.temperature += (self.target_temp - self.temperature) * 0.1 * dt
        
        # Starvation and dehydration damage (disabled)
        # if self.hunger <= 0 or self.thirst <= 0:
        #     if not getattr(self, 'autopilot', False):
        #         self.health = max(0, self.health - 2 * dt)
        #         self.damage_flash_timer = 0.15
            
        # Temp damage (disabled)
        # if self.temperature > 41.0 or self.temperature < 32.0:
        #     if not getattr(self, 'autopilot', False):
        #         self.health = max(0, self.health - 4 * dt)
        #         self.damage_flash_timer = 0.15
            
        # Armor passives (Titan Tech Armor regenerates 2 HP per second)
        if self.equipped_armor == "titan_armor" and self.health > 0:
            self.health = min(self.max_health, self.health + 2 * dt)
            
        if getattr(self, 'autopilot', False):
            self.health = self.max_health
            self.hunger = self.max_hunger
            self.thirst = self.max_thirst
            
    def draw(self, surface):
        # Draw damage flash red aura if hit
        if getattr(self, 'damage_flash_timer', 0.0) > 0:
            # Pulsing red circle around player
            pygame.draw.circle(surface, (255, 50, 50, 100), (int(self.x), int(self.y)), self.radius + 6)
            
        # Draw combat slash arc
        if getattr(self, 'swing_arc_timer', 0.0) > 0:
            cx, cy = int(self.x), int(self.y)
            s_dx, s_dy = getattr(self, 'swing_arc_dir', (1, 0))
            
            if self.equipped_weapon == "glock_pistol":
                # Glock draws a straight gold laser beam!
                progress = (0.15 - self.swing_arc_timer) / 0.15
                laser_len = 135
                end_x = cx + s_dx * laser_len
                end_y = cy + s_dy * laser_len
                
                # Draw neon glow line
                pygame.draw.line(surface, (255, 200, 0), (cx, cy), (int(end_x), int(end_y)), 3)
                pygame.draw.line(surface, (255, 255, 255), (cx, cy), (int(end_x), int(end_y)), 1)
                
                # Laser impact sparks
                if progress > 0.8:
                    pygame.draw.circle(surface, (255, 255, 0), (int(end_x), int(end_y)), 6)
            else:
                base_angle = math.atan2(-s_dy, s_dx)
                
                # Slash color based on equipped weapon
                color = (240, 240, 255)
                if self.equipped_weapon == "crude_weapon":
                    color = (200, 180, 140)
                elif self.equipped_weapon == "metal_weapon":
                    color = (0, 255, 255)
                elif self.equipped_weapon == "ultimate_weapon":
                    color = (255, 120, 0)
                elif self.equipped_weapon == "dark_dreadblade":
                    color = (255, 20, 20)
                elif self.equipped_weapon == "wave_sword":
                    color = (0, 255, 200)
                elif self.equipped_weapon == "tidal_dagger":
                    color = (0, 180, 255)
                elif self.equipped_weapon == "steel_shuriken":
                    color = (170, 180, 190)
                    
                progress = (0.15 - self.swing_arc_timer) / 0.15
                sweep_angle = (progress - 0.5) * (math.pi * 0.8)
                arc_radius = self.radius + 20
                
                # Render a trail of smaller circles representing the neon blade path
                for i in range(-3, 4):
                    angle = base_angle + sweep_angle + i * 0.08
                    ax = cx + math.cos(angle) * arc_radius
                    ay = cy - math.sin(angle) * arc_radius
                    
                    # Draw main slash trail point
                    pygame.draw.circle(surface, color, (int(ax), int(ay)), 3)
                
        if hasattr(self, 'image') and self.image:
            rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(self.image, rect)
        else:
            # Draw player character body fallback
            pygame.draw.circle(surface, (20, 20, 30), (int(self.x), int(self.y)), self.radius + 2)
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
            
            # Draw head / eyes
            pygame.draw.circle(surface, (255, 220, 180), (int(self.x), int(self.y) - 3), 6)
            # Draw hair / goggles
            pygame.draw.rect(surface, (50, 50, 50), (int(self.x) - 5, int(self.y) - 6, 10, 3), border_radius=1)
            
            # Backpack representation
            pygame.draw.rect(surface, (100, 70, 40), (int(self.x) - 8, int(self.y) + 4, 16, 8), border_radius=2)
        
        # Weapon represented as a glowing dot on player
        if self.equipped_weapon == "crude_weapon":
            pygame.draw.line(surface, (200, 180, 140), (self.x + 8, self.y - 2), (self.x + 16, self.y - 10), 3)
        elif self.equipped_weapon == "metal_weapon":
            pygame.draw.line(surface, (200, 200, 220), (self.x + 8, self.y - 2), (self.x + 18, self.y - 12), 3)
            pygame.draw.circle(surface, (0, 200, 255), (int(self.x + 18), int(self.y - 12)), 2)
        elif self.equipped_weapon == "ultimate_weapon":
            pygame.draw.line(surface, (255, 100, 0), (self.x + 8, self.y - 2), (self.x + 20, self.y - 14), 4)
            pygame.draw.circle(surface, (255, 255, 0), (int(self.x + 20), int(self.y - 14)), 3)
        elif self.equipped_weapon == "steel_shuriken":
            # Spinning silver star
            time_ms = pygame.time.get_ticks()
            angle = (time_ms * 0.01) % (2 * math.pi)
            cx, cy = self.x + 10, self.y - 4
            for i in range(4):
                sa = angle + i * (math.pi / 2)
                sx = cx + math.cos(sa) * 8
                sy = cy + math.sin(sa) * 8
                pygame.draw.line(surface, (170, 180, 190), (cx, cy), (sx, sy), 2)
            pygame.draw.circle(surface, (220, 220, 225), (int(cx), int(cy)), 3)
        elif self.equipped_weapon == "tidal_dagger":
            # Slender cyan curved blade
            cx, cy = self.x + 8, self.y - 2
            pygame.draw.line(surface, (0, 150, 255), (cx, cy), (cx + 8, cy - 8), 3)
            pygame.draw.line(surface, (0, 255, 255), (cx + 8, cy - 8), (cx + 12, cy - 10), 2)
            pygame.draw.circle(surface, (0, 255, 255), (int(cx), int(cy)), 2)
        elif self.equipped_weapon == "wave_sword":
            # Long glowing sea-blue hilted sword
            cx, cy = self.x + 8, self.y - 2
            pygame.draw.line(surface, (0, 190, 255), (cx, cy), (cx + 14, cy - 14), 4)
            pygame.draw.line(surface, (0, 255, 200), (cx + 2, cy - 2), (cx + 16, cy - 16), 2)
            pygame.draw.circle(surface, (0, 255, 200), (int(cx), int(cy)), 3)
        elif self.equipped_weapon == "glock_pistol":
            # Dark gray handgun barrel
            cx, cy = self.x + 8, self.y - 2
            pygame.draw.rect(surface, (60, 65, 75), (cx, cy - 4, 12, 5), border_radius=1)
            pygame.draw.rect(surface, (40, 45, 55), (cx, cy - 1, 4, 8), border_radius=1)
            pygame.draw.circle(surface, (255, 100, 0), (int(cx + 12), int(cy - 2)), 2)
        elif self.equipped_weapon == "submachine_gun":
            # SMG compact gun on player
            cx, cy = self.x + 8, self.y - 2
            # Main receiver
            pygame.draw.rect(surface, (45, 48, 55), (cx, cy - 5, 16, 6), border_radius=1)
            # Barrel
            pygame.draw.rect(surface, (70, 75, 85), (cx + 16, cy - 4, 8, 3), border_radius=1)
            # Clip / Magazine (curved style)
            points = [(cx + 8, cy + 1), (cx + 11, cy + 1), (cx + 9, cy + 8), (cx + 6, cy + 8)]
            pygame.draw.polygon(surface, (25, 27, 30), points)
            # Stock (wooden style)
            pygame.draw.rect(surface, (120, 75, 40), (cx - 6, cy - 5, 6, 4), border_radius=1)
            # Muzzle dot
            pygame.draw.circle(surface, (0, 255, 200), (int(cx + 24), int(cy - 2.5)), 2)
        elif self.equipped_weapon == "dark_dreadblade":
            # Large dark broadsword with red glowing edges
            cx, cy = self.x + 8, self.y - 2
            pygame.draw.line(surface, (30, 20, 25), (cx, cy), (cx + 16, cy - 16), 5)
            pygame.draw.line(surface, (180, 20, 50), (cx - 1, cy + 1), (cx + 18, cy - 18), 2)
            pygame.draw.line(surface, (255, 0, 0), (cx + 1, cy - 1), (cx + 17, cy - 17), 1)
            pygame.draw.circle(surface, (255, 0, 0), (int(cx), int(cy)), 3)

    def add_item(self, item_id, name, count=1, item_type="resource"):
        # Check if already in inventory
        added = False
        for item in self.inventory:
            if item["id"] == item_id:
                item["count"] += count
                added = True
                break
        if not added:
            # If new item, check capacity
            if len(self.inventory) < self.max_slots:
                self.inventory.append({"id": item_id, "name": name, "count": count, "type": item_type})
                added = True
        if added:
            # Track level quest items collected in real-time starting from 0
            if self.current_quest and "collected" in self.current_quest:
                if item_id in self.current_quest["collected"]:
                    self.current_quest["collected"][item_id] += count
            self.update_quest_progress_string()
            return True
        return False
        
    def remove_item(self, item_id, count=1):
        for item in self.inventory:
            if item["id"] == item_id:
                if item["count"] >= count:
                    item["count"] -= count
                    if item["count"] == 0:
                        self.inventory.remove(item)
                    self.update_quest_progress_string()
                    return True
        return False

    def count_item(self, item_id):
        for item in self.inventory:
            if item["id"] == item_id:
                return item["count"]
        return 0

    def set_hub_quest(self):
        num_keys = len(self.key_fragments)
        if num_keys == 0:
            self.current_quest = {
                "id": "hub_quest_l1",
                "desc": "Vào Rừng hoang gặp Người Dẫn Đường",
                "type": "explore"
            }
        elif num_keys == 1:
            self.current_quest = {
                "id": "hub_quest_l2",
                "desc": "Vào Sa Mạc gặp Thầy Thuốc",
                "type": "explore"
            }
        elif num_keys == 2:
            self.current_quest = {
                "id": "hub_quest_l3",
                "desc": "Vào Núi Băng gặp Thợ Rèn",
                "type": "explore"
            }
        elif num_keys == 3:
            self.current_quest = {
                "id": "hub_quest_l4",
                "desc": "Vào Thành Cổ gặp Nhập Hiền Triết",
                "type": "explore"
            }
        elif num_keys >= 4:
            self.current_quest = {
                "id": "hub_quest_l5",
                "desc": "Tiến vào Hang ổ tiêu diệt Rồng lửa!",
                "type": "explore"
            }
        self.update_quest_progress_string()

    def update_quest_progress_string(self):
        if not self.current_quest:
            self.active_quests = []
            return
        
        quest_id = self.current_quest.get("id")
        if quest_id == "l1_main_quest":
            collected = self.current_quest.get("collected", {})
            wood_count = min(10, collected.get("wood", 0))
            stone_count = min(10, collected.get("stone", 0))
            new_str = f"Thu thập Gỗ & Đá (Gỗ: {wood_count}/10, Đá: {stone_count}/10)"
        elif quest_id == "l2_main_quest":
            collected = self.current_quest.get("collected", {})
            hide_count = min(10, collected.get("hide", 0))
            bone_count = min(10, collected.get("bone", 0))
            new_str = f"Thu thập Da & Xương (Da: {hide_count}/10, Xương: {bone_count}/10)"
        elif quest_id == "l3_main_quest":
            collected = self.current_quest.get("collected", {})
            ore_count = min(10, collected.get("ore", 0))
            coal_count = min(10, collected.get("coal", 0))
            new_str = f"Thu thập Sắt & Than (Sắt: {ore_count}/10, Than: {coal_count}/10)"
        elif quest_id == "l4_main_quest":
            collected = self.current_quest.get("collected", {})
            has_key = min(1, collected.get("key_fragment_4", 0))
            new_str = f"Tìm Chìa khóa 4 ({has_key}/1)"
        elif quest_id == "l5_main_quest":
            new_str = "Tiêu diệt Rồng lửa!"
        else:
            desc = self.current_quest.get("desc", "")
            if self.current_quest.get("type") == "collect":
                count = self.count_item(self.current_quest["target_id"])
                count = min(count, self.current_quest["required"])
                new_str = f"{desc} ({count}/{self.current_quest['required']})"
            elif self.current_quest.get("type") == "kill":
                count = self.current_quest.get("count", 0)
                new_str = f"{desc} ({count}/{self.current_quest['required']})"
            else:
                new_str = desc
                
        self.active_quests = [new_str]

    def on_kill_monster(self, monster_type):
        if self.current_quest and self.current_quest["type"] == "kill":
            if self.current_quest["target_id"] == monster_type:
                if self.current_quest.get("count", 0) < self.current_quest["required"]:
                    self.current_quest["count"] = self.current_quest.get("count", 0) + 1
                    self.update_quest_progress_string()

