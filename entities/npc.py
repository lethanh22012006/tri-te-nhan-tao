import pygame
import math
from core.graphics_helpers import load_image_transparent

class NPC:
    def __init__(self, x, y, npc_id, name, color=(255, 200, 0), image_path=None, image_crop=None):
        self.x = x
        self.y = y
        self.id = npc_id
        self.name = name
        self.color = color
        self.radius = 15
        
        # Load sprite image from file
        self.image = None
        if image_path:
            try:
                raw_img = load_image_transparent(image_path)
                if image_crop:
                    # image_crop = (x_ratio, y_ratio, w_ratio, h_ratio) as fractions of original size
                    iw, ih = raw_img.get_size()
                    cx = int(iw * image_crop[0])
                    cy = int(ih * image_crop[1])
                    cw = int(iw * image_crop[2])
                    ch = int(ih * image_crop[3])
                    cw = min(cw, iw - cx)
                    ch = min(ch, ih - cy)
                    raw_img = raw_img.subsurface(pygame.Rect(cx, cy, cw, ch))
                # Scale to NPC display size (height ~80px)
                img_w, img_h = raw_img.get_size()
                target_h = 80
                scale_factor = target_h / img_h
                target_w = int(img_w * scale_factor)
                self.image = pygame.transform.smoothscale(raw_img, (target_w, target_h))
                self.radius = max(target_w, target_h) // 2
            except Exception as e:
                print(f"[NPC] Failed to load image '{image_path}': {e}")
                self.image = None
        
        # Dialogue system state
        self.current_dialogue = []
        self.quest_dialogues = {
            "initial": [
                f"Ta là {name}.",
                "Chúc cậu may mắn trong cuộc hành trình sắp tới!"
            ]
        }
        
        # Trigger zone
        self.trigger_radius = 60 if self.image else 45
        
    def setup_dialogues(self):
        if self.id == "blacksmith":
            self.quest_dialogues = {
                "l1_intro": [
                    "Chào mừng cậu tỉnh dậy! Cậu cần vũ khí thô sơ để sinh tồn trong Rừng hoang.",
                    "Hãy bước qua cánh cửa Rừng hoang, thu thập 10 Gỗ và 10 Đá.",
                    "Khi có đủ, hãy tự chế tạo 'Vũ khí thô sơ' trong ba lô của mình!",
                    "Chỉ khi có vũ khí, cậu mới có thể phá giải lời nguyền và đi tiếp."
                ],
                "l1_waiting": [
                    "Hãy nhanh chóng tìm đủ 10 Gỗ và 10 Đá trong Rừng hoang để chế tạo vũ khí thô sơ nhé."
                ],
                "l3_intro": [
                    "Chào cậu! Để vượt qua Núi băng khắc nghiệt, vũ khí thô sơ của cậu không đủ đâu.",
                    "Lò rèn của ta ở Núi băng đang thiếu nguyên liệu.",
                    "Hãy tìm và mang về cho ta 10 Quặng sắt và 10 Than ở Núi băng.",
                    "Ta sẽ rèn cho cậu thanh 'Kiếm thép' sắc bén giúp tăng sát thương đáng kể!"
                ],
                "l3_waiting": [
                    "Ta đang đợi 10 Quặng sắt và 10 Than từ Núi băng để rèn vũ khí mới cho cậu đấy!"
                ],
                "l3_complete": [
                    "Tuyệt vời! Thanh kiếm thép này sẽ là người bạn đồng hành đắc lực của cậu.",
                    "Mảnh chìa khóa cổ thứ ba đã được chế tác cùng thanh kiếm này, nhận lấy nó đi!"
                ],
                "l5_intro": [
                    "Trận chiến cuối cùng đã đến! Ta sẽ giúp cậu cường hóa vũ khí lên cấp tối thượng.",
                    "Cậu đã sẵn sàng bước vào Hang ổ rồng lửa chưa?"
                ]
            }
        elif self.id == "healer":
            self.quest_dialogues = {
                "l1_intro": [
                    "Ta là thầy thuốc của thung lũng này.",
                    "Trong khu rừng hoang, có loài thảo dược xanh giúp làm dịu vết thương.",
                    "Hãy thu thập Thảo dược và kết hợp với Nước để tạo ra Thuốc hồi máu nhé."
                ],
                "l2_intro": [
                    "Khí hậu ở Sa mạc cực kỳ nóng và khắc nghiệt. Thanh nhiệt độ của cậu sẽ tăng lên rất nhanh!",
                    "Để chống lại sức nóng, hãy thu thập 10 Da thú và 10 Xương quái từ quái cát sa mạc.",
                    "Ta sẽ may cho cậu bộ 'Áo giáp chống nóng' để ổn định nhiệt độ cơ thể.",
                    "Và đừng quên mang theo thật nhiều Nước bên mình đấy!"
                ],
                "l2_waiting": [
                    "Ta cần 10 Da thú và 10 Xương quái vật để may chiếc Áo giáp chống nóng cho cậu đấy."
                ],
                "l2_complete": [
                    "Hoàn thành rồi! Chiếc áo giáp này sẽ bảo vệ cậu khỏi cái nóng thiêu đốt.",
                    "Ta cũng tìm thấy Mảnh chìa khóa cổ thứ hai này trong lều cát, hãy cầm lấy nó."
                ],
                "l5_intro": [
                    "Trận chiến sắp tới sẽ rất khốc liệt. Hãy cầm lấy những lọ Thuốc siêu hồi phục này!",
                    "Chúc cậu bình an trở về!"
                ]
            }
        elif self.id == "sage":
            self.quest_dialogues = {
                "l1_intro": [
                    "Lời nguyền cổ xưa đang phong ấn thung lũng của chúng ta.",
                    "Để phá giải nó, cậu phải thu thập đủ 4 mảnh chìa khóa cổ từ 4 vùng đất nguy hiểm.",
                    "Sau đó, cánh cổng dẫn vào Hang ổ rồng lửa sẽ mở ra.",
                    "Bắt đầu từ Rừng hoang thôi, hãy tìm Mảnh bùa cổ ở cuối khu rừng!"
                ],
                "l4_intro": [
                    "Cậu đã thu thập được 3 mảnh chìa khóa! Cánh cổng Thành cổ đã mở ra.",
                    "Nơi đó tối tăm và chứa đầy các hiệp sĩ ma canh giữ thư viện cổ.",
                    "Hãy đột nhập vào hầm ngục thành cổ, tránh các bẫy gai và tìm Mảnh chìa khóa thứ tư.",
                    "Chỉ khi đó, cổng Hang rồng mới chính thức mở ra!"
                ],
                "l4_waiting": [
                    "Mảnh chìa khóa cuối cùng nằm sâu dưới hầm ngục Thành cổ bị nguyền rủa. Hãy cẩn thận!"
                ],
                "l4_complete": [
                    "Huyền thoại là có thật! Cổng dung nham Hang rồng lửa đang rung chuyển.",
                    "Đây là lúc kết thúc lời nguyền. Tất cả chúng ta sẽ hỗ trợ cậu!"
                ],
                "l5_intro": [
                    "Tất cả vận mệnh thế giới này nằm trong tay cậu.",
                    "Hãy kết hợp sức mạnh của 4 mảnh chìa khóa cổ để mở phong ấn vũ khí tối thượng!"
                ]
            }
        elif self.id == "guide":
            self.quest_dialogues = {
                "l1_intro": [
                    "Chào mừng đến với Rừng hoang!",
                    "Ta là người dẫn đường. Sói hoang và rắn độc đang thống trị khu rừng này.",
                    "Nhận lấy tấm bản đồ này và hãy bắt đầu thu thập nguyên liệu thô.",
                    "Cảnh giác với những bụi cỏ, quái vật có thể lao ra bất cứ lúc nào!"
                ]
            }

    def get_dialogue(self, stage):
        if stage in self.quest_dialogues:
            return self.quest_dialogues[stage]
        return self.quest_dialogues.get("initial", ["Ta không có gì để nói lúc này."])

    def draw(self, surface):
        time_ms = pygame.time.get_ticks()
        breath = int(math.sin(time_ms * 0.007) * 2)
        
        # If NPC has a loaded sprite image, draw it instead of pixel art
        if self.image:
            img_w, img_h = self.image.get_size()
            # Draw shadow beneath NPC
            shadow_w = int(img_w * 0.6)
            pygame.draw.ellipse(surface, (10, 10, 15), 
                (int(self.x) - shadow_w // 2, int(self.y) + img_h // 2 - 5, shadow_w, 10))
            # Draw image centered on NPC position with breathing animation
            img_rect = self.image.get_rect(center=(int(self.x), int(self.y) + breath))
            surface.blit(self.image, img_rect)
            return
        
        # ---- Fallback: Original pixel art drawing ----
        # 1. Base shadow below NPC
        pygame.draw.ellipse(surface, (10, 10, 15), (self.x - 14, self.y + 10, 28, 7))
        
        # 2. Draw NPC body based on role
        if self.id == "blacksmith":
            # Brown blacksmith apron
            pygame.draw.rect(surface, (80, 50, 30), (self.x - 10, self.y - 4 + breath//2, 20, 16), border_radius=3)
            # Torso/Arms
            pygame.draw.rect(surface, (139, 69, 19), (self.x - 12, self.y - 8 + breath//2, 24, 6), border_radius=1)
            # Head with bandana
            pygame.draw.circle(surface, (230, 180, 150), (int(self.x), int(self.y - 12 + breath)), 10)
            pygame.draw.rect(surface, (200, 30, 30), (int(self.x) - 11, int(self.y - 21 + breath), 22, 5), border_radius=1) # Red Bandana
            # Glowing heavy smithing hammer
            pygame.draw.line(surface, (150, 150, 150), (self.x - 13, self.y + 4), (self.x - 8, self.y - 8), 2)
            pygame.draw.rect(surface, (50, 50, 55), (self.x - 16, self.y - 11, 7, 5), border_radius=1)
            # Hammer hot spark glow
            pygame.draw.circle(surface, (255, 120, 0), (int(self.x - 13), int(self.y - 9)), 2)
            
        elif self.id == "healer":
            # Flowing medicinal robes
            pygame.draw.rect(surface, (30, 85, 75), (self.x - 9, self.y - 4 + breath//2, 18, 16), border_radius=3)
            pygame.draw.rect(surface, (240, 240, 245), (self.x - 4, self.y - 4 + breath//2, 8, 16)) # White cowl
            # Head with green hood
            pygame.draw.circle(surface, (230, 180, 150), (int(self.x), int(self.y - 12 + breath)), 9)
            pygame.draw.ellipse(surface, (20, 70, 60), (self.x - 10, self.y - 22 + breath, 20, 12)) # Hood
            # Glowing health cross badge
            pygame.draw.rect(surface, (220, 30, 80), (self.x - 1, self.y + 1 + breath//2, 2, 7))
            pygame.draw.rect(surface, (220, 30, 80), (self.x - 3, self.y + 3 + breath//2, 7, 2))
            # Poison/Health flask hanging
            pygame.draw.circle(surface, (0, 255, 180), (int(self.x + 10), int(self.y + 5)), 3)
            pygame.draw.line(surface, (255, 255, 255), (self.x + 8, self.y + 5), (self.x + 12, self.y + 5), 1)
            
        elif self.id == "sage":
            # Ancient wizard cloak
            pygame.draw.polygon(surface, (50, 10, 100), [(self.x - 10, self.y + 12), (self.x + 10, self.y + 12), (self.x, self.y - 6)])
            # Head
            pygame.draw.circle(surface, (240, 200, 180), (int(self.x), int(self.y - 8 + breath)), 9)
            # Long white wizard beard
            pygame.draw.polygon(surface, (235, 235, 245), [(self.x - 5, self.y - 4 + breath), (self.x + 5, self.y - 4 + breath), (self.x, self.y + 8 + breath)])
            # Pointed purple magic hat with gold band
            pygame.draw.polygon(surface, (100, 20, 180), [(self.x, self.y - 25 + breath), (self.x - 11, self.y - 14 + breath), (self.x + 11, self.y - 14 + breath)])
            pygame.draw.line(surface, (255, 215, 0), (self.x - 8, self.y - 14 + breath), (self.x + 8, self.y - 14 + breath), 2)
            # Floating magic scroll/book glowing purple
            pulse = int(math.sin(time_ms * 0.01) * 3)
            pygame.draw.rect(surface, (180, 50, 255), (self.x + 10, self.y - 14 + pulse, 10, 8), border_radius=1)
            pygame.draw.rect(surface, (255, 255, 255), (self.x + 12, self.y - 12 + pulse, 6, 4))
            
        elif self.id == "guide":
            # Explorer khaki shirt & brown boots
            pygame.draw.rect(surface, (160, 130, 80), (self.x - 9, self.y - 4 + breath//2, 18, 15), border_radius=2)
            pygame.draw.rect(surface, (90, 60, 30), (self.x - 8, self.y + 10, 16, 4))
            # Head with explorer hat
            pygame.draw.circle(surface, (235, 190, 160), (int(self.x), int(self.y - 11 + breath)), 9)
            pygame.draw.ellipse(surface, (50, 120, 50), (self.x - 12, self.y - 19 + breath, 24, 6)) # Hat brim
            pygame.draw.circle(surface, (40, 100, 40), (int(self.x), int(self.y - 19 + breath)), 6) # Hat crown
            # Small explorer backpack
            pygame.draw.rect(surface, (110, 75, 40), (self.x - 13, self.y - 2 + breath//2, 4, 10), border_radius=1)
            # Glowing lantern in hand
            pygame.draw.line(surface, (100, 100, 100), (self.x + 9, self.y - 2), (self.x + 12, self.y + 6), 2)
            pygame.draw.circle(surface, (255, 220, 0), (int(self.x + 12), int(self.y + 6)), 5)
            pygame.draw.circle(surface, (255, 255, 255), (int(self.x + 12), int(self.y + 6)), 2)
            
        # Draw "!" or "?" above NPC if quest is available/pending
        # Can be implemented in HUD / dialogue trigger.
