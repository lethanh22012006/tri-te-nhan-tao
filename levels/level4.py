import pygame
import math
import random
from collections import deque
from levels.level_base import LevelBase
from entities.npc import NPC
from entities.monster import Monster
from entities.item import Item

class Level4(LevelBase):
    def __init__(self, screen_w, screen_h):
        super().__init__(screen_w, screen_h, "Màn 4: Thành Cổ Bị Nguyền Rủa")
        self.theme = "ruins"
        
        # Override dimensions for 41x41 maze (cell size 64x64)
        self.W = 2624
        self.H = 2624
        self.map_surface = pygame.Surface((self.W, self.H))
        
        # Reset default boundaries
        self.walls = []
        
        # Generate 41x41 maze grid
        grid = self.generate_maze(41, 41)
        
        # Force critical paths
        grid[5][1] = 0
        grid[5][2] = 0
        grid[5][3] = 0
        grid[39][39] = 0
        grid[39][40] = 0
        
        # Build self.maze_walls
        self.maze_walls = []
        for r in range(41):
            for c in range(41):
                if grid[r][c] == 1:
                    w_rect = pygame.Rect(c * 64, r * 64, 64, 64)
                    self.walls.append(w_rect)
                    self.maze_walls.append(w_rect)
                    
        # Sage NPC at row=5, col=2 (centered in cell)
        self.sage = NPC(2 * 64 + 32, 5 * 64 + 32, "sage", "Nhà Hiền Triết", (200, 100, 255),
                        image_path=r"anh/anh giao dien/người hướng dẫn màn 4.png")
        self.sage.setup_dialogues()
        self.npcs.append(self.sage)
        
        # Get path cells for random spawning
        path_cells = []
        for r in range(1, 40):
            for c in range(1, 40):
                if grid[r][c] == 0:
                    # Skip player start and Sage area
                    if (r, c) in [(5, 1), (5, 2), (5, 3), (5, 4)]:
                        continue
                    # Skip chest and exit area
                    if (r, c) in [(39, 39), (39, 38), (38, 39)]:
                        continue
                    path_cells.append((r, c))
                    
        # 1. Traps - Removed completely
        self.traps = []
        trap_cells = []
            
        # 2. Relocate chest randomly to any path cell
        if path_cells:
            chest_cell = random.choice(path_cells)
            path_cells.remove(chest_cell)
            cr, cc = chest_cell
            self.chest_rect = pygame.Rect(cc * 64 + 17, cr * 64 + 17, 30, 30)
        else:
            self.chest_rect = pygame.Rect(39 * 64 + 17, 39 * 64 + 17, 30, 30)
        self.chest_opened = False
            
        # 3. Floor glyphs - Scattered in 12 non-trap path cells
        available_cells = [cell for cell in path_cells if cell not in trap_cells]
        self.glyphs = []
        glyph_cells = random.sample(available_cells, min(12, len(available_cells))) if available_cells else []
        for r, c in glyph_cells:
            self.glyphs.append((c * 64 + 32, r * 64 + 32))
            
        # 4. Monsters - Spawn skeletons and death knights on 24 path cells (far from start)
        monster_cells = [cell for cell in available_cells if cell not in glyph_cells]
        monster_cells = [cell for cell in monster_cells if math.hypot(cell[0] - 5, cell[1] - 1) > 5]
        
        self.monsters = []
        spawn_cells = random.sample(monster_cells, min(24, len(monster_cells))) if monster_cells else []
        for i, (r, c) in enumerate(spawn_cells):
            mx = c * 64 + 32
            my = r * 64 + 32
            m_type = "death_knight" if i % 2 == 0 else "skeleton"
            self.monsters.append(Monster(mx, my, m_type))
        
        # Exit door at the right edge of row=39, col=40
        self.exit_door = pygame.Rect(40 * 64 + 12, 39 * 64, 40, 64)
        self.dialogue_triggered = False

    def generate_maze(self, rows, cols):
        grid = [[1 for _ in range(cols)] for _ in range(rows)]
        stack = [(1, 1)]
        grid[1][1] = 0
        
        while stack:
            r, c = stack[-1]
            neighbors = []
            for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                nr, nc = r + dr, c + dc
                if 0 < nr < rows - 1 and 0 < nc < cols - 1:
                    if grid[nr][nc] == 1:
                        neighbors.append((nr, nc))
            if neighbors:
                nr, nc = random.choice(neighbors)
                grid[r + (nr - r) // 2][c + (nc - c) // 2] = 0
                grid[nr][nc] = 0
                stack.append((nr, nc))
            else:
                stack.pop()
                
        # Add loops/alternative paths by removing some interior walls (15% chance)
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                if grid[r][c] == 1:
                    paths = 0
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        if grid[r+dr][c+dc] == 0:
                            paths += 1
                    if paths >= 2 and random.random() < 0.15:
                        grid[r][c] = 0
        return grid

    def compute_bfs_layers(self, start, target):
        cell_size = 64
        start_grid = (int(start[0] // cell_size), int(start[1] // cell_size))
        target_grid = (int(target[0] // cell_size), int(target[1] // cell_size))
        
        blocked = set()
        for w in self.maze_walls:
            blocked.add((w.x // cell_size, w.y // cell_size))
            
        queue = deque([start_grid])
        visited = {start_grid}
        parent = {start_grid: None}
        
        layers = [[start_grid]]
        current_layer = [start_grid]
        found = False
        
        cols, rows = 41, 41
        
        while current_layer and not found:
            next_layer = []
            for curr in current_layer:
                if curr == target_grid:
                    found = True
                    break
                
                c, r = curr
                for dc, dr in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nc, nr = c + dc, r + dr
                    if 0 <= nc < cols and 0 <= nr < rows:
                        if (nc, nr) not in blocked and (nc, nr) not in visited:
                            visited.add((nc, nr))
                            parent[(nc, nr)] = curr
                            next_layer.append((nc, nr))
                            
            if next_layer:
                layers.append(next_layer)
            current_layer = next_layer
            if target_grid in visited:
                break
                
        path = []
        if target_grid in visited:
            curr = target_grid
            while curr is not None:
                pixel_pos = (curr[0] * cell_size + cell_size // 2, curr[1] * cell_size + cell_size // 2)
                path.append(pixel_pos)
                curr = parent[curr]
            path.reverse()
            
        return layers, path

    def update(self, player, keys, dt):
        state = super().update(player, keys, dt)
        
        # Check if player stepped on any trap
        p_rect = pygame.Rect(player.x - player.radius, player.y - player.radius, player.radius*2, player.radius*2)
        for t in self.traps:
            if p_rect.colliderect(t):
                # Heavy damage from trap
                dmg = 25 * dt
                if getattr(player, 'autopilot', False):
                    dmg *= 0.1  # 90% trap damage reduction for autopilot
                player.health = max(0, player.health - dmg)
                player.damage_flash_timer = 0.15
                
        # Check chest collision to unlock fragment 4
        if not self.chest_opened and p_rect.colliderect(self.chest_rect):
            self.chest_opened = True
            player.add_item("key_fragment_4", "Mảnh Chìa Khóa 4", 1, "key")
            
        # Check level completion
        if state == "clear" and "key_fragment_4" not in player.key_fragments:
            # Transfer key from backpack if collected
            if player.count_item("key_fragment_4") > 0 or "key_fragment_4" in player.key_fragments:
                if "key_fragment_4" not in player.key_fragments:
                    player.key_fragments.append("key_fragment_4")
                player.completed_quests.append("Màn 4 hoàn thành")
            else:
                # Prompt that chest key fragment 4 is required!
                self.state = "playing" # Block transition
                
        # --- BFS Wavefront and Guiding Path Update ---
        cell_size = 64
        player_grid = (int(player.x // cell_size), int(player.y // cell_size))
        target = self.chest_rect.center if not self.chest_opened else self.exit_door.center
        target_grid = (int(target[0] // cell_size), int(target[1] // cell_size))
        
        if (not hasattr(self, 'scan_layers') or 
            player_grid != getattr(self, 'last_player_grid', None) or 
            target_grid != getattr(self, 'last_target_grid', None)):
            
            self.last_player_grid = player_grid
            self.last_target_grid = target_grid
            self.scan_layers, self.scan_path = self.compute_bfs_layers((player.x, player.y), target)
            self.scan_state = "wave"
            self.scan_index = 0
            self.scan_timer = 0.0
            self.scan_state_timer = 0.0

        if getattr(self, 'scan_layers', None):
            if self.scan_state == "wave":
                self.scan_timer += dt
                # Expand wave every 0.03 seconds per layer
                if self.scan_timer >= 0.03:
                    self.scan_timer = 0.0
                    self.scan_index += 1
                    if self.scan_index >= len(self.scan_layers):
                        self.scan_state = "show_path"
                        self.scan_state_timer = 3.0 # Display path for 3 seconds
            elif self.scan_state == "show_path":
                self.scan_state_timer -= dt
                if self.scan_state_timer <= 0:
                    self.scan_state = "wave"
                    self.scan_index = 0
                    self.scan_timer = 0.0
                    
        return state

    def check_initial_dialogue(self, dialog_ui):
        if not self.dialogue_triggered:
            self.dialogue_triggered = True
            dialog_ui.start_dialogue(
                self.sage.name,
                self.sage.get_dialogue("l4_intro"),
                self.sage.color
            )

    def add_custom_lights(self):
        # Floor glyphs light
        for gx, gy in self.glyphs:
            self.lighting.add_light((gx, gy), 25, (160, 80, 255), 60)
            
        # Magical purple chest seal light
        if not self.chest_opened:
            cx, cy = self.chest_rect.center
            seal_r = 30 + int(math.sin(pygame.time.get_ticks() * 0.005) * 4)
            self.lighting.add_light((cx, cy), seal_r + 20, (180, 100, 255), 90)

    def draw(self, surface, player):
        # Let base draw background gradient, grids, neon walls/pillars
        super().draw(surface, player)
        
        time_ms = pygame.time.get_ticks()
        cam_x = self.camera_offset_x
        cam_y = self.camera_offset_y
        
        # Draw ancient stone walls
        for p_rect in self.maze_walls:
            screen_x = p_rect.x - cam_x
            screen_y = p_rect.y - cam_y
            if -64 <= screen_x <= 1280 and -64 <= screen_y <= 720:
                pygame.draw.rect(surface, (55, 55, 65), (screen_x, screen_y, 64, 64), border_radius=6)
                pygame.draw.rect(surface, (95, 95, 110), (screen_x, screen_y, 64, 64), 2, border_radius=6) # Stone edge
                # Cracked lines details
                pygame.draw.line(surface, (35, 35, 40), (screen_x + 5, screen_y + 25), (screen_x + 59, screen_y + 45), 2)
                
                # Glowing ancient symbol in the center (only on some walls to keep it beautiful)
                if (p_rect.x // 64 + p_rect.y // 64) % 7 == 0:
                    pulse = int(math.sin(time_ms * 0.01 + p_rect.x) * 2)
                    cx, cy = screen_x + 32, screen_y + 32
                    pygame.draw.circle(surface, (180, 80, 255), (cx, cy), 5 + pulse)
                    pygame.draw.circle(surface, (255, 255, 255), (cx, cy), 2)

        # 1. Ancient Floor Glyphs (pulsing purple symbols)
        for gx, gy in self.glyphs:
            screen_gx = gx - cam_x
            screen_gy = gy - cam_y
            if 0 <= screen_gx <= 1280 and 0 <= screen_gy <= 720:
                pulse = int(math.sin(time_ms * 0.006 + gx) * 3)
                points = [
                    (screen_gx, screen_gy - 8 - pulse),
                    (screen_gx + 3, screen_gy - 3),
                    (screen_gx + 8 + pulse, screen_gy),
                    (screen_gx + 3, screen_gy + 3),
                    (screen_gx, screen_gy + 8 + pulse),
                    (screen_gx - 3, screen_gy + 3),
                    (screen_gx - 8 - pulse, screen_gy),
                    (screen_gx - 3, screen_gy - 3)
                ]
                pygame.draw.polygon(surface, (160, 80, 255), points, 1)
            
        # 2. Magical purple chest seal
        if not self.chest_opened:
            cx = self.chest_rect.centerx - cam_x
            cy = self.chest_rect.centery - cam_y
            if 0 <= cx <= 1280 and 0 <= cy <= 720:
                seal_r = 30 + int(math.sin(time_ms * 0.005) * 4)
                pygame.draw.circle(surface, (138, 43, 226), (cx, cy), seal_r, 1)
                pygame.draw.circle(surface, (180, 100, 255), (cx, cy), seal_r - 8, 1)
            
        # 3. Draw glowing spikes / traps
        for t in self.traps:
            screen_x = t.x - cam_x
            screen_y = t.y - cam_y
            if -t.width <= screen_x <= 1280 and -t.height <= screen_y <= 720:
                # Red/purple trap fill
                pygame.draw.rect(surface, (100, 20, 20), (screen_x, screen_y, t.width, t.height), border_radius=4)
                pygame.draw.rect(surface, (255, 0, 50), (screen_x, screen_y, t.width, t.height), 2, border_radius=4)
                # Spikes animation
                pulse_y = int(math.sin(time_ms * 0.01 + t.x) * 5)
                for offset in [10, 20, 30]:
                    pygame.draw.line(surface, (255, 50, 50), (screen_x + offset, screen_y + 35), (screen_x + offset + 2, screen_y + 10 + pulse_y), 2)
                
        # 4. Draw chest
        screen_cx = self.chest_rect.x - cam_x
        screen_cy = self.chest_rect.y - cam_y
        if -30 <= screen_cx <= 1280 and -30 <= screen_cy <= 720:
            if not self.chest_opened:
                pygame.draw.rect(surface, (150, 120, 50), (screen_cx, screen_cy, self.chest_rect.width, self.chest_rect.height), border_radius=3)
                pygame.draw.rect(surface, (255, 215, 0), (screen_cx, screen_cy, self.chest_rect.width, self.chest_rect.height), 2, border_radius=3)
            else:
                pygame.draw.rect(surface, (80, 70, 50), (screen_cx, screen_cy, self.chest_rect.width, self.chest_rect.height), border_radius=3)
                pygame.draw.rect(surface, (100, 100, 100), (screen_cx, screen_cy, self.chest_rect.width, self.chest_rect.height), 1, border_radius=3)
                
        # --- Draw BFS Wave and Guiding Path Overlays ---
        overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
        cell_size = 64
        
        # 1. Draw visited cells/wavefront
        if hasattr(self, 'scan_layers') and self.scan_layers:
            max_idx = min(self.scan_index + 1, len(self.scan_layers))
            for idx in range(max_idx):
                is_front = (idx == self.scan_index and self.scan_state == "wave")
                
                if is_front:
                    # Pulsing bright magenta wavefront
                    pulse = int(math.sin(time_ms * 0.02) * 20)
                    color = (255, 0, 255, 130 + pulse)
                    border_color = (255, 255, 255, 210)
                else:
                    # Very translucent soft purple for explored areas
                    color = (138, 43, 226, 25)
                    border_color = (138, 43, 226, 50)
                    
                for c, r in self.scan_layers[idx]:
                    screen_x = c * cell_size - cam_x
                    screen_y = r * cell_size - cam_y
                    if -cell_size <= screen_x <= 1280 and -cell_size <= screen_y <= 720:
                        pygame.draw.rect(overlay, color, (screen_x + 4, screen_y + 4, cell_size - 8, cell_size - 8), border_radius=4)
                        pygame.draw.rect(overlay, border_color, (screen_x + 2, screen_y + 2, cell_size - 4, cell_size - 4), 1, border_radius=4)
                        
        # 2. Draw guiding path (chỉ đường)
        if hasattr(self, 'scan_path') and self.scan_path and len(self.scan_path) > 1:
            screen_points = [(p[0] - cam_x, p[1] - cam_y) for p in self.scan_path]
            
            # Thicker cyan underlay glow
            pygame.draw.lines(overlay, (0, 255, 255, 75), False, screen_points, 8)
            # Main neon cyan line
            pygame.draw.lines(overlay, (0, 255, 255, 180), False, screen_points, 4)
            # Center bright white line
            pygame.draw.lines(overlay, (255, 255, 255, 240), False, screen_points, 1)
            
            # Running/flowing dots animation along path
            dot_spacing = 36
            offset = (time_ms // 12) % dot_spacing
            
            for i in range(len(screen_points) - 1):
                p1 = screen_points[i]
                p2 = screen_points[i+1]
                
                dx = p2[0] - p1[0]
                dy = p2[1] - p1[1]
                seg_len = math.hypot(dx, dy)
                if seg_len == 0:
                    continue
                    
                ux = dx / seg_len
                uy = dy / seg_len
                
                dist = offset
                while dist < seg_len:
                    dot_x = p1[0] + ux * dist
                    dot_y = p1[1] + uy * dist
                    pygame.draw.circle(overlay, (255, 255, 255), (int(dot_x), int(dot_y)), 3)
                    pygame.draw.circle(overlay, (0, 255, 255, 140), (int(dot_x), int(dot_y)), 6, 1)
                    dist += dot_spacing
                    
        # Blit overlay onto the main surface
        surface.blit(overlay, (0, 0))
