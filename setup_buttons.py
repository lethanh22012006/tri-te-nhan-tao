import pygame
import sys
import json
import os

def main():
    pygame.init()
    w, h = 1280, 720
    screen = pygame.display.set_mode((w, h))
    pygame.display.set_caption("Astra Survival - Setup Menu Buttons")
    
    font = pygame.font.SysFont("Segoe UI", 36, bold=True)
    
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        bg_path = os.path.join(base_dir, "anh", "anh giao dien", "giao dien.png")
        bg_image = pygame.image.load(bg_path).convert()
        bg_image = pygame.transform.scale(bg_image, (w, h))
    except Exception as e:
        print(f"Error loading image: {e}")
        pygame.quit()
        sys.exit()

    options = ["CHƠI", "TIẾP TỤC", "ĐI TIẾP", "TÙY CHỌN", "GIỚI THIỆU", "THOÁT"]
    current_idx = 0
    coords = {}

    running = True
    while running:
        screen.blit(bg_image, (0, 0))
        
        if current_idx < len(options):
            instruction = f"Hãy CLICK CHUỘT vào chính giữa chữ: {options[current_idx]}"
            text_surf = font.render(instruction, True, (255, 255, 0))
            # Draw a black background for text so it's readable
            pygame.draw.rect(screen, (0, 0, 0), (10, 10, text_surf.get_width() + 20, text_surf.get_height() + 10))
            screen.blit(text_surf, (20, 15))
        else:
            instruction = "Đã lưu thành công! Đang thoát..."
            text_surf = font.render(instruction, True, (0, 255, 0))
            pygame.draw.rect(screen, (0, 0, 0), (10, 10, text_surf.get_width() + 20, text_surf.get_height() + 10))
            screen.blit(text_surf, (20, 15))
            pygame.display.flip()
            pygame.time.delay(1500)
            running = False
            
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if current_idx < len(options):
                    mx, my = pygame.mouse.get_pos()
                    coords[options[current_idx]] = {"x": mx, "y": my}
                    current_idx += 1
                    
        pygame.display.flip()

    if len(coords) == len(options):
        with open("button_coords.json", "w", encoding="utf-8") as f:
            json.dump(coords, f, ensure_ascii=False, indent=4)
        print("Tọa độ đã được lưu vào button_coords.json")

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
