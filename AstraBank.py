import pygame
import sys
import random
from bh_shared import *
from bh_m1 import Level1
from bh_m2 import Level2
from bh_m3 import Level3
from bh_m4 import Level4

pygame.init()
pygame.font.init()

# Setup màn hình
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("NIGHT CITY INFILTRATION")
W, H = screen.get_size()
clock = pygame.time.Clock()

# Fonts (Sử dụng font mặc định nhưng kích thước lớn/nhỏ khác nhau)
try:
    font_title = pygame.font.Font(pygame.font.match_font('consolas', bold=True), 80)
    font_large = pygame.font.Font(pygame.font.match_font('consolas', bold=True), 32)
    font_small = pygame.font.Font(pygame.font.match_font('consolas'), 20)
except:
    font_title = pygame.font.SysFont(None, 80, bold=True)
    font_large = pygame.font.SysFont(None, 32, bold=True)
    font_small = pygame.font.SysFont(None, 20)

dialogue_sys = DialogueSystem(font_large, font_small)
lighting_sys = LightingSystem(W, H)

level1 = Level1(W, H, lighting_sys)
level2 = Level2(W, H, lighting_sys)
level3 = Level3(W, H, lighting_sys)
level4 = Level4(W, H, lighting_sys)

# State Management
state = "intro"  # intro, dialogue, m1, m2, m3, m4
current_mission = 1
tick = 0

# Intro Rain particles
rain = []
for _ in range(150):
    rain.append([random.randint(0, W), random.randint(0, H), random.uniform(10, 20)])

def draw_intro(surface):
    surface.fill((5, 5, 15)) # Nền tối huyền bí cho Intro
    
    # Vẽ mưa rợi (Neon rain)
    for drop in rain:
        pygame.draw.line(surface, (0, 200, 255, 150), (drop[0], drop[1]), (drop[0], drop[1] + drop[2]), 2)
        drop[1] += drop[2]
        if drop[1] > H:
            drop[1] = random.randint(-50, -10)
            drop[0] = random.randint(0, W)

    # Hiệu ứng Neon Title
    title_text = "NIGHT CITY INFILTRATION"
    draw_text_c(surface, title_text, font_title, C_NEON_CYAN, W//2 + 2, H//3 + 2)
    draw_text_c(surface, title_text, font_title, C_WHITE, W//2, H//3)

    subtitle = "A CYBERPUNK STEALTH EXPERIENCE"
    draw_text_c(surface, subtitle, font_large, C_NEON_PINK, W//2, H//3 + 80)

    # Nút bấm nhấp nháy
    if (tick // 30) % 2 == 0:
        draw_text_c(surface, "PRESS [SPACE] TO JACK IN", font_large, C_NEON_GREEN, W//2, H*2//3)

    # Nút thoát
    draw_text_c(surface, "[ESC] TO ABORT", font_small, C_GRAY, W//2, H - 50)

def intro_logic(keys):
    global state
    if keys[pygame.K_SPACE]:
        state = "dialogue"
        # Bắt đầu với hội thoại nhiệm vụ 1
        dialogue_sys.start_dialogue(
            "KẺ MÔI GIỚI",
            [
                "Cẩn thận đấy, khu ổ chuột này không còn như trước đâu.",
                "Bọn bảo vệ đang tuần tra gắt gao. Tìm 3 tệp dữ liệu rồi thoát qua cửa sau.",
                "Đừng để đèn pin của chúng chạm vào cậu. Đi đi!"
            ],
            C_NEON_YELLOW
        )

# ==========================================
# VÒNG LẶP CHÍNH
# ==========================================
running = True
while running:
    clock.tick(FPS)
    tick += 1
    
    keys = pygame.key.get_pressed()
    events = pygame.event.get()
    
    for ev in events:
        if ev.type == pygame.QUIT:
            running = False
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                if state == "intro":
                    running = False
                else:
                    state = "intro"
            
            # Xử lý next line hội thoại
            if ev.key == pygame.K_SPACE and state == "dialogue":
                dialogue_sys.next_line()
                if not dialogue_sys.active:
                    if current_mission == 1:
                        state = "m1"
                    elif current_mission == 2:
                        state = "m2"
                    elif current_mission == 3:
                        state = "m3"
                    elif current_mission == 4:
                        state = "m4"

    # UPDATE LOGIC
    if state == "intro":
        intro_logic(keys)
    elif state == "dialogue":
        dialogue_sys.update()
    elif state == "m1":
        res = level1.update(keys)
        if res == "game_over" and keys[pygame.K_r]:
            level1.reset()
        elif res == "clear" and keys[pygame.K_SPACE]:
            current_mission = 2
            state = "dialogue"
            dialogue_sys.start_dialogue("HACKER", ["Quảng trường Neon đầy rẫy camera đấy.", "Tìm 4 dữ liệu mã hóa rồi chạy nhanh tới điểm thoát trước khi báo động kết thúc!", "Sẵn sàng chưa?"], C_NEON_GREEN)
            
    elif state == "m2":
        res = level2.update(keys)
        if res == "game_over" and keys[pygame.K_r]:
            level2.reset()
        elif res == "clear" and keys[pygame.K_SPACE]:
            current_mission = 3
            state = "dialogue"
            dialogue_sys.start_dialogue("LÍNH ĐÁNH THUÊ", ["Nhà máy này là hang ổ của dự án bí mật.", "Thu thập 5 dữ liệu nghiên cứu. Chú ý các đường ống hơi nước để ẩn nấp."], C_GRAY)
            
    elif state == "m3":
        res = level3.update(keys)
        if res == "game_over" and keys[pygame.K_r]:
            level3.reset()
        elif res == "clear" and keys[pygame.K_SPACE]:
            current_mission = 4
            state = "dialogue"
            dialogue_sys.start_dialogue("THỦ LĨNH", ["Nhiệm vụ cuối cùng. 6 tệp dữ liệu tuyệt mật.", "Căn cứ sẽ phong tỏa hoàn toàn. Chạy qua cây cầu thép để kết thúc việc này!"], C_WHITE)
            
    elif state == "m4":
        res = level4.update(keys)
        if res == "game_over" and keys[pygame.K_r]:
            level4.reset()
        elif res == "clear" and keys[pygame.K_SPACE]:
            state = "intro"
            current_mission = 1
            level1.reset()
            level2.reset()
            level3.reset()
            level4.reset()

    elif state == "game_over":
        # Hỗ trợ cả phím R và Click chuột vào nút
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()
        restart_btn_rect = pygame.Rect(W//2 - 100, H//2 + 60, 200, 50)
        
        if keys[pygame.K_r] or (restart_btn_rect.collidepoint(mouse_pos) and mouse_click[0]):
            if current_mission == 1: level1.reset(); state = "m1"
            elif current_mission == 2: level2.reset(); state = "m2"
            elif current_mission == 3: level3.reset(); state = "m3"
            elif current_mission == 4: level4.reset(); state = "m4"

    # RENDER
    if state == "intro":
        draw_intro(screen)
    elif state == "game_over":
        screen.fill((20, 5, 5)) # Đỏ cực tối
        # Vẽ các vạch nhiễu (glitch effect)
        for _ in range(5):
            pygame.draw.rect(screen, (60, 0, 0), (0, random.randint(0, H), W, random.randint(2, 10)))
        
        # Hiệu ứng tiêu đề thất bại cực lớn
        draw_text_c(screen, "THIẾT BỊ ĐÃ BỊ PHÁ HỦY", font_title, (100, 0, 0), W//2 + 4, H//2 - 86) # Shadow
        draw_text_c(screen, "THIẾT BỊ ĐÃ BỊ PHÁ HỦY", font_title, C_NEON_RED, W//2, H//2 - 90)
        
        draw_text_c(screen, "BẠN ĐÃ THẤT BẠI!", font_large, C_WHITE, W//2, H//2 - 20)
        draw_text_c(screen, "Lính canh đã phát hiện và tiêu diệt bạn.", font_small, C_GRAY, W//2, H//2 + 10)
        
        # Vẽ nút CHƠI LẠI (Restart Button) - Thiết kế nổi bật hơn
        restart_btn_rect = pygame.Rect(W//2 - 120, H//2 + 60, 240, 60)
        mouse_pos = pygame.mouse.get_pos()
        is_hover = restart_btn_rect.collidepoint(mouse_pos)
        btn_color = (255, 50, 50) if is_hover else (180, 0, 0)
        
        pygame.draw.rect(screen, btn_color, restart_btn_rect, border_radius=15)
        pygame.draw.rect(screen, C_WHITE, restart_btn_rect, 3, border_radius=15)
        
        # Chữ trên nút
        btn_font_col = C_WHITE if not is_hover else (255, 255, 0)
        draw_text_c(screen, "THỬ LẠI NGAY", font_large, btn_font_col, W//2, H//2 + 90)
        
        if (tick // 30) % 2 == 0:
            draw_text_c(screen, "Nhấn [R] để khởi động lại nhanh", font_small, C_GRAY, W//2, H//2 + 140)
        
        draw_text_c(screen, "[ESC] ĐỂ THOÁT RA MENU", font_small, C_GRAY, W//2, H - 40)
    elif state == "dialogue":
        screen.fill(C_BG_DARK)
        draw_text_c(screen, "SECURE CONNECTION ESTABLISHED...", font_large, (20, 80, 20), W//2, H//2 - 100)
        dialogue_sys.draw(screen, W, H)
    elif state == "m1":
        level1.draw(screen)
    elif state == "m2":
        level2.draw(screen)
    elif state == "m3":
        level3.draw(screen)
    elif state == "m4":
        level4.draw(screen)

    pygame.display.flip()

pygame.quit()
sys.exit()
