import pygame
import math
import random

# ==========================================
# CÁC HẰNG SỐ & BẢNG MÀU CYBERPUNK
# ==========================================
FPS = 60

# Bảng màu (Xám rất sáng theo yêu cầu)
C_BG_DARK    = (240, 240, 245)   # Xám cực nhạt (dễ nhìn nhất)
C_BG_LIGHT   = (245, 245, 250)   
C_WALL       = (80, 80, 100)     # Tường nổi bật trên nền sáng
C_WALL_LIGHT = (200, 200, 210)   
C_FLOOR      = (235, 235, 240)   # Sàn gần như trùng màu nền

# Bảng màu Neon
C_NEON_CYAN  = (0, 255, 255)     # Chữ, viền UI, đèn công nghệ
C_NEON_PINK  = (255, 20, 147)    # Đèn quán bar, điểm nhấn
C_NEON_GREEN = (57, 255, 20)     # Hacker, Matrix style
C_NEON_RED   = (255, 0, 50)      # Báo động, lính canh, laser
C_NEON_YELLOW= (255, 215, 0)     # Nhiệm vụ, mục tiêu

C_WHITE      = (240, 240, 255)
C_GRAY       = (100, 100, 120)

# ==========================================
# HỆ THỐNG ÁNH SÁNG ĐỘNG (Dynamic Lighting)
# ==========================================
class LightingSystem:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        # Surface dùng cho lớp sương mù/tối
        self.fog = pygame.Surface((width, height), pygame.SRCALPHA)
        self.lights = []

    def add_light(self, pos, radius, color, alpha=150, angle_start=0, angle_end=360):
        """
        Thêm một nguồn sáng.
        angle_start và angle_end dùng cho đèn pin (hình nón). Đơn vị: độ (degrees).
        """
        self.lights.append({
            'pos': pos,
            'radius': radius,
            'color': color,
            'alpha': alpha,
            'angle_start': angle_start,
            'angle_end': angle_end
        })

    def clear_lights(self):
        self.lights = []

    def draw(self, surface, ambient_darkness=220):
        """ Vẽ lớp sương mù bóng tối và đục lỗ ánh sáng """
        self.fog.fill((0, 0, 5, ambient_darkness))
        
        for light in self.lights:
            pos = light['pos']
            r = light['radius']
            col = light['color']
            a = light['alpha']
            
            # Tạo surface tạm cho ánh sáng mềm (soft light)
            light_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            
            if light['angle_end'] - light['angle_start'] >= 360:
                # Đèn tròn với gradient mềm hơn
                for i in range(r, 0, -2):
                    intensity = int(a * (1 - (i/r))**2) # Exponential decay for softer look
                    pygame.draw.circle(light_surf, (*col, intensity), (r, r), i)
            else:
                # Đèn pin hình nón với cạnh mềm
                center = (r, r)
                points = [center]
                start_rad = math.radians(light['angle_start'])
                end_rad = math.radians(light['angle_end'])
                steps = 20
                
                for step in range(steps + 1):
                    angle = start_rad + (end_rad - start_rad) * (step / steps)
                    px = r + math.cos(angle) * r
                    py = r - math.sin(angle) * r
                    points.append((px, py))
                
                # Vẽ mask cho hình nón
                mask = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                pygame.draw.polygon(mask, (255, 255, 255, 255), points)
                
                # Gradient tròn lồng trong mask hình nón
                for i in range(r, 0, -5):
                    intensity = int(a * (1 - (i/r)))
                    pygame.draw.circle(light_surf, (*col, intensity), (r, r), i)
                
                light_surf.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MULT)

            # Đục lỗ (blend) ánh sáng vào fog
            rect = light_surf.get_rect(center=pos)
            self.fog.blit(light_surf, rect, special_flags=pygame.BLEND_RGBA_SUB)
            
        surface.blit(self.fog, (0, 0))

# ==========================================
# HỆ THỐNG HỘI THOẠI (Pixel Art Chat)
# ==========================================
class DialogueSystem:
    def __init__(self, font_large, font_small):
        self.font_large = font_large
        self.font_small = font_small
        self.active = False
        self.npc_name = ""
        self.texts = []
        self.current_idx = 0
        self.char_idx = 0
        self.frame_count = 0
        self.color = C_NEON_CYAN

    def start_dialogue(self, npc_name, texts, color=C_NEON_CYAN):
        self.active = True
        self.npc_name = npc_name
        self.texts = texts
        self.current_idx = 0
        self.char_idx = 0
        self.color = color

    def update(self):
        if not self.active: return
        self.frame_count += 1
        if self.frame_count % 2 == 0:  # Tốc độ gõ chữ
            if self.char_idx < len(self.texts[self.current_idx]):
                self.char_idx += 1

    def next_line(self):
        if self.char_idx < len(self.texts[self.current_idx]):
            self.char_idx = len(self.texts[self.current_idx])
        else:
            self.current_idx += 1
            self.char_idx = 0
            if self.current_idx >= len(self.texts):
                self.active = False

    def draw(self, surface, screen_w, screen_h):
        if not self.active: return
        
        box_w = int(screen_w * 0.8)
        box_h = 160
        x = (screen_w - box_w) // 2
        y = screen_h - box_h - 20
        
        # Nền đen bán trong suốt
        bg = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
        bg.fill((10, 10, 15, 230))
        surface.blit(bg, (x, y))
        
        # Viền Neon
        pygame.draw.rect(surface, self.color, (x, y, box_w, box_h), 3, border_radius=5)
        
        # Tên NPC
        name_surf = self.font_large.render(f"[{self.npc_name}]", True, self.color)
        surface.blit(name_surf, (x + 20, y + 15))
        
        # Đoạn text đang hiển thị
        current_text = self.texts[self.current_idx][:self.char_idx]
        
        # Word wrap (Xuống dòng nếu dài)
        words = current_text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if self.font_small.size(test_line)[0] < box_w - 40:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)
        
        for i, line in enumerate(lines):
            text_surf = self.font_small.render(line, True, C_WHITE)
            surface.blit(text_surf, (x + 20, y + 60 + i * 30))
            
        # Nhấp nháy phím bấm để tiếp tục
        if self.char_idx >= len(self.texts[self.current_idx]):
            if (self.frame_count // 15) % 2 == 0:
                hint = self.font_small.render("Press SPACE ->", True, C_GRAY)
                surface.blit(hint, (x + box_w - 150, y + box_h - 35))

# ==========================================
# VẬT PHẨM DỮ LIỆU (DATA POINT)
# ==========================================
class DataPoint:
    def __init__(self, x, y, name, color=C_NEON_YELLOW):
        self.rect = pygame.Rect(x-15, y-15, 30, 30)
        self.name = name
        self.color = color
        self.collected = False
        self.pulse = 0

    def update(self):
        self.pulse += 0.1

    def draw(self, surface):
        if self.collected: return
        x, y = self.rect.center
        # Hiệu ứng phát sáng nhấp nháy
        s = int(abs(math.sin(self.pulse)) * 3)
        
        # Vẽ "Skin" 2D cho vật phẩm
        if "HDD" in self.name or "Chip" in self.name:
            # Vẽ hình ổ cứng/chip nhỏ
            pygame.draw.rect(surface, (50, 50, 60), (x-12, y-12, 24, 24), border_radius=3)
            pygame.draw.rect(surface, self.color, (x-8, y-8, 16, 16), border_radius=2)
            pygame.draw.rect(surface, (200, 200, 200), (x-4, y-10, 8, 2)) # Pin connector
        elif "Laptop" in self.name or "Data" in self.name:
            # Vẽ hình Laptop mở
            pygame.draw.rect(surface, (30, 30, 40), (x-15, y-5, 30, 10), border_radius=2) # Base
            pygame.draw.rect(surface, (50, 50, 70), (x-12, y-15, 24, 12), border_radius=2) # Screen
            pygame.draw.rect(surface, self.color, (x-10, y-13, 20, 8)) # Glowing screen
        else:
            # USB hoặc tệp tin
            pygame.draw.rect(surface, (40, 40, 45), (x-6, y-14, 12, 20), border_radius=2)
            pygame.draw.rect(surface, self.color, (x-4, y-8, 8, 12))
            pygame.draw.rect(surface, (180, 180, 180), (x-3, y-16, 6, 4)) # USB head
            
        # Vòng hào quang nhấp nháy
        pygame.draw.rect(surface, self.color, self.rect.inflate(s*2, s*2), 1, border_radius=5)

# ==========================================
# HỆ THỐNG HUD (GIAO DIỆN CHƠI GAME)
# ==========================================
class HUD:
    def __init__(self, font_small):
        self.font = font_small
        
    def draw(self, surface, health, noise, items_collected, items_total, mission_name):
        w, h = surface.get_size()
        # Khung HUD góc dưới bên trái
        hud_w, hud_h = 240, 110
        x, y = 20, h - hud_h - 20
        
        # Nền HUD tối để nổi bật trên nền trắng xám
        pygame.draw.rect(surface, (20, 20, 30), (x, y, hud_w, hud_h), border_radius=5)
        pygame.draw.rect(surface, C_NEON_CYAN, (x, y, hud_w, hud_h), 2, border_radius=5)
        
        # Thanh Máu
        pygame.draw.rect(surface, (60, 20, 20), (x+15, y+25, 210, 12))
        pygame.draw.rect(surface, C_NEON_RED, (x+15, y+25, 210 * (health/100), 12))
        surface.blit(self.font.render("HEALTH", True, C_WHITE), (x+15, y+8))
        
        # Thanh Tiếng Động
        pygame.draw.rect(surface, (10, 40, 40), (x+15, y+55, 210, 8))
        pygame.draw.rect(surface, C_NEON_CYAN, (x+15, y+55, 210 * (noise/100), 8))
        surface.blit(self.font.render("NOISE", True, C_WHITE), (x+15, y+42))
        
        # Tiến độ dữ liệu (Dùng màu vàng neon nổi bật)
        data_text = f"DATA COLLECTED: {items_collected}/{items_total}"
        surface.blit(self.font.render(data_text, True, (255, 255, 0)), (x+15, y+75))
        
        # Tên màn chơi (Vẽ chữ đen có viền trắng cho dễ đọc)
        title_surf = self.font.render(mission_name, True, (0, 0, 0))
        surface.blit(title_surf, (22, 22))
        surface.blit(self.font.render(mission_name, True, (50, 50, 80)), (20, 20))

# ==========================================
# CÁC HÀM TIỆN ÍCH KHÁC
# ==========================================
def dist(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def draw_text_c(surface, text, font, color, center_x, center_y):
    img = font.render(text, True, color)
    rect = img.get_rect(center=(center_x, center_y))
    surface.blit(img, rect)

def distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def point_in_cone(pt, origin, start_angle, end_angle, radius):
    """ Kiểm tra một điểm có nằm trong nón tầm nhìn không """
    d = distance(pt, origin)
    if d > radius: return False
    
    angle = math.degrees(math.atan2(-(pt[1]-origin[1]), pt[0]-origin[0]))
    if angle < 0: angle += 360
    
    # Chuẩn hóa góc
    sa = start_angle % 360
    ea = end_angle % 360
    
    if sa < ea:
        return sa <= angle <= ea
    else:
        return angle >= sa or angle <= ea

# ==========================================
# THUẬT TOÁN TÌM ĐƯỜNG (PATHFINDING)
# ==========================================
def get_grid_pos(pos, cell_size):
    return (int(pos[0] // cell_size), int(pos[1] // cell_size))

_walls_cache = {}

def get_blocked_cells(walls, cell_size):
    walls_id = id(walls)
    if walls_id not in _walls_cache:
        blocked = set()
        for w in walls:
            start_gx = int(w.left // cell_size)
            end_gx = int((w.right - 1) // cell_size)
            start_gy = int(w.top // cell_size)
            end_gy = int((w.bottom - 1) // cell_size)
            for gx in range(start_gx, end_gx + 1):
                for gy in range(start_gy, end_gy + 1):
                    blocked.add((gx, gy))
        _walls_cache[walls_id] = blocked
    return _walls_cache[walls_id]

def get_neighbors(node, grid_w, grid_h, walls, cell_size, hazards=None, start_node=None, goal_node=None):
    neighbors = []
    # 8 hướng (cho phép đi chéo để né tránh tốt hơn). 
    # Cấm đi chéo trong mê cung 64px (ruins) để tránh bị kẹt ở các góc tường.
    if cell_size == 64:
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    else:
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)]
    blocked_cells = get_blocked_cells(walls, cell_size)
    
    # Unpack hazards
    if isinstance(hazards, tuple) and len(hazards) == 2:
        h_coords, h_objs = hazards
    else:
        h_coords = set()
        h_objs = []
        if hazards:
            for h in hazards:
                if isinstance(h, tuple) and len(h) == 2:
                    h_coords.add(h)
                elif hasattr(h, 'check_detect'):
                    h_objs.append(h)
                else:
                    h_coords.add(h)
                    
    for dx, dy in directions:
        nx, ny = node[0] + dx, node[1] + dy
        if 0 <= nx < grid_w and 0 <= ny < grid_h:
            if (nx, ny) in blocked_cells:
                if (nx, ny) != start_node and (nx, ny) != goal_node:
                    continue
            
            if (nx, ny) in h_coords:
                continue
                
            if h_objs:
                node_center = (nx * cell_size + cell_size//2, ny * cell_size + cell_size//2)
                is_hazard = False
                for h in h_objs:
                    if h.check_detect(node_center[0], node_center[1], walls):
                        is_hazard = True
                        break
                if is_hazard:
                    continue
            
            neighbors.append((nx, ny))
    return neighbors

def find_path_bfs(start, goal, grid_w, grid_h, walls, cell_size, hazards=None):
    start_node = get_grid_pos(start, cell_size)
    goal_node = get_grid_pos(goal, cell_size)
    
    # Preprocess hazards
    h_coords = set()
    h_objs = []
    if hazards:
        for h in hazards:
            if isinstance(h, tuple) and len(h) == 2:
                h_coords.add(h)
            elif hasattr(h, 'check_detect'):
                h_objs.append(h)
            else:
                h_coords.add(h)
    h_coords.discard(start_node)
    h_coords.discard(goal_node)
    
    from collections import deque

    def solve(curr_hazards):
        queue = deque([start_node])
        parent = {start_node: None}
        iterations = 0
        
        while queue:
            iterations += 1
            if iterations > 10000:
                break
            node = queue.popleft()
            if node == goal_node:
                # Reconstruct path
                path = []
                curr = node
                while curr is not None:
                    path.append(curr)
                    curr = parent[curr]
                path.reverse()
                return [((n[0] + 0.5) * cell_size, (n[1] + 0.5) * cell_size) for n in path]
            
            for next_node in get_neighbors(node, grid_w, grid_h, walls, cell_size, curr_hazards, start_node, goal_node):
                if next_node not in parent:
                    parent[next_node] = node
                    queue.append(next_node)
        return None

    # Try to find a path that avoids hazards
    res = solve((h_coords, h_objs))
    if res is not None:
        return res
    # Fallback: find any path (ignoring hazards, just avoiding walls)
    if h_coords or h_objs:
        return solve((set(), []))
    return None

def find_path_dfs(start, goal, grid_w, grid_h, walls, cell_size, hazards=None):
    start_node = get_grid_pos(start, cell_size)
    goal_node = get_grid_pos(goal, cell_size)
    
    # Preprocess hazards
    h_coords = set()
    h_objs = []
    if hazards:
        for h in hazards:
            if isinstance(h, tuple) and len(h) == 2:
                h_coords.add(h)
            elif hasattr(h, 'check_detect'):
                h_objs.append(h)
            else:
                h_coords.add(h)
    h_coords.discard(start_node)
    h_coords.discard(goal_node)
    
    def solve(curr_hazards):
        stack = [start_node]
        parent = {start_node: None}
        visited = set()
        iterations = 0
        
        while stack:
            iterations += 1
            if iterations > 10000:
                break
            node = stack.pop()
            
            if node == goal_node:
                # Reconstruct path
                path = []
                curr = node
                while curr is not None:
                    path.append(curr)
                    curr = parent[curr]
                path.reverse()
                return [((n[0] + 0.5) * cell_size, (n[1] + 0.5) * cell_size) for n in path]
                
            if node in visited:
                continue
            visited.add(node)
            
            for next_node in get_neighbors(node, grid_w, grid_h, walls, cell_size, curr_hazards, start_node, goal_node):
                if next_node not in visited:
                    parent[next_node] = node
                    stack.append(next_node)
        return None

    # Try to find a path that avoids hazards
    res = solve((h_coords, h_objs))
    if res is not None:
        return res
    # Fallback: find any path (ignoring hazards, just avoiding walls)
    if h_coords or h_objs:
        return solve((set(), []))
    return None

def find_path_astar(start, goal, grid_w, grid_h, walls, cell_size, hazards=None):
    import heapq
    start_node = get_grid_pos(start, cell_size)
    goal_node = get_grid_pos(goal, cell_size)
    
    # Preprocess hazards
    h_coords = set()
    h_objs = []
    if hazards:
        for h in hazards:
            if isinstance(h, tuple) and len(h) == 2:
                h_coords.add(h)
            elif hasattr(h, 'check_detect'):
                h_objs.append(h)
            else:
                h_coords.add(h)
    h_coords.discard(start_node)
    h_coords.discard(goal_node)
    
    def heuristic(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])
    
    def solve(curr_hazards):
        pq = [(0, start_node)]
        parent = {start_node: None}
        g_score = {start_node: 0}
        iterations = 0
        
        while pq:
            iterations += 1
            if iterations > 10000:
                break
            f, node = heapq.heappop(pq)
            if node == goal_node:
                # Reconstruct path
                path = []
                curr = node
                while curr is not None:
                    path.append(curr)
                    curr = parent[curr]
                path.reverse()
                return [((n[0] + 0.5) * cell_size, (n[1] + 0.5) * cell_size) for n in path]
            
            g = g_score[node]
            for next_node in get_neighbors(node, grid_w, grid_h, walls, cell_size, curr_hazards, start_node, goal_node):
                new_g = g + 1
                if next_node not in g_score or new_g < g_score[next_node]:
                    g_score[next_node] = new_g
                    parent[next_node] = node
                    h = heuristic(next_node, goal_node)
                    heapq.heappush(pq, (new_g + h, next_node))
        return None

    # Try to find a path that avoids hazards
    res = solve((h_coords, h_objs))
    if res is not None:
        return res
    # Fallback: find any path (ignoring hazards, just avoiding walls)
    if h_coords or h_objs:
        return solve((set(), []))
    return None

def find_path_greedy(start, goal, grid_w, grid_h, walls, cell_size, hazards=None):
    import heapq
    start_node = get_grid_pos(start, cell_size)
    goal_node = get_grid_pos(goal, cell_size)
    
    # Preprocess hazards
    h_coords = set()
    h_objs = []
    if hazards:
        for h in hazards:
            if isinstance(h, tuple) and len(h) == 2:
                h_coords.add(h)
            elif hasattr(h, 'check_detect'):
                h_objs.append(h)
            else:
                h_coords.add(h)
    h_coords.discard(start_node)
    h_coords.discard(goal_node)
    
    def heuristic(a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])
    
    def solve(curr_hazards):
        pq = [(heuristic(start_node, goal_node), start_node)]
        parent = {start_node: None}
        iterations = 0
        
        while pq:
            iterations += 1
            if iterations > 10000:
                break
            h, node = heapq.heappop(pq)
            if node == goal_node:
                # Reconstruct path
                path = []
                curr = node
                while curr is not None:
                    path.append(curr)
                    curr = parent[curr]
                path.reverse()
                return [((n[0] + 0.5) * cell_size, (n[1] + 0.5) * cell_size) for n in path]
            
            for next_node in get_neighbors(node, grid_w, grid_h, walls, cell_size, curr_hazards, start_node, goal_node):
                if next_node not in parent:
                    parent[next_node] = node
                    h = heuristic(next_node, goal_node)
                    heapq.heappush(pq, (h, next_node))
        return None

    # Try to find a path that avoids hazards
    res = solve((h_coords, h_objs))
    if res is not None:
        return res
    # Fallback: find any path (ignoring hazards, just avoiding walls)
    if h_coords or h_objs:
        return solve((set(), []))
    return None


