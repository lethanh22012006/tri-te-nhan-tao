import pygame
from core.settings import *
from core.graphics_helpers import load_inter_font, draw_neon_rect
from core.sound_manager import SoundManager

class DialogueUI:
    def __init__(self):
        self.font_large = load_inter_font(20)
        self.font_small = load_inter_font(16)
        self.font_bold = load_inter_font(16) # Fix potential bug from previous versions
        self.active = False
        self.npc_name = ""
        self.texts = []
        self.current_idx = 0
        self.char_idx = 0
        self.frame_count = 0
        self.color = C_NEON_CYAN
        
        # Callback for when dialogue ends
        self.completion_callback = None
        
        # Choices list: [{"text": str, "callback": func}]
        self.choices = []
        self.selected_choice = 0
        
        # Slide-up animation
        self.anim_height = 0.0

    def start_dialogue(self, npc_name, texts, color=C_NEON_CYAN, callback=None, choices=None):
        self.active = True
        self.npc_name = npc_name
        self.texts = texts
        self.current_idx = 0
        self.char_idx = 0
        self.frame_count = 0
        self.color = color
        self.completion_callback = callback
        self.choices = choices or []
        self.selected_choice = 0
        self.anim_height = 0.0

    def update(self, dt, autopilot=False):
        if not self.active:
            return
            
        # Animate height slide up
        if self.anim_height < 1.0:
            self.anim_height = min(1.0, self.anim_height + dt * 6.0)
            
        self.frame_count += 1
        
        if autopilot:
            if self.current_idx < len(self.texts):
                if self.char_idx < len(self.texts[self.current_idx]):
                    self.char_idx = len(self.texts[self.current_idx])
                else:
                    if self.current_idx < len(self.texts) - 1:
                        self.current_idx += 1
                        self.char_idx = 0
                    else:
                        if not self.choices:
                            self.close()
                        else:
                            self.select_choice(0)
            return

        # Typewriter effect speed
        if self.frame_count % 2 == 0:
            if self.current_idx < len(self.texts):
                if self.char_idx < len(self.texts[self.current_idx]):
                    self.char_idx += 1

    def handle_input(self, event):
        if not self.active:
            return
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                SoundManager.get_instance().play_sfx("click")
                if self.char_idx < len(self.texts[self.current_idx]):
                    # Finish typing current line immediately
                    self.char_idx = len(self.texts[self.current_idx])
                else:
                    # Move to next line or choices
                    if self.current_idx < len(self.texts) - 1:
                        self.current_idx += 1
                        self.char_idx = 0
                    else:
                        # End dialogue if no choices, or trigger choice
                        if not self.choices:
                            self.close()
            
            # Choice selection keys
            if self.choices and self.current_idx == len(self.texts) - 1 and self.char_idx >= len(self.texts[-1]):
                if event.key == pygame.K_1 and len(self.choices) >= 1:
                    self.select_choice(0)
                elif event.key == pygame.K_2 and len(self.choices) >= 2:
                    self.select_choice(1)
                elif event.key == pygame.K_3 and len(self.choices) >= 3:
                    self.select_choice(2)

    def select_choice(self, idx):
        SoundManager.get_instance().play_sfx("click")
        callback = self.choices[idx].get("callback")
        self.close()
        if callback:
            callback()

    def close(self):
        self.active = False
        if self.completion_callback:
            self.completion_callback()

    def draw(self, surface):
        if not self.active:
            return
            
        w, h = surface.get_size()
        
        box_w = int(w * 0.8)
        box_h_max = 160
        box_h = int(box_h_max * self.anim_height)
        
        if box_h < 10:
            return # Don't draw if tiny
            
        x = (w - box_w) // 2
        y = h - box_h - 40
        
        # Transparent background panel with neon border
        box_rect = pygame.Rect(x, y, box_w, box_h)
        draw_neon_rect(surface, box_rect, (10, 12, 22), self.color, border_width=2, corner_radius=10)
        
        # Clip contents if height is small
        if self.anim_height < 0.8:
            return
            
        # NPC Name Label
        name_surf = self.font_large.render(f"[{self.npc_name}]", True, self.color)
        surface.blit(name_surf, (x + 25, y + 15))
        
        # Render Typewriter Text
        if self.current_idx < len(self.texts):
            current_text = self.texts[self.current_idx][:self.char_idx]
            
            # Word wrapping
            words = current_text.split(' ')
            lines = []
            curr_line = ""
            for word in words:
                test_line = curr_line + word + " "
                if self.font_small.size(test_line)[0] < box_w - 60:
                    curr_line = test_line
                else:
                    lines.append(curr_line)
                    curr_line = word + " "
            lines.append(curr_line)
            
            for i, line in enumerate(lines):
                # Ensure text doesn't overflow container height
                if y + 50 + i * 25 + 20 < y + box_h:
                    txt_surf = self.font_small.render(line, True, C_WHITE)
                    surface.blit(txt_surf, (x + 25, y + 50 + i * 25))
                
        # Render choices if typing finished on the last line
        if self.choices and self.current_idx == len(self.texts) - 1 and self.char_idx >= len(self.texts[-1]):
            cy = y + 85
            for i, choice in enumerate(self.choices):
                choice_txt = f"{i+1}. {choice['text']}"
                ch_surf = self.font_bold.render(choice_txt, True, (255, 215, 0))
                surface.blit(ch_surf, (x + 40, cy))
                cy += 25
        elif self.char_idx >= len(self.texts[self.current_idx]):
            # Prompt to press Space (flickering prompt)
            if (self.frame_count // 20) % 2 == 0:
                prompt_text = "Nhấn SPACE để tiếp tục..." if self.current_idx < len(self.texts) - 1 else "Nhấn SPACE để đóng..."
                p_surf = self.font_small.render(prompt_text, True, (150, 150, 160))
                surface.blit(p_surf, (x + box_w - 220, y + box_h - 30))
