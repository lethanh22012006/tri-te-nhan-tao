import pygame
import math
import random
from core.settings import *
from entities.player import Player
from entities.monster import Monster
from entities.item import Item
from entities.npc import NPC
from entities.resource_node import ResourceNode
from bh_shared import LightingSystem
from core.graphics_helpers import THEME_PALETTES, draw_vertical_gradient, draw_neon_rect, ParticleSystem
from core.sound_manager import SoundManager

class LevelBase:
    def __init__(self, screen_w, screen_h, name):
        self.W = 2000
        self.H = 1500
        self.name = name
        self.state = "playing" # playing, clear, game_over
        self.theme = "forest"
        self.particle_system = ParticleSystem()
        self.map_surface = pygame.Surface((self.W, self.H))
        self.camera_offset_x = 0
        self.camera_offset_y = 0
        
        # Boundaries to keep player inside screen
        self.walls = [
            pygame.Rect(0, 0, self.W, 20),
            pygame.Rect(0, 0, 20, self.H),
            pygame.Rect(0, self.H - 20, self.W, 20),
            pygame.Rect(self.W - 20, 0, 20, self.H)
        ]
        
        self.items = []
        self.monsters = []
        self.npcs = []
        self.resource_nodes = []
        
        # Environmental temp (default normal)
        self.env_temp = 37.0
        
        # Lighting System
        self.lighting = LightingSystem(self.W, self.H)
        self.ambient_darkness = 40
        
        
        # Level transition door trigger
        self.exit_door = None # pygame.Rect or None
        
        # Action cooldown
        self.action_cooldown = 0.0
        
        # Projectiles shot by player
        self.player_projectiles = []

    def spawn_resource(self, item_id, name, count, color):
        for _ in range(count):
            tries = 0
            while tries < 100:
                rx = random.uniform(50, self.W - 50)
                ry = random.uniform(50, self.H - 50)
                
                # Check collision with walls
                col = False
                for w in self.walls:
                    if w.collidepoint(rx, ry):
                        col = True
                        break
                if not col:
                    self.items.append(Item(rx, ry, item_id, name, "resource", color))
                    break
                tries += 1

    def spawn_nodes(self, node_type, count):
        for _ in range(count):
            tries = 0
            while tries < 100:
                rx = random.uniform(80, self.W - 80)
                ry = random.uniform(100, self.H - 80)
                
                col = False
                for w in self.walls:
                    if w.collidepoint(rx, ry):
                        col = True
                        break
                # Don't spawn right on player or NPC positions
                if math.hypot(rx - 60, ry - 360) < 60:
                    col = True
                    
                if not col:
                    self.resource_nodes.append(ResourceNode(rx, ry, node_type))
                    break
                tries += 1

    def update(self, player, keys, dt):
        if self.state != "playing":
            return self.state
            
        prev_health = player.health
        
        # Decrement hurt sound cooldown
        if hasattr(player, "hurt_sound_cooldown") and player.hurt_sound_cooldown > 0:
            player.hurt_sound_cooldown -= dt
            
        # Update particles
        self.spawn_ambient_particles(dt)
        self.particle_system.update(dt)

        # Update action cooldown
        if self.action_cooldown > 0:
            self.action_cooldown -= dt
            
        # Update player with walls & env temp
        if getattr(player, 'autopilot', False):
            self.run_autopilot(player, dt)
        else:
            player.update(keys, self.walls, dt, self.env_temp)
            
        if player.health <= 0:
            self.state = "game_over"
            return self.state
            
        # Update resource nodes
        for node in self.resource_nodes[:]:
            node.update(dt)
            if not node.active:
                self.resource_nodes.remove(node)
                continue
                
        # Check collision with items to collect
        for item in self.items[:]:
            item.update(dt)
            p_dist = math.hypot(item.x - player.x, item.y - player.y)
            if p_dist < player.radius + item.radius:
                if item.id == "gold" or item.type == "gold":
                    amt = getattr(item, 'amount', 1)
                    player.gold += amt
                    item.collected = True
                    self.items.remove(item)
                    try:
                        SoundManager.get_instance().play_sfx("coin")
                    except Exception:
                        pass
                else:
                    if player.add_item(item.id, item.name, 1, item.type):
                        item.collected = True
                        self.items.remove(item)
                    
        # Update monsters & check attacks
        for monster in self.monsters[:]:
            monster.update(player, self.walls, dt, self.theme)
            
        # Attack action (pressed SPACE)
        if keys[pygame.K_SPACE] and self.action_cooldown <= 0:
            is_proj = player.equipped_weapon in ["glock_pistol", "submachine_gun", "steel_shuriken"]
            
            # Cooldown setup
            if player.equipped_weapon == "submachine_gun":
                self.action_cooldown = 0.1
            elif player.equipped_weapon == "glock_pistol":
                self.action_cooldown = 0.25
            elif player.equipped_weapon == "steel_shuriken":
                self.action_cooldown = 0.3
            elif player.equipped_weapon == "tidal_dagger":
                self.action_cooldown = 0.18
            else:
                self.action_cooldown = 0.35
                
            player.swing_arc_timer = 0.15
            
            # Sound effects
            if player.equipped_weapon in ["glock_pistol", "submachine_gun"]:
                SoundManager.get_instance().play_sfx("laser")
            else:
                SoundManager.get_instance().play_sfx("slash")
                
            # Firing logic for projectile weapons
            if is_proj:
                aim_dx, aim_dy = player.swing_arc_dir
                nearest_target = None
                nearest_dist = 450.0
                for m in self.monsters:
                    d = math.hypot(m.x - player.x, m.y - player.y)
                    if d < nearest_dist:
                        # Check line of sight
                        has_los = True
                        for w in self.walls:
                            if w.clipline(player.x, player.y, m.x, m.y):
                                has_los = False
                                break
                        if has_los:
                            nearest_dist = d
                            nearest_target = (m.x, m.y)
                for r in self.resource_nodes:
                    d = math.hypot(r.x - player.x, r.y - player.y)
                    if d < nearest_dist:
                        # Check line of sight
                        has_los = True
                        for w in self.walls:
                            if w.clipline(player.x, player.y, r.x, r.y):
                                has_los = False
                                break
                        if has_los:
                            nearest_dist = d
                            nearest_target = (r.x, r.y)
                if nearest_target:
                    tdx = nearest_target[0] - player.x
                    tdy = nearest_target[1] - player.y
                    tdist = math.hypot(tdx, tdy)
                    if tdist > 0:
                        aim_dx, aim_dy = tdx / tdist, tdy / tdist
                        player.swing_arc_dir = (aim_dx, aim_dy)
                        
                proj = {
                    'x': player.x,
                    'y': player.y,
                    'dx': aim_dx,
                    'dy': aim_dy,
                    'spin_angle': 0.0
                }
                if player.equipped_weapon == "submachine_gun":
                    proj.update({
                        'type': 'bullet',
                        'speed': 800.0,
                        'damage': 30,
                        'color': (0, 255, 200)
                    })
                elif player.equipped_weapon == "glock_pistol":
                    proj.update({
                        'type': 'bullet',
                        'speed': 700.0,
                        'damage': 33,
                        'color': (255, 200, 0)
                    })
                elif player.equipped_weapon == "steel_shuriken":
                    proj.update({
                        'type': 'shuriken',
                        'speed': 500.0,
                        'damage': 18,
                        'color': (170, 180, 190)
                    })
                self.player_projectiles.append(proj)
            else:
                # --------------------------------------------------
                # ORIGINAL MELEE ATTACK LOGIC (Melee weapons only)
                # --------------------------------------------------
                nearest_target = None
                nearest_dist = 999.0
                for m in self.monsters:
                    d = math.hypot(m.x - player.x, m.y - player.y)
                    if d < nearest_dist:
                        nearest_dist = d
                        nearest_target = (m.x, m.y)
                for r in self.resource_nodes:
                    d = math.hypot(r.x - player.x, r.y - player.y)
                    if d < nearest_dist:
                        nearest_dist = d
                        nearest_target = (r.x, r.y)
                if nearest_target and nearest_dist < 100:
                    tdx = nearest_target[0] - player.x
                    tdy = nearest_target[1] - player.y
                    tdist = math.hypot(tdx, tdy)
                    if tdist > 0:
                        player.swing_arc_dir = (tdx / tdist, tdy / tdist)
                
                # 1. Attack closest monster
                for monster in self.monsters[:]:
                    p_dist = math.hypot(monster.x - player.x, monster.y - player.y)
                    reach = 35
                    if p_dist < player.radius + monster.radius + reach:
                        dmg = 8
                        if player.equipped_weapon == "crude_weapon":
                            dmg = 20
                        elif player.equipped_weapon == "metal_weapon":
                            dmg = 50
                        elif player.equipped_weapon == "ultimate_weapon":
                            dmg = 120
                        elif player.equipped_weapon == "dark_dreadblade":
                            dmg = 180
                        elif player.equipped_weapon == "wave_sword":
                            dmg = 60
                        elif player.equipped_weapon == "tidal_dagger":
                            if random.random() < 0.20:
                                dmg = 70
                                for _ in range(8):
                                    self.particle_system.add_particle(monster.x, monster.y, random.uniform(-50, 50), random.uniform(-50, 50), (255, 215, 0), random.randint(2, 4), random.uniform(0.5, 1.0), "circle")
                            else:
                                dmg = 35
                                
                        # Apply hit passives
                        if player.equipped_weapon == "dark_dreadblade":
                            player.health = min(player.max_health, player.health + 10)
                            for _ in range(5):
                                self.particle_system.add_particle(player.x, player.y, random.uniform(-20, 20), random.uniform(-30, -10), (255, 50, 50), random.randint(3, 5), random.uniform(0.6, 1.2), "circle")
                            
                        drops = monster.take_damage(dmg)
                        if not monster.active:
                            self.monsters.remove(monster)
                            SoundManager.get_instance().play_sfx("monster_die")
                            if hasattr(player, "on_kill_monster"):
                                player.on_kill_monster(monster.type)
                            if drops:
                                for d_id, d_name, d_cnt, d_type, d_col in drops:
                                    if d_type == "gold":
                                        self.items.append(Item(monster.x + random.uniform(-5, 5), 
                                                               monster.y + random.uniform(-5, 5), 
                                                               d_id, f"{d_name} (+{d_cnt})", d_type, d_col, amount=d_cnt))
                                    else:
                                        for _ in range(d_cnt):
                                            self.items.append(Item(monster.x + random.uniform(-15, 15), 
                                                                   monster.y + random.uniform(-15, 15), 
                                                                   d_id, d_name, d_type, d_col))
                        break # hit one monster per attack
                        
                # 2. Gather from resource nodes
                for node in self.resource_nodes[:]:
                    n_dist = math.hypot(node.x - player.x, node.y - player.y)
                    reach_node = 30
                    if n_dist < player.radius + node.radius + reach_node:
                        dmg = 1
                        if player.equipped_weapon == "crude_weapon":
                            dmg = 2
                        elif player.equipped_weapon == "metal_weapon":
                            dmg = 3
                        elif player.equipped_weapon == "ultimate_weapon":
                            dmg = 5
                        elif player.equipped_weapon == "dark_dreadblade":
                            dmg = 8
                        elif player.equipped_weapon == "wave_sword":
                            dmg = 3
                        elif player.equipped_weapon == "tidal_dagger":
                            dmg = 2
                            
                        drops = node.take_damage(dmg)
                        if not node.active:
                            self.resource_nodes.remove(node)
                        if drops:
                            self.items.extend(drops)
                        break
                    break
        # Update player projectiles
        from bh_shared import get_blocked_cells
        blocked_cells = get_blocked_cells(self.walls, 32)
        for proj in self.player_projectiles[:]:
            if getattr(player, 'autopilot', False) and proj.get('type') in ['bullet', 'shuriken']:
                # Homing logic to shoot enemies and hit them 100% of the time (with caching)
                tgt = proj.get('target')
                if not tgt or not tgt.active:
                    closest_tgt = None
                    closest_tgt_dist = 99999.0
                    for m in self.monsters:
                        if m.active:
                            d = math.hypot(m.x - proj['x'], m.y - proj['y'])
                            if d < closest_tgt_dist:
                                closest_tgt_dist = d
                                closest_tgt = m
                    for nd in self.resource_nodes:
                        if nd.active:
                            d = math.hypot(nd.x - proj['x'], nd.y - proj['y'])
                            if d < closest_tgt_dist:
                                closest_tgt_dist = d
                                closest_tgt = nd
                    proj['target'] = closest_tgt
                    tgt = closest_tgt
                    
                if tgt and tgt.active:
                    tgt_dx = tgt.x - proj['x']
                    tgt_dy = tgt.y - proj['y']
                    tgt_dist = math.hypot(tgt_dx, tgt_dy)
                    if tgt_dist > 0:
                        proj['dx'] = tgt_dx / tgt_dist
                        proj['dy'] = tgt_dy / tgt_dist

            proj['x'] += proj['dx'] * proj['speed'] * dt
            proj['y'] += proj['dy'] * proj['speed'] * dt
            
            if proj['type'] == 'shuriken':
                proj['spin_angle'] += 15 * dt
                
            # O(1) wall collision check using cached grid coordinates
            hit_wall = False
            p_gx1 = int((proj['x'] - 4) // 32)
            p_gx2 = int((proj['x'] + 4) // 32)
            p_gy1 = int((proj['y'] - 4) // 32)
            p_gy2 = int((proj['y'] + 4) // 32)
            for gx in range(p_gx1, p_gx2 + 1):
                for gy in range(p_gy1, p_gy2 + 1):
                    if (gx, gy) in blocked_cells:
                        hit_wall = True
                        break
                if hit_wall:
                    break
            if hit_wall:
                for _ in range(3):
                    self.particle_system.add_particle(
                        proj['x'], proj['y'], 
                        random.uniform(-40, 40), random.uniform(-40, 40), 
                        proj['color'], random.randint(1, 3), 
                        random.uniform(0.2, 0.5), "circle"
                    )
                self.player_projectiles.remove(proj)
                continue
                
            hit_monster = False
            for m in self.monsters[:]:
                m_dist = math.hypot(proj['x'] - m.x, proj['y'] - m.y)
                if m_dist < m.radius + 6:
                    hit_monster = True
                    dmg = proj['damage']
                    
                    if proj['type'] == 'shuriken':
                        m.slow_timer = 3.0
                        for _ in range(6):
                            self.particle_system.add_particle(
                                m.x, m.y, 
                                random.uniform(-30, 30), random.uniform(-30, 30), 
                                (140, 210, 255), random.randint(2, 4), 
                                random.uniform(0.8, 1.5), "circle"
                            )
                    else:
                        for _ in range(4):
                            self.particle_system.add_particle(
                                m.x, m.y, 
                                random.uniform(-60, 60), random.uniform(-60, 60), 
                                proj['color'], random.randint(2, 3), 
                                random.uniform(0.3, 0.6), "circle"
                            )
                            
                    drops = m.take_damage(dmg)
                    if not m.active:
                        self.monsters.remove(m)
                        SoundManager.get_instance().play_sfx("monster_die")
                        if hasattr(player, "on_kill_monster"):
                            player.on_kill_monster(m.type)
                        if drops:
                            for d_id, d_name, d_cnt, d_type, d_col in drops:
                                if d_type == "gold":
                                    self.items.append(Item(m.x + random.uniform(-5, 5), 
                                                           m.y + random.uniform(-5, 5), 
                                                           d_id, f"{d_name} (+{d_cnt})", d_type, d_col, amount=d_cnt))
                                else:
                                    for _ in range(d_cnt):
                                        self.items.append(Item(
                                            m.x + random.uniform(-15, 15), 
                                            m.y + random.uniform(-15, 15), 
                                            d_id, d_name, d_type, d_col
                                        ))
                    break
                    
            if hit_monster:
                self.player_projectiles.remove(proj)
                continue
                
            hit_node = False
            for node in self.resource_nodes[:]:
                n_dist = math.hypot(proj['x'] - node.x, proj['y'] - node.y)
                if n_dist < node.radius + 6:
                    hit_node = True
                    dmg = 4 if proj['type'] == 'bullet' else 2
                    
                    for _ in range(4):
                        self.particle_system.add_particle(
                            node.x, node.y, 
                            random.uniform(-40, 40), random.uniform(-40, 40), 
                            proj['color'], random.randint(2, 3), 
                            random.uniform(0.3, 0.6), "circle"
                        )
                        
                    drops = node.take_damage(dmg)
                    if not node.active:
                        self.resource_nodes.remove(node)
                    if drops:
                        self.items.extend(drops)
                    break
                    
            if hit_node:
                self.player_projectiles.remove(proj)
                continue
                                
        # Check level finish trigger
        if self.exit_door and self.exit_door.collidepoint(player.x, player.y):
            self.state = "clear"
            
        # Check if player took damage
        if player.health < prev_health:
            if not hasattr(player, "hurt_sound_cooldown"):
                player.hurt_sound_cooldown = 0.0
            if player.hurt_sound_cooldown <= 0:
                SoundManager.get_instance().play_sfx("hurt")
                player.hurt_sound_cooldown = 0.7
            
        return self.state

    def spawn_ambient_particles(self, dt):
        # Forest theme -> drifting leaves
        if self.theme == "forest":
            if random.random() < 0.15:
                x = random.uniform(0, self.W)
                y = 0
                dx = random.uniform(-20, 20)
                dy = random.uniform(30, 80)
                color = random.choice([(34, 139, 34), (107, 142, 35), (46, 139, 87), (218, 165, 32)])
                self.particle_system.add_particle(x, y, dx, dy, color, random.randint(3, 6), random.uniform(4.0, 8.0), "leaf")
        elif self.theme == "desert":
            if random.random() < 0.35:
                x = 0
                y = random.uniform(0, self.H)
                dx = random.uniform(100, 250)
                dy = random.uniform(-10, 10)
                color = random.choice([(210, 180, 140), (244, 164, 96), (222, 184, 135)])
                self.particle_system.add_particle(x, y, dx, dy, color, random.randint(2, 4), random.uniform(3.0, 6.0), "circle")
        elif self.theme == "ice":
            if random.random() < 0.25:
                x = random.uniform(0, self.W)
                y = 0
                dx = random.uniform(-30, 30)
                dy = random.uniform(60, 120)
                color = random.choice([(240, 248, 255), (255, 255, 255), (173, 216, 230)])
                self.particle_system.add_particle(x, y, dx, dy, color, random.randint(2, 5), random.uniform(3.0, 7.0), "circle")
        elif self.theme == "ruins":
            if random.random() < 0.1:
                x = random.uniform(50, self.W - 50)
                y = random.uniform(50, self.H - 50)
                dx = random.uniform(-10, 10)
                dy = random.uniform(-15, -5)
                color = random.choice([(147, 112, 219), (138, 43, 226), (186, 85, 211), (75, 0, 130)])
                self.particle_system.add_particle(x, y, dx, dy, color, random.randint(2, 4), random.uniform(2.0, 4.0), "square")
        elif self.theme == "lava":
            if random.random() < 0.3:
                x = random.uniform(0, self.W)
                y = self.H
                dx = random.uniform(-15, 15)
                dy = random.uniform(-80, -30)
                color = random.choice([(255, 69, 0), (255, 140, 0), (255, 0, 0), (255, 215, 0)])
                self.particle_system.add_particle(x, y, dx, dy, color, random.randint(2, 5), random.uniform(2.0, 5.0), "circle")

    def run_autopilot(self, player, dt):
        TILE = 64 if self.theme == "ruins" else 32
        
        # --- 0. AUTO-SURVIVAL & AUTO-CRAFTING/EQUIPPING ---
        # Consume healing items if HP is low
        if player.health < 45:
            if player.count_item("herb") > 0:
                player.health = min(player.max_health, player.health + 15)
                player.remove_item("herb", 1)
                SoundManager.get_instance().play_sfx("heal" if hasattr(SoundManager.get_instance(), "play_sfx") else "potion")
            elif player.count_item("food") > 0:
                player.hunger = min(player.max_hunger, player.hunger + 35)
                player.health = min(player.max_health, player.health + 10)
                player.remove_item("food", 1)
                
        if player.hunger < 30 and player.count_item("food") > 0:
            player.hunger = min(player.max_hunger, player.hunger + 35)
            player.health = min(player.max_health, player.health + 10)
            player.remove_item("food", 1)
            
        if player.thirst < 30 and player.count_item("water") > 0:
            player.thirst = min(player.max_thirst, player.thirst + 45)
            player.remove_item("water", 1)
            
        # Auto-craft recipes to advance the game automatically!
        # 1) crude_weapon (Level 1)
        if (player.count_item("crude_weapon") == 0 and player.equipped_weapon != "crude_weapon" 
            and player.equipped_weapon != "metal_weapon" and player.equipped_weapon != "ultimate_weapon"
            and player.equipped_weapon != "glock_pistol" and player.equipped_weapon != "dark_dreadblade"
            and player.equipped_weapon != "wave_sword" and player.equipped_weapon != "tidal_dagger"):
            if player.count_item("wood") >= 10 and player.count_item("stone") >= 10:
                player.remove_item("wood", 10)
                player.remove_item("stone", 10)
                player.add_item("crude_weapon", "Vũ khí thô sơ", 1, "weapon")
                player.equipped_weapon = "crude_weapon"
                
        # 2) heat_armor (Level 2)
        if player.count_item("heat_armor") == 0 and player.equipped_armor != "heat_armor":
            if player.count_item("hide") >= 10 and player.count_item("bone") >= 10:
                player.remove_item("hide", 10)
                player.remove_item("bone", 10)
                player.add_item("heat_armor", "Giáp chống nóng", 1, "armor")
                player.equipped_armor = "heat_armor"
                
        # 3) metal_weapon (Level 3)
        if (player.count_item("metal_weapon") == 0 and player.equipped_weapon != "metal_weapon" 
            and player.equipped_weapon != "ultimate_weapon" and player.equipped_weapon != "dark_dreadblade"
            and player.equipped_weapon != "wave_sword"):
            if player.count_item("ore") >= 10 and player.count_item("coal") >= 10:
                player.remove_item("ore", 10)
                player.remove_item("coal", 10)
                player.add_item("metal_weapon", "Kiếm thép", 1, "weapon")
                player.equipped_weapon = "metal_weapon"
                
        # 4) ultimate_weapon (Level 5)
        if player.count_item("ultimate_weapon") == 0 and player.equipped_weapon != "ultimate_weapon":
            has_all_frags = True
            for frag in ["key_fragment_1", "key_fragment_2", "key_fragment_3", "key_fragment_4"]:
                if frag not in player.key_fragments and player.count_item(frag) == 0:
                    has_all_frags = False
                    break
            if has_all_frags:
                for frag in ["key_fragment_1", "key_fragment_2", "key_fragment_3", "key_fragment_4"]:
                    player.remove_item(frag, 1)
                player.add_item("ultimate_weapon", "Vũ khí tối thượng", 1, "weapon")
                player.equipped_weapon = "ultimate_weapon"
                
        # --- 1. SMART TARGET SELECTION BASED ON LEVEL ---
        targets = []
        
        # Always pick up dropped items on the ground first!
        for it in self.items:
            targets.append((it.x, it.y))
            
        if not targets:
            if self.theme == "forest":
                # Level 1: collect wood and stone, then go to door
                wood_count = sum(item['count'] for item in player.inventory if item['id'] == 'wood')
                stone_count = sum(item['count'] for item in player.inventory if item['id'] == 'stone')
                if wood_count >= 10 and stone_count >= 10:
                    if self.exit_door:
                        targets.append((self.exit_door.centerx, self.exit_door.centery))
                    else:
                        # Target boss level 1 to spawn the door
                        for m in self.monsters:
                            if m.type == "boss_level_1" and m.active:
                                targets.append((m.x, m.y))
                else:
                    for nd in self.resource_nodes:
                        if nd.type in ["tree", "rock"]:
                            targets.append((nd.x, nd.y))
                    if not targets:
                        for nd in self.resource_nodes:
                            targets.append((nd.x, nd.y))
                            
            elif self.theme == "desert":
                # Level 2: collect hide and bone from scorpions / sand monsters
                hide_count = sum(item['count'] for item in player.inventory if item['id'] == 'hide')
                bone_count = sum(item['count'] for item in player.inventory if item['id'] == 'bone')
                if "key_fragment_2" in player.key_fragments and self.exit_door:
                    targets.append((self.exit_door.centerx, self.exit_door.centery))
                elif hide_count >= 10 and bone_count >= 10:
                    if self.exit_door:
                        targets.append((self.exit_door.centerx, self.exit_door.centery))
                    else:
                        # Target boss level 2 to spawn the door
                        for m in self.monsters:
                            if m.type == "boss_level_2" and m.active:
                                targets.append((m.x, m.y))
                else:
                    # Target scorpions/sand monsters
                    for m in self.monsters:
                        if m.active:
                            targets.append((m.x, m.y))
                    if not targets:
                        for nd in self.resource_nodes:
                            targets.append((nd.x, nd.y))
                            
            elif self.theme == "ice":
                # Level 3: collect ore and coal first if they don't have metal weapon, then defeat yeti_boss
                ore_count = sum(item['count'] for item in player.inventory if item['id'] == 'ore')
                coal_count = sum(item['count'] for item in player.inventory if item['id'] == 'coal')
                has_metal = (player.equipped_weapon in ["metal_weapon", "ultimate_weapon", "dark_dreadblade", "wave_sword"] 
                             or player.count_item("metal_weapon") > 0)
                
                if "key_fragment_3" in player.key_fragments and self.exit_door:
                    targets.append((self.exit_door.centerx, self.exit_door.centery))
                elif not has_metal and (ore_count < 10 or coal_count < 10):
                    # Target resources
                    for nd in self.resource_nodes:
                        if nd.type in ["iron_ore", "coal_node"]:
                            targets.append((nd.x, nd.y))
                    if not targets:
                        for nd in self.resource_nodes:
                            targets.append((nd.x, nd.y))
                else:
                    # Target yeti_boss
                    boss = None
                    for m in self.monsters:
                        if m.type == "yeti_boss" and m.active:
                            boss = m
                            break
                    if boss:
                        targets.append((boss.x, boss.y))
                    else:
                        for m in self.monsters:
                            if m.active:
                                targets.append((m.x, m.y))
                        if not targets:
                            for nd in self.resource_nodes:
                                targets.append((nd.x, nd.y))
                                
            elif self.theme == "ruins":
                # Level 4: open chest for key_fragment_4, then exit
                if ("key_fragment_4" in player.key_fragments or player.count_item("key_fragment_4") > 0) and self.exit_door:
                    targets.append((self.exit_door.centerx, self.exit_door.centery))
                else:
                    if not getattr(self, 'chest_opened', True):
                        if hasattr(self, 'chest_rect'):
                            targets.append((self.chest_rect.centerx, self.chest_rect.centery))
                        else:
                            targets.append((1750, 1250))
                    else:
                        for m in self.monsters:
                            if m.active:
                                targets.append((m.x, m.y))
                                
            elif self.theme == "lava":
                # Level 5: defeat final boss fire_dragon!
                dragon = None
                for m in self.monsters:
                    if m.type == "fire_dragon" and m.active:
                        dragon = m
                        break
                if dragon:
                    targets.append((dragon.x, dragon.y))
                elif self.exit_door:
                    targets.append((self.exit_door.centerx, self.exit_door.centery))
                else:
                    for m in self.monsters:
                        if m.active:
                            targets.append((m.x, m.y))
                            
            if not targets:
                for nd in self.resource_nodes:
                    targets.append((nd.x, nd.y))
                for m in self.monsters:
                    if m.active:
                        targets.append((m.x, m.y))
                        
        if not targets:
            return
            
        # 2. Find closest target in Euclidean distance
        closest_target = None
        min_dist = 999999.0
        for t in targets:
            d = math.hypot(t[0] - player.x, t[1] - player.y)
            if d < min_dist:
                min_dist = d
                closest_target = t
                
        if not closest_target:
            return
            
        # 3. Determine if using a projectile weapon to activate advanced dodging
        is_proj = player.equipped_weapon in ["glock_pistol", "submachine_gun", "steel_shuriken"]
        
        hazards = set()
        if is_proj and self.theme != "ruins":
            # Avoid active monsters (radius of 3 tiles)
            for m in self.monsters:
                if m.active:
                    mgx = int(m.x // TILE)
                    mgy = int(m.y // TILE)
                    for dx in range(-3, 4):
                        for dy in range(-3, 4):
                            if math.hypot(dx, dy) <= 3.2:
                                hazards.add((mgx + dx, mgy + dy))
            # Avoid monster fireballs/projectiles (radius of 2 tiles)
            for m in self.monsters:
                for fb in getattr(m, 'fireballs', []):
                    fbgx = int(fb['x'] // TILE)
                    fbgy = int(fb['y'] // TILE)
                    for dx in range(-2, 3):
                        for dy in range(-2, 3):
                            if math.hypot(dx, dy) <= 2.2:
                                hazards.add((fbgx + dx, fbgy + dy))
            # Avoid Level 4 traps (radius of 1 tile)
            if self.theme == "ruins" and hasattr(self, 'traps'):
                for t in self.traps:
                    tgx = int(t.centerx // TILE)
                    tgy = int(t.centery // TILE)
                    for dx in range(-1, 2):
                        for dy in range(-1, 2):
                            hazards.add((tgx + dx, tgy + dy))

        # Initialize autopilot caching variables if not present
        if not hasattr(self, 'autopilot_path'):
            self.autopilot_path = None
        if not hasattr(self, 'autopilot_timer'):
            self.autopilot_timer = 0.0
        if not hasattr(self, 'autopilot_target'):
            self.autopilot_target = None

        # Decrement timer
        if self.autopilot_timer > 0:
            self.autopilot_timer -= dt

        # If player gets too far from the current path start node (e.g. > 48 pixels), discard cached path
        max_start_dist = 96 if TILE == 64 else 48
        if self.autopilot_path and len(self.autopilot_path) > 0:
            dist_to_start = math.hypot(player.x - self.autopilot_path[0][0], player.y - self.autopilot_path[0][1])
            if dist_to_start > max_start_dist:
                self.autopilot_path = None
                self.autopilot_timer = 0.0  # Force immediate path recalculation

        # Check if we are close to the next node in our cached path, and pop if so
        pop_threshold = 8 if TILE == 64 else 12
        if self.autopilot_path and len(self.autopilot_path) > 1:
            next_node = self.autopilot_path[1]
            dist_to_next = math.hypot(player.x - next_node[0], player.y - next_node[1])
            if dist_to_next < pop_threshold:
                # Snap player position to node center to keep alignment perfect
                player.x, player.y = next_node[0], next_node[1]
                self.autopilot_path.pop(0)

        goal_pixel = closest_target
        # Decide if we need to run the pathfinder
        need_recalc = False
        if self.autopilot_timer <= 0:
            if not self.autopilot_path or len(self.autopilot_path) < 2:
                need_recalc = True
            elif not self.autopilot_target or math.hypot(closest_target[0] - self.autopilot_target[0], closest_target[1] - self.autopilot_target[1]) > (TILE // 2):
                need_recalc = True

        if need_recalc:
            # 4. Pathfind using selected algorithm with dynamic hazards
            from bh_shared import find_path_bfs, find_path_dfs, find_path_astar, find_path_greedy
            
            algo = getattr(player, 'ai_algorithm', 'BFS')
            grid_w = int(self.W // TILE) + 1
            grid_h = int(self.H // TILE) + 1
            
            start_pixel = (player.x, player.y)
            goal_pixel = closest_target
            
            path = None
            if algo == "BFS":
                path = find_path_bfs(start_pixel, goal_pixel, grid_w, grid_h, self.walls, TILE, hazards=hazards)
            elif algo == "DFS":
                path = find_path_dfs(start_pixel, goal_pixel, grid_w, grid_h, self.walls, TILE, hazards=hazards)
            elif algo == "Greedy":
                path = find_path_greedy(start_pixel, goal_pixel, grid_w, grid_h, self.walls, TILE, hazards=hazards)
            elif algo == "A*":
                path = find_path_astar(start_pixel, goal_pixel, grid_w, grid_h, self.walls, TILE, hazards=hazards)
            
            # Fallback to A* if chosen pathfinder fails
            if path is None and algo != "A*":
                path = find_path_astar(start_pixel, goal_pixel, grid_w, grid_h, self.walls, TILE, hazards=hazards)
                
            self.autopilot_path = path
            self.autopilot_target = closest_target
            if path is None:
                self.autopilot_timer = 0.5  # Failure cooldown
            else:
                self.autopilot_timer = 0.15 # Success

        # Set next movement step from cached path
        if self.autopilot_path and len(self.autopilot_path) > 1:
            next_step_pixel = self.autopilot_path[1]
            target_x, target_y = next_step_pixel[0], next_step_pixel[1]
        else:
            target_x, target_y = goal_pixel[0], goal_pixel[1]
            
        # 5. Calculate direction and speed
        dx = target_x - player.x
        dy = target_y - player.y
        dist = math.hypot(dx, dy)
        
        move_speed = player.speed * 1.6 # Running speed
        
        if dist > 5:
            move_x = (dx / dist) * move_speed
            move_y = (dy / dist) * move_speed
        else:
            move_x = move_y = 0
            
        # Avoid active projectiles and close monsters (Dodging logic)
        dodge_x = 0.0
        dodge_y = 0.0
        
        if self.theme == "ruins":
            # Bypass all monster and projectile dodging in narrow maze corridors
            # Restrict movement to 4 cardinal directions and align perfectly to corridor center to prevent clipping corner walls
            if abs(dx) >= abs(dy):
                # Primarily horizontal movement
                if abs(dy) > 4:
                    # Vertically misaligned, move vertically first to align to center
                    move_x = 0
                    move_y = (1 if dy > 0 else -1) * move_speed
                else:
                    # Vertically aligned, move horizontally and snap y to target_y to maintain alignment
                    player.y = target_y
                    move_x = (1 if dx > 0 else -1) * move_speed
                    move_y = 0
            else:
                # Primarily vertical movement
                if abs(dx) > 4:
                    # Horizontally misaligned, move horizontally first to align to center
                    move_x = (1 if dx > 0 else -1) * move_speed
                    move_y = 0
                else:
                    # Horizontally aligned, move vertically and snap x to target_x to maintain alignment
                    player.x = target_x
                    move_x = 0
                    move_y = (1 if dy > 0 else -1) * move_speed
        else:
            is_proj = player.equipped_weapon in ["glock_pistol", "submachine_gun", "steel_shuriken"]
            
            # Check all monster hazards/attacks to dodge them!
            for m in self.monsters:
                if m.active:
                    # Keep distance from monsters if holding a projectile weapon
                    if is_proj:
                        m_dx = player.x - m.x
                        m_dy = player.y - m.y
                        m_dist = math.hypot(m_dx, m_dy)
                        if m_dist < 120 and m_dist > 0:
                            force = (120 - m_dist) / 120
                            dodge_x += (m_dx / m_dist) * force * move_speed * 1.8
                            dodge_y += (m_dy / m_dist) * force * move_speed * 1.8
                    
                    # Side-step/dodge monster fireballs, iceballs, poison
                    for fb in m.fireballs:
                        fb_dx = player.x - fb['x']
                        fb_dy = player.y - fb['y']
                        fb_dist = math.hypot(fb_dx, fb_dy)
                        if fb_dist < 100 and fb_dist > 0:
                            force = (100 - fb_dist) / 100
                            # Vector directly away from fireball
                            dodge_x += (fb_dx / fb_dist) * force * move_speed * 3.0
                            dodge_y += (fb_dy / fb_dist) * force * move_speed * 3.0
                            
                            # Perpendicular side-stepping vector relative to fireball direction
                            perp_x = -fb['dy']
                            perp_y = fb['dx']
                            side = (fb_dx * perp_x + fb_dy * perp_y)
                            side_sign = 1.0 if side >= 0 else -1.0
                            dodge_x += perp_x * side_sign * force * move_speed * 2.5
                            dodge_y += perp_y * side_sign * force * move_speed * 2.5
                    
        # Combine pathfinding movement and dodging vector
        final_mx = move_x + dodge_x
        final_my = move_y + dodge_y
        
        # Limit speed to running speed
        final_dist = math.hypot(final_mx, final_my)
        if final_dist > move_speed:
            final_mx = (final_mx / final_dist) * move_speed
            final_my = (final_my / final_dist) * move_speed
            
        # Simulate keys for player update to keep animation/stamina mechanics
        class FakeKeys:
            def __init__(self, mx, my):
                self.mx = mx
                self.my = my
            def __getitem__(self, key):
                if key == pygame.K_LSHIFT: return True
                if key in [pygame.K_w, pygame.K_UP]: return self.my < -0.5
                if key in [pygame.K_s, pygame.K_DOWN]: return self.my > 0.5
                if key in [pygame.K_a, pygame.K_LEFT]: return self.mx < -0.5
                if key in [pygame.K_d, pygame.K_RIGHT]: return self.mx > 0.5
                return False
                
        fake_keys = FakeKeys(final_mx, final_my)
        player.update(fake_keys, self.walls, dt, self.env_temp)
        
        # Auto-attack if near resource node or monster
        is_proj = player.equipped_weapon in ["glock_pistol", "submachine_gun", "steel_shuriken"]
        
        nearest_tgt = None
        nearest_tgt_dist = 9999.0
        nearest_tgt_radius = 12
        for m in self.monsters:
            d = math.hypot(m.x - player.x, m.y - player.y)
            if d < nearest_tgt_dist:
                has_los = True
                if is_proj:
                    for w in self.walls:
                        if w.clipline(player.x, player.y, m.x, m.y):
                            has_los = False
                            break
                if has_los:
                    nearest_tgt_dist = d
                    nearest_tgt = m
                    nearest_tgt_radius = m.radius
        for n in self.resource_nodes:
            d = math.hypot(n.x - player.x, n.y - player.y)
            if d < nearest_tgt_dist:
                has_los = True
                if is_proj:
                    for w in self.walls:
                        if w.clipline(player.x, player.y, n.x, n.y):
                            has_los = False
                            break
                if has_los:
                    nearest_tgt_dist = d
                    nearest_tgt = n
                    nearest_tgt_radius = n.radius
                
        reach = 400 if is_proj else 35
        if nearest_tgt and nearest_tgt_dist < player.radius + nearest_tgt_radius + reach:
            if self.action_cooldown <= 0:
                # Cooldown setup
                if player.equipped_weapon == "submachine_gun":
                    self.action_cooldown = 0.1
                elif player.equipped_weapon == "glock_pistol":
                    self.action_cooldown = 0.25
                elif player.equipped_weapon == "steel_shuriken":
                    self.action_cooldown = 0.3
                elif player.equipped_weapon == "tidal_dagger":
                    self.action_cooldown = 0.18
                else:
                    self.action_cooldown = 0.35
                    
                player.swing_arc_timer = 0.15
                
                # Auto-align swing arc
                tdx = nearest_tgt.x - player.x
                tdy = nearest_tgt.y - player.y
                tdist = math.hypot(tdx, tdy)
                if tdist > 0:
                    player.swing_arc_dir = (tdx / tdist, tdy / tdist)
                    
                # Play sound
                if player.equipped_weapon in ["glock_pistol", "submachine_gun"]:
                    SoundManager.get_instance().play_sfx("laser")
                else:
                    SoundManager.get_instance().play_sfx("slash")
                    
                if is_proj:
                    # Spawn projectile
                    proj = {
                        'x': player.x,
                        'y': player.y,
                        'dx': player.swing_arc_dir[0],
                        'dy': player.swing_arc_dir[1],
                        'spin_angle': 0.0
                    }
                    if player.equipped_weapon == "submachine_gun":
                        proj.update({
                            'type': 'bullet',
                            'speed': 800.0,
                            'damage': 30,
                            'color': (0, 255, 200)
                        })
                    elif player.equipped_weapon == "glock_pistol":
                        proj.update({
                            'type': 'bullet',
                            'speed': 700.0,
                            'damage': 33,
                            'color': (255, 200, 0)
                        })
                    elif player.equipped_weapon == "steel_shuriken":
                        proj.update({
                            'type': 'shuriken',
                            'speed': 500.0,
                            'damage': 18,
                            'color': (170, 180, 190)
                        })
                    self.player_projectiles.append(proj)
                else:
                    # Melee logic: Attack closest monster
                    for monster in self.monsters[:]:
                        p_dist = math.hypot(monster.x - player.x, monster.y - player.y)
                        reach = 35
                        if p_dist < player.radius + monster.radius + reach:
                            dmg = 8
                            if player.equipped_weapon == "crude_weapon":
                                dmg = 20
                            elif player.equipped_weapon == "metal_weapon":
                                dmg = 50
                            elif player.equipped_weapon == "ultimate_weapon":
                                dmg = 120
                            elif player.equipped_weapon == "dark_dreadblade":
                                dmg = 180
                            elif player.equipped_weapon == "wave_sword":
                                dmg = 60
                            elif player.equipped_weapon == "tidal_dagger":
                                if random.random() < 0.20:
                                    dmg = 70
                                    for _ in range(8):
                                        self.particle_system.add_particle(monster.x, monster.y, random.uniform(-50, 50), random.uniform(-50, 50), (255, 215, 0), random.randint(2, 4), random.uniform(0.5, 1.0), "circle")
                                else:
                                    dmg = 35
                                    
                            if player.equipped_weapon == "dark_dreadblade":
                                player.health = min(player.max_health, player.health + 10)
                                for _ in range(5):
                                    self.particle_system.add_particle(player.x, player.y, random.uniform(-20, 20), random.uniform(-30, -10), (255, 50, 50), random.randint(3, 5), random.uniform(0.6, 1.2), "circle")
                                    
                            drops = monster.take_damage(dmg)
                            if not monster.active:
                                self.monsters.remove(monster)
                                SoundManager.get_instance().play_sfx("monster_die")
                                if hasattr(player, "on_kill_monster"):
                                    player.on_kill_monster(monster.type)
                                if drops:
                                    for d_id, d_name, d_cnt, d_type, d_col in drops:
                                        if d_type == "gold":
                                            self.items.append(Item(monster.x + random.uniform(-5, 5), 
                                                                   monster.y + random.uniform(-5, 5), 
                                                                   d_id, f"{d_name} (+{d_cnt})", d_type, d_col, amount=d_cnt))
                                        else:
                                            for _ in range(d_cnt):
                                                self.items.append(Item(monster.x + random.uniform(-15, 15), monster.y + random.uniform(-15, 15), d_id, d_name, d_type, d_col))
                            break
                            
                    # Gather from resource nodes
                    for node in self.resource_nodes[:]:
                        n_dist = math.hypot(node.x - player.x, node.y - player.y)
                        reach_node = 30
                        if n_dist < player.radius + node.radius + reach_node:
                            dmg = 1
                            if player.equipped_weapon == "crude_weapon":
                                dmg = 2
                            elif player.equipped_weapon == "metal_weapon":
                                dmg = 3
                            elif player.equipped_weapon == "ultimate_weapon":
                                dmg = 5
                            elif player.equipped_weapon == "dark_dreadblade":
                                dmg = 8
                            elif player.equipped_weapon == "wave_sword":
                                dmg = 3
                            elif player.equipped_weapon == "tidal_dagger":
                                dmg = 2
                                
                            drops = node.take_damage(dmg)
                            if not node.active:
                                self.resource_nodes.remove(node)
                            if drops:
                                self.items.extend(drops)
                            break

    def draw(self, surface, player):
        # We draw onto self.map_surface
        target_surface = self.map_surface
        
        if getattr(self, 'bg_image', None):
            target_surface.blit(self.bg_image, (0, 0))
        else:
            # Theme-based gradient background
            palette = THEME_PALETTES.get(self.theme, THEME_PALETTES["forest"])
            draw_vertical_gradient(target_surface, palette["top"], palette["bottom"])
            
            # Subtle structural grid lines in theme color
            grid_color = (
                max(0, palette["top"][0] - 5),
                max(0, palette["top"][1] - 5),
                max(0, palette["top"][2] - 5)
            )
            for i in range(0, self.W, 64):
                pygame.draw.line(target_surface, grid_color, (i, 0), (i, self.H))
            for j in range(0, self.H, 64):
                pygame.draw.line(target_surface, grid_color, (0, j), (self.W, j))
            
        # Draw screen boundaries using neon styling (first 4 walls are the screen border)
        palette = THEME_PALETTES.get(self.theme, THEME_PALETTES["forest"])
        for w in self.walls[:4]:
            draw_neon_rect(target_surface, w, palette["wall"], palette["edge"])
            
        # Exit door (portal)
        if self.exit_door:
            # Pulse portal outline
            time_ms = pygame.time.get_ticks()
            pulse = int(math.sin(time_ms * 0.01) * 3)
            inflated_door = self.exit_door.inflate(pulse * 2, pulse * 2)
            pygame.draw.rect(target_surface, (255, 200, 0), inflated_door, border_radius=8)
            pygame.draw.rect(target_surface, (255, 255, 255), inflated_door.inflate(4, 4), 2, border_radius=10)
            
        # Draw resource nodes
        for node in self.resource_nodes:
            node.draw(target_surface)
            
        # Draw all items
        for item in self.items:
            item.draw(target_surface)
            
        # Draw all NPCs
        for npc in self.npcs:
            npc.draw(target_surface)
            
        # Draw all monsters
        for monster in self.monsters:
            monster.draw(target_surface)
            
        # Draw particles
        self.particle_system.draw(target_surface)
            
        # Draw player projectiles
        for proj in self.player_projectiles:
            if proj['type'] == 'shuriken':
                cx, cy = proj['x'], proj['y']
                angle = proj['spin_angle']
                for i in range(4):
                    sa = angle + i * (math.pi / 2)
                    sx = cx + math.cos(sa) * 8
                    sy = cy + math.sin(sa) * 8
                    pygame.draw.line(target_surface, (170, 180, 190), (cx, cy), (sx, sy), 2)
                pygame.draw.circle(target_surface, (220, 220, 225), (int(cx), int(cy)), 3)
            else:
                cx, cy = proj['x'], proj['y']
                tail_x = cx - proj['dx'] * 12
                tail_y = cy - proj['dy'] * 12
                pygame.draw.line(target_surface, proj['color'], (int(tail_x), int(tail_y)), (int(cx), int(cy)), 3)
                pygame.draw.circle(target_surface, (255, 255, 255), (int(cx), int(cy)), 2)
                
        # Draw player
        player.draw(target_surface)
        
        # dynamic lighting calculations
        self.lighting.clear_lights()
        # Player vision light (cyan glow)
        self.lighting.add_light((int(player.x), int(player.y)), 320, (0, 255, 220), 110)
        
        # Resource nodes glow
        for node in self.resource_nodes:
            if node.type in ["iron_ore", "coal_node"]:
                self.lighting.add_light((int(node.x), int(node.y)), 60, node.color, 70)
            elif node.type == "berry_bush":
                self.lighting.add_light((int(node.x), int(node.y)), 50, (255, 50, 50), 60)
                
        # NPC subtle glow
        for npc in self.npcs:
            self.lighting.add_light((int(npc.x), int(npc.y)), 100, npc.color, 70)
                
        # Monster glowing eyes / fireballs
        for m in self.monsters:
            if m.type == "fire_dragon":
                self.lighting.add_light((int(m.x), int(m.y)), 300, (255, 60, 0), 130)
            elif m.type == "yeti_boss":
                self.lighting.add_light((int(m.x), int(m.y)), 200, (140, 210, 255), 100)
            else:
                self.lighting.add_light((int(m.x), int(m.y)), 50, (255, 30, 30), 90)
                
            for fb in m.fireballs:
                self.lighting.add_light((int(fb['x']), int(fb['y'])), 60, fb['color'], 160)
                
        # Player projectiles glow
        for proj in self.player_projectiles:
            self.lighting.add_light((int(proj['x']), int(proj['y'])), 60, proj['color'], 150)
                
        # Exit door portal glow
        if self.exit_door:
            self.lighting.add_light(self.exit_door.center, 120, (255, 215, 0), 140)
            
        # Draw lighting overlay
        if hasattr(self, "add_custom_lights"):
            self.add_custom_lights()
        self.lighting.draw(target_surface, ambient_darkness=int(self.ambient_darkness))
        
        # Draw a beautiful neon-cyan sight range indicator circle (radius 320px) centered on the player
        # Use multi-pass alpha blending to create a smooth glowing edge
        glow_radius = 320
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        for r_offset in range(-6, 7):
            dist_from_r = abs(r_offset)
            alpha = int(45 * (1 - dist_from_r / 7))
            if alpha > 0:
                pygame.draw.circle(glow_surf, (0, 255, 255, alpha), (glow_radius, glow_radius), glow_radius + r_offset, 2)
        pygame.draw.circle(glow_surf, (0, 255, 255, 120), (glow_radius, glow_radius), glow_radius, 1)
        target_surface.blit(glow_surf, (int(player.x - glow_radius), int(player.y - glow_radius)))
        
        # Compute camera offsets
        cam_x = int(player.x - 1280 // 2)
        cam_y = int(player.y - 720 // 2)
        cam_x = max(0, min(self.W - 1280, cam_x))
        cam_y = max(0, min(self.H - 720, cam_y))
        
        self.camera_offset_x = cam_x
        self.camera_offset_y = cam_y
        
        # Blit viewport to actual screen surface
        surface.blit(self.map_surface, (0, 0), (cam_x, cam_y, 1280, 720))
