import pygame
import sys
import os
import math
import random
from core.settings import *
from entities.player import Player
from core.hub import HubScene
from levels.level1 import Level1
from levels.level2 import Level2
from levels.level3 import Level3
from levels.level4 import Level4
from levels.level5 import Level5
from ui.hud import HUD
from ui.inventory_ui import InventoryUI
from ui.shop_ui import ShopUI
from ui.dialog import DialogueUI
from ui.menu import MenuUI, PauseUI
from core.save_load import save_game, load_game, has_save_file
from core.sound_manager import SoundManager

QUEST_POOLS = {
    1: [
        {
            "id": "l1_kill_wolves",
            "type": "kill",
            "target_id": "wolf",
            "required": 3,
            "reward_gold": 150,
            "desc": "Diệt Sói hoang",
            "intro_dialogue": [
                "Chào dũng sĩ! Bầy Sói hoang ở bìa rừng đang ngày càng hung tợn.",
                "Cậu có thể giúp tôi tiêu diệt 3 con Sói hoang để làm giảm sự hung hãn của chúng?",
                "Tôi sẽ thưởng cho cậu 150 Vàng! Hãy hết sức cẩn thận nhé."
            ],
            "progress_dialogue": [
                "Bầy sói vẫn chưa rút lui hoàn toàn. Cậu cần hạ gục đủ 3 con Sói hoang.",
                "Hãy cố gắng lên nhé dũng sĩ!"
            ],
            "complete_dialogue": [
                "Thật tuyệt vời! Bầy sói cuối cùng đã lùi bước.",
                "Đây là 150 Vàng như lời hứa. Cảm ơn cậu rất nhiều!"
            ]
        },
        {
            "id": "l1_collect_wood",
            "type": "collect",
            "target_id": "wood",
            "required": 6,
            "reward_gold": 120,
            "desc": "Thu thập Gỗ Rừng",
            "intro_dialogue": [
                "Xin chào! Tôi đang muốn dựng lại hàng rào chắn quanh khu lều trại.",
                "Cậu có thể đốn củi và tìm giúp tôi 6 khối Gỗ Rừng được không?",
                "Khi thu thập đủ, mang lại đây tôi sẽ thưởng cho cậu 120 Vàng!"
            ],
            "progress_dialogue": [
                "Tôi vẫn đang đợi 6 khối Gỗ Rừng của cậu để dựng rào.",
                "Hãy cẩn thận lũ quái vật lúc đốn củi nhé!"
            ],
            "complete_dialogue": [
                "Hàng rào giờ đã chắc chắn hơn nhiều rồi! Cảm ơn cậu.",
                "Hãy nhận lấy 120 Vàng xứng đáng này!"
            ]
        },
        {
            "id": "l1_kill_snakes",
            "type": "kill",
            "target_id": "snake",
            "required": 4,
            "reward_gold": 140,
            "desc": "Diệt Rắn Độc rừng rậm",
            "intro_dialogue": [
                "Chào dũng sĩ! Bầy Rắn Độc trong rừng đang gia tăng nhanh chóng, đe dọa các lối đi.",
                "Cậu giúp tôi tiêu diệt 4 con Rắn Độc ẩn nấp trong bụi rậm nhé?",
                "Tôi sẽ gửi cậu 140 Vàng khi nhiệm vụ hoàn tất!"
            ],
            "progress_dialogue": [
                "Vẫn còn bóng dáng loài rắn bò trườn ngoài kia... Hãy diệt đủ 4 con Rắn Độc.",
                "Hãy cẩn thận nọc độc nguy hiểm của chúng!"
            ],
            "complete_dialogue": [
                "Cảm ơn dũng sĩ! Lối đi trong rừng rậm đã an toàn hơn rồi.",
                "Đây là 140 Vàng phần thưởng của cậu!"
            ]
        },
        {
            "id": "l1_collect_herbs",
            "type": "collect",
            "target_id": "herb",
            "required": 4,
            "reward_gold": 100,
            "desc": "Thu thập Thảo Dược rừng",
            "intro_dialogue": [
                "Xin chào! Trạm y tế của chúng tôi đang thiếu hụt thảo dược chữa thương.",
                "Cậu có thể thu thập giúp tôi 4 cây Thảo Dược tươi từ các bụi cây trong rừng không?",
                "Tôi sẽ trả cậu 100 Vàng làm lộ phí nhé."
            ],
            "progress_dialogue": [
                "Chúng tôi vẫn cần thêm Thảo Dược rừng để cứu chữa thương binh.",
                "Cố gắng tìm đủ 4 cây Thảo Dược giúp tôi nhé."
            ],
            "complete_dialogue": [
                "Những cây thảo dược thật tuyệt vời! Thuốc cứu thương đã sẵn sàng.",
                "Cảm ơn cậu nhiều. Nhận lấy 100 Vàng này nhé!"
            ]
        }
    ],
    2: [
        {
            "id": "l2_kill_scorpions",
            "type": "kill",
            "target_id": "scorpion",
            "required": 3,
            "reward_gold": 250,
            "desc": "Diệt Bọ cạp cát",
            "intro_dialogue": [
                "Sa mạc khắc nghiệt này đầy rẫy nguy hiểm, đặc biệt là lũ Bọ cạp cát cực độc.",
                "Cậu có thể giúp tôi tiêu diệt 3 con Bọ cạp cát để bảo vệ mọi người không?",
                "Phần thưởng là 250 Vàng! Cố lên nhé!"
            ],
            "progress_dialogue": [
                "Cát bụi mịt mù... Bọ cạp cát vẫn đang rình rập ngoài kia.",
                "Hãy tiêu diệt đủ 3 con bọ cạp rồi quay lại gặp tôi."
            ],
            "complete_dialogue": [
                "Cảm ơn trời đất! Đường đi giờ đã bớt nguy hiểm hơn nhiều.",
                "Đây là 250 Vàng dành cho cậu. Thật đáng nể phục!"
            ]
        },
        {
            "id": "l2_collect_herbs",
            "type": "collect",
            "target_id": "herb",
            "required": 4,
            "reward_gold": 200,
            "desc": "Thu thập Thảo Dược",
            "intro_dialogue": [
                "Nhiệt độ nóng rát làm nhiều người ngã bệnh. Tôi cần Thảo Dược để làm thuốc giải nhiệt.",
                "Hãy thu thập cho tôi 4 Thảo Dược mọc quanh ốc đảo cát này nhé.",
                "Tôi sẽ thưởng cho cậu 200 Vàng ngay lập tức!"
            ],
            "progress_dialogue": [
                "Tôi vẫn chưa có đủ 4 Thảo Dược để bào chế thuốc giải.",
                "Hãy cố gắng tìm thêm ở các bụi cỏ xanh rì nhé."
            ],
            "complete_dialogue": [
                "Thảo dược thật tươi ngon! Thuốc giải cứu người đã sẵn sàng.",
                "Gửi cậu 200 Vàng phần thưởng. Cảm ơn cậu nhiều lắm!"
            ]
        },
        {
            "id": "l2_kill_sand_monsters",
            "type": "kill",
            "target_id": "sand_monster",
            "required": 3,
            "reward_gold": 300,
            "desc": "Diệt Quái Cát sa mạc",
            "intro_dialogue": [
                "Nghe đây dũng sĩ, loài Quái Cát đột ngột nổi lên từ lòng đất sa mạc và tấn công thương đội.",
                "Hãy đi tiêu diệt 3 con Quái Cát ẩn hiện dưới những cồn cát hung tợn.",
                "Phần thưởng hậu hĩnh 300 Vàng đang chờ đợi cậu!"
            ],
            "progress_dialogue": [
                "Lũ Quái Cát vẫn ẩn hiện quấy nhiễu cồn cát sa mạc. Hãy diệt đủ 3 con.",
                "Đừng để chúng kéo tuột cậu xuống lòng cát!"
            ],
            "complete_dialogue": [
                "Phi thường quá! Các cồn cát cuối cùng đã yên lặng trở lại.",
                "Gửi cậu 300 Vàng thưởng nóng vì công lao vĩ đại này!"
            ]
        },
        {
            "id": "l2_collect_water",
            "type": "collect",
            "target_id": "water",
            "required": 5,
            "reward_gold": 180,
            "desc": "Thu thập Nước Suối ốc đảo",
            "intro_dialogue": [
                "Nắng nóng thiêu đốt sa mạc làm nguồn nước cạn kiệt. Chúng tôi sắp chết khát rồi!",
                "Cậu có thể đi nhặt giúp tôi 5 bình Nước Suối rải rác quanh các ốc đảo sa mạc được không?",
                "Có đủ nước tôi sẽ trả cậu 180 Vàng sòng phẳng!"
            ],
            "progress_dialogue": [
                "Cổ họng tôi khô rát quá... Có đủ 5 bình Nước Suối chưa cậu?",
                "Tìm quanh hồ nước ốc đảo sẽ có rất nhiều đấy!"
            ],
            "complete_dialogue": [
                "Aaa... Thật mát lành! Dòng nước mát rượi này cứu mạng cả đoàn thương nhân.",
                "Xin đa tạ! Đây là 180 Vàng như cam kết!"
            ]
        }
    ],
    3: [
        {
            "id": "l3_kill_yetis",
            "type": "kill",
            "target_id": "yeti_minion",
            "required": 2,
            "reward_gold": 300,
            "desc": "Diệt Yeti con",
            "intro_dialogue": [
                "Lũ Yeti tuyết khổng lồ đang phong tỏa đỉnh núi băng lạnh giá này.",
                "Hãy hạ gục 2 Yeti con để chọc thủng đội hình tuần tra của chúng được không?",
                "Tôi sẽ tặng cậu 300 Vàng làm lộ phí hành trình!"
            ],
            "progress_dialogue": [
                "Cái lạnh sắp đóng băng tất cả rồi! Cậu đã diệt đủ 2 Yeti con chưa?",
                "Hãy giữ ấm cơ thể và hoàn thành nhiệm vụ nhé."
            ],
            "complete_dialogue": [
                "Dũng cảm lắm! Sức ấm chiến đấu của cậu đã xua tan băng giá.",
                "Nhận lấy 300 Vàng này và giữ lửa chiến đấu nhé!"
            ]
        },
        {
            "id": "l3_collect_ore",
            "type": "collect",
            "target_id": "ore",
            "required": 4,
            "reward_gold": 280,
            "desc": "Thu thập Quặng Sắt",
            "intro_dialogue": [
                "Lò sưởi của tôi sắp hết nguyên liệu chịu nhiệt để gia cố binh khí.",
                "Hãy khai thác giúp tôi 4 Quặng Sắt quý hiếm từ các vách đá đóng băng nhé.",
                "Tôi hứa sẽ trả cậu 280 Vàng sòng phẳng!"
            ],
            "progress_dialogue": [
                "Ngọn lửa đang yếu dần... Tôi vẫn đang đợi 4 Quặng Sắt từ cậu.",
                "Đừng để lò rèn bị nguội lạnh nhé."
            ],
            "complete_dialogue": [
                "Kim loại chất lượng cao! Lò rèn lại rực đỏ rồi!",
                "Đây là 280 Vàng thưởng cho sự kiên trì của cậu!"
            ]
        },
        {
            "id": "l3_kill_yeti_boss",
            "type": "kill",
            "target_id": "yeti_boss",
            "required": 1,
            "reward_gold": 600,
            "desc": "Diệt Yeti Chúa tể",
            "intro_dialogue": [
                "Cứu tinh ơi! Con Yeti Chúa Tể khổng lồ đang ngự trị ở cuối đỉnh núi băng lạnh giá.",
                "Sức mạnh của nó đang làm bão tuyết ngày một khủng khiếp. Hãy tiêu diệt nó!",
                "Chiến công này sẽ được đổi lấy 600 Vàng danh giá!"
            ],
            "progress_dialogue": [
                "Bão tuyết vẫn đang gầm rú... Yeti Chúa Tể vẫn chưa ngã xuống!",
                "Hãy giữ ấm cơ thể bên đống lửa và dũng cảm chiến thắng nó."
            ],
            "complete_dialogue": [
                "Tiếng gầm thét kinh hoàng của Yeti Chúa Tể đã dứt! Bão tuyết đã tan rồi!",
                "Thật là một kỳ tích vô song! Đây là 600 Vàng xứng đáng nhất."
            ]
        },
        {
            "id": "l3_collect_coal",
            "type": "collect",
            "target_id": "coal",
            "required": 5,
            "reward_gold": 250,
            "desc": "Thu thập Than Đá núi tuyết",
            "intro_dialogue": [
                "Lò sưởi của dân làng sắp cạn kiệt năng lượng giữa đêm tuyết cắt da cắt thịt.",
                "Khai thác giùm tôi 5 Than Đá từ những vách đá đóng băng để giữ ấm lò sưởi được không?",
                "Gia đình tôi sẽ trả ơn cậu 250 Vàng nồng ấm!"
            ],
            "progress_dialogue": [
                "Lạnh quá... Lò sưởi sắp tắt hẳn rồi. Hãy tìm đủ 5 Than Đá cứu dân làng.",
                "Chúng mọc rất nhiều ở các mạch quặng núi tuyết đó."
            ],
            "complete_dialogue": [
                "Lửa hồng đã bùng cháy ấm áp! Cả làng thoát nạn đóng băng rồi.",
                "Gửi cậu 250 Vàng lòng thành kính từ gia đình chúng tôi!"
            ]
        }
    ],
    4: [
        {
            "id": "l4_kill_knights",
            "type": "kill",
            "target_id": "death_knight",
            "required": 2,
            "reward_gold": 400,
            "desc": "Diệt Hiệp sĩ ma",
            "intro_dialogue": [
                "Thành cổ hoang tàn này bị nguyền rủa bởi những linh hồn vong vất của các Hiệp sĩ ma.",
                "Tiêu diệt 2 Hiệp sĩ ma để giải tỏa bớt nỗi u uất ngàn năm của lâu đài này nhé.",
                "Tôi sẽ thưởng cho cậu 400 Vàng hậu hĩnh!"
            ],
            "progress_dialogue": [
                "Bóng tối hắc ám vẫn dày đặc. Hãy tiêu diệt đủ 2 Hiệp sĩ ma.",
                "Cần thận với kiếm thuật quỷ dị của chúng!"
            ],
            "complete_dialogue": [
                "Thật phi thường! Tiếng gươm đao hắc ám đã câm lặng.",
                "Nhận lấy 400 Vàng phần thưởng oanh liệt của cậu!"
            ]
        },
        {
            "id": "l4_collect_coal",
            "type": "collect",
            "target_id": "coal",
            "required": 5,
            "reward_gold": 350,
            "desc": "Thu thập Than Đá",
            "intro_dialogue": [
                "Để thắp sáng các ngọn đuốc cổ linh thiêng, tôi cần Than Đá đen tuyền của di tích.",
                "Cậu có thể tìm giúp tôi 5 viên Than Đá rải rác trong di tích được không?",
                "Phần thưởng xứng đáng dành cho cậu là 350 Vàng!"
            ],
            "progress_dialogue": [
                "Bóng tối đang dần chiếm ưu thế. Tôi cần đủ 5 viên Than Đá.",
                "Hãy tìm kiếm kỹ ở các góc tường đổ nát nhé!"
            ],
            "complete_dialogue": [
                "Ánh lửa linh thiêng đã bùng cháy rực rỡ, xua tan tà khí!",
                "Cảm ơn dũng sĩ. Gửi cậu 350 Vàng tôn kính!"
            ]
        },
        {
            "id": "l4_kill_skeletons",
            "type": "kill",
            "target_id": "skeleton",
            "required": 4,
            "reward_gold": 320,
            "desc": "Diệt Bộ Xương Cổ thành hoang",
            "intro_dialogue": [
                "Bóng tối tà ác trỗi dậy! Lũ Bộ Xương Cổ đang bò ra từ các hầm mộ sâu trong lâu đài.",
                "Hãy thanh trừng 4 Bộ Xương Cổ để trả lại sự yên nghỉ thanh tịnh cho nơi này.",
                "Nhận lấy 320 Vàng sau khi hoàn thành thanh tẩy bóng tối!"
            ],
            "progress_dialogue": [
                "Lũ xương khô vẫn đang lạo xạo di chuyển... Hãy thanh trừng đủ 4 con Bộ Xương Cổ.",
                "Hãy cẩn thận những mũi tên rỉ sét của chúng!"
            ],
            "complete_dialogue": [
                "Tốt lắm! Sự thanh bình linh thiêng của thánh đường cổ đang dần trở lại.",
                "Cảm ơn dũng sĩ. Gửi cậu 320 Vàng phần thưởng oai hùng."
            ]
        },
        {
            "id": "l4_collect_ore",
            "type": "collect",
            "target_id": "ore",
            "required": 4,
            "reward_gold": 300,
            "desc": "Thu thập Quặng Sắt Cổ",
            "intro_dialogue": [
                "Sức mạnh hắc ám từ di tích lâu đài đã ăn mòn hết vũ khí phòng thủ của chúng tôi.",
                "Hãy giúp tôi tìm hoặc đoạt lấy 4 Quặng Sắt Cổ để rèn đúc lại các lưỡi gươm phòng ngự.",
                "Tôi sẽ đền đáp cho sự giúp đỡ này bằng 300 Vàng lấp lánh!"
            ],
            "progress_dialogue": [
                "Cơn bão hắc ám sắp đổ bộ... Tôi cần đủ 4 Quặng Sắt Cổ để gia cố vũ khí phòng vệ.",
                "Lũ quái vật thành cổ thỉnh thoảng cũng mang theo quặng sắt đấy!"
            ],
            "complete_dialogue": [
                "Tuyệt diệu! Chất thép cổ kính thật rắn rỏi và mạnh mẽ.",
                "Nhận lấy 300 Vàng này nhé dũng sĩ. Lâu đài biết ơn cậu!"
            ]
        }
    ],
    5: [
        {
            "id": "l5_kill_dragon",
            "type": "kill",
            "target_id": "fire_dragon",
            "required": 1,
            "reward_gold": 1000,
            "desc": "Tiêu diệt Rồng Lửa",
            "intro_dialogue": [
                "Thời khắc quyết định đã tới! Rồng Lửa Thượng Cổ đang ngự trị giữa dung nham nóng bỏng.",
                "Hãy đánh bại Rồng Lửa để chấm dứt chuỗi tai ương hủy diệt thế giới này!",
                "Tôi sẽ vinh danh cậu khắp giang sơn và trao tặng 1000 Vàng!"
            ],
            "progress_dialogue": [
                "Rồng Lửa vẫn đang khè ra biển lửa dung nham thiêu đốt!",
                "Hãy vững tin dũng sĩ, thế giới này đặt niềm tin vào cậu!"
            ],
            "complete_dialogue": [
                "Tiếng gầm cuối cùng của Rồng Lửa đã tắt! Bình minh vĩnh hằng đã trở lại!",
                "Chiến công vĩ đại này sẽ được lưu danh thiên cổ! Đây là 1000 Vàng danh sự!"
            ]
        },
        {
            "id": "l5_kill_scorpions",
            "type": "kill",
            "target_id": "scorpion",
            "required": 4,
            "reward_gold": 400,
            "desc": "Diệt Bọ cạp lửa sào huyệt",
            "intro_dialogue": [
                "Sào huyệt dung nham đang bị bủa vây bởi lũ Bọ cạp lửa cực độc khổng lồ.",
                "Hãy tiêu diệt 4 con Bọ cạp lửa để khai thông con đường tiến sâu vào hang ổ rồng.",
                "Tôi sẽ thưởng nóng cho cậu 400 Vàng chói lọi!"
            ],
            "progress_dialogue": [
                "Loài bọ cạp lửa khè ra tàn lửa vẫn đang rình rập ở các bờ đá dung nham. Hãy diệt đủ 4 con.",
                "Cẩn thận nọc độc lửa của chúng!"
            ],
            "complete_dialogue": [
                "Tuyệt vời! Con đường hành quân cuối cùng đã an toàn hơn.",
                "Nhận lấy 400 Vàng quả cảm của cậu!"
            ]
        },
        {
            "id": "l5_kill_sand_monsters",
            "type": "kill",
            "target_id": "sand_monster",
            "required": 4,
            "reward_gold": 450,
            "desc": "Diệt Quái Cát sào huyệt",
            "intro_dialogue": [
                "Những con Quái Cát dung nham đột biến đang bảo vệ ngai vàng của Rồng Lửa.",
                "Tiêu diệt 4 con Quái Cát dung nham để làm suy yếu thế lực của Rồng Lửa Thượng Cổ.",
                "Tôi sẽ phong thưởng cho cậu 450 Vàng lấp lánh!"
            ],
            "progress_dialogue": [
                "Lực lượng hộ vệ rồng vẫn còn rất đông. Hãy diệt đủ 4 con Quái Cát dung nham.",
                "Hãy cố gắng lên, thời khắc lịch sử sắp cận kề!"
            ],
            "complete_dialogue": [
                "Hộ vệ của Rồng đã bị tiêu diệt! Trận chiến cuối cùng đã đến rất gần.",
                "Gửi cậu 450 Vàng để chuẩn bị hành trang tốt nhất!"
            ]
        }
    ]
}

class Game:

    def __init__(self):
        # Set window resolution to a premium 1280x720
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Astra Survival - Trò Chơi Sinh Tồn Việt Nam")
        
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Initialize SoundManager and start BGM
        self.sound_mgr = SoundManager.get_instance()
        self.sound_mgr.play_bgm()
        
        # State machine: MENU, HUB, LEVEL, GAME_OVER, VICTORY
        self.state = "MENU"
        self.paused = False
        
        # Core Player instantiation
        self.player = Player(480, 470)
        
        # Scenes instantiation
        self.hub = HubScene(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.current_level = None
        self.current_level_idx = 0
        
        # UI Instantiations
        self.hud_ui = HUD()
        self.inventory_ui = InventoryUI()
        self.shop_ui = ShopUI()
        self.dialog_ui = DialogueUI()
        self.menu_ui = MenuUI()
        self.pause_ui = PauseUI()
        
        # Interaction target
        self.active_npc = None

        # State transition variables
        self.transition_state = None  # None, "fading_out", "fading_in"
        self.transition_alpha = 0.0
        self.transition_target_state = None
        self.transition_target_level_idx = None
        
        # Cyberpunk System settings and Story variables
        self.settings = {
            "sound": True,
            "control_mode": "manual",
            "ai_algorithm": "BFS"
        }
        self.show_opening_story = False
        self.options_caller = "MENU"
        self.pre_options_state = "MENU"

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # seconds per frame
            
            # 1. Event Handling
            events = pygame.event.get()
            self.handle_events(events)
            
            # 2. Logic Updates
            self.update(dt, events)
            
            # 3. Screen Rendering
            self.draw(dt)
            
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()

    def handle_events(self, events):
        for ev in events:
            if ev.type == pygame.QUIT:
                self.running = False
                
            # Block interactions during transition screen
            if self.transition_state is not None:
                continue
                
            if self.state == "MENU":
                action = self.menu_ui.handle_main_menu(ev, has_save_file())
                if action:
                    self.sound_mgr.play_sfx("click")
                if action == "CHƠI":
                    # Start a new game
                    self.player = Player(480, 470)
                    self.player.autopilot = (self.settings["control_mode"] == "auto")
                    self.player.ai_algorithm = self.settings["ai_algorithm"]
                    self.show_opening_story = True
                    self.trigger_transition("HUB")
                elif action in ["TIẾP TỤC", "ĐI TIẾP"]:
                    # Load game if exists, else start fresh
                    loaded_idx = load_game(self.player)
                    if loaded_idx is not None:
                        if loaded_idx == 0:
                            self.trigger_transition("HUB")
                        else:
                            self.trigger_transition("LEVEL", loaded_idx)
                    else:
                        self.player = Player(480, 470)
                        self.trigger_transition("HUB")
                    # Sync loaded player settings
                    self.player.autopilot = (self.settings["control_mode"] == "auto")
                    self.player.ai_algorithm = self.settings["ai_algorithm"]
                elif action == "CÀI ĐẶT":
                    self.options_caller = "MENU"
                    self.state = "OPTIONS"
                elif action == "GIỚI THIỆU":
                    self.state = "ABOUT"
                elif action == "THOÁT":
                    self.running = False
                    
            elif self.state == "OPTIONS":
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    self.sound_mgr.play_sfx("click")
                    if getattr(self, "options_caller", "MENU") == "PAUSED":
                        self.state = self.pre_options_state
                        self.paused = True
                    else:
                        self.state = "MENU"
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    w, h = self.screen.get_size()
                    panel_w, panel_h = 750, 450
                    panel_x = (w - panel_w) // 2
                    panel_y = (h - panel_h) // 2
                    
                    btn_sound_on = pygame.Rect(panel_x + 280, panel_y + 85, 140, 40)
                    btn_sound_off = pygame.Rect(panel_x + 440, panel_y + 85, 140, 40)
                    
                    btn_ctrl_manual = pygame.Rect(panel_x + 280, panel_y + 165, 180, 40)
                    btn_ctrl_auto = pygame.Rect(panel_x + 480, panel_y + 165, 180, 40)
                    
                    btn_ai_bfs = pygame.Rect(panel_x + 280, panel_y + 245, 90, 40)
                    btn_ai_dfs = pygame.Rect(panel_x + 385, panel_y + 245, 90, 40)
                    btn_ai_greedy = pygame.Rect(panel_x + 490, panel_y + 245, 105, 40)
                    btn_ai_astar = pygame.Rect(panel_x + 610, panel_y + 245, 80, 40)
                    
                    btn_back = pygame.Rect(w // 2 - 100, panel_y + 350, 200, 45)
                    
                    mouse_pos = ev.pos
                    if btn_sound_on.collidepoint(mouse_pos):
                        self.settings["sound"] = True
                        self.sound_mgr.set_muted(False)
                        self.sound_mgr.play_sfx("click")
                    elif btn_sound_off.collidepoint(mouse_pos):
                        self.settings["sound"] = False
                        self.sound_mgr.set_muted(True)
                        self.sound_mgr.play_sfx("click")
                    elif btn_ctrl_manual.collidepoint(mouse_pos):
                        self.settings["control_mode"] = "manual"
                        self.player.autopilot = False
                        self.sound_mgr.play_sfx("click")
                    elif btn_ctrl_auto.collidepoint(mouse_pos):
                        self.settings["control_mode"] = "auto"
                        self.player.autopilot = True
                        self.sound_mgr.play_sfx("click")
                    elif btn_ai_bfs.collidepoint(mouse_pos):
                        self.settings["ai_algorithm"] = "BFS"
                        self.player.ai_algorithm = "BFS"
                        self.sound_mgr.play_sfx("click")
                    elif btn_ai_dfs.collidepoint(mouse_pos):
                        self.settings["ai_algorithm"] = "DFS"
                        self.player.ai_algorithm = "DFS"
                        self.sound_mgr.play_sfx("click")
                    elif btn_ai_greedy.collidepoint(mouse_pos):
                        self.settings["ai_algorithm"] = "Greedy"
                        self.player.ai_algorithm = "Greedy"
                        self.sound_mgr.play_sfx("click")
                    elif btn_ai_astar.collidepoint(mouse_pos):
                        self.settings["ai_algorithm"] = "A*"
                        self.player.ai_algorithm = "A*"
                        self.sound_mgr.play_sfx("click")
                    elif btn_back.collidepoint(mouse_pos):
                        self.sound_mgr.play_sfx("click")
                        if getattr(self, "options_caller", "MENU") == "PAUSED":
                            self.state = self.pre_options_state
                            self.paused = True
                        else:
                            self.state = "MENU"
                        
            elif self.state == "ABOUT":
                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    self.sound_mgr.play_sfx("click")
                    self.state = "MENU"
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    self.sound_mgr.play_sfx("click")
                    self.state = "MENU"
                    
            elif self.paused:
                pause_action = self.pause_ui.handle(ev)
                if pause_action:
                    self.sound_mgr.play_sfx("click")
                if pause_action == "TIẾP TỤC":
                    self.paused = False
                elif pause_action == "CÀI ĐẶT":
                    self.options_caller = "PAUSED"
                    self.pre_options_state = self.state
                    self.state = "OPTIONS"
                    self.paused = False
                elif pause_action == "LƯU GAME":
                    save_game(self.player, self.current_level_idx)
                    self.paused = False
                elif pause_action == "VỀ SẢNH HUB":
                    self.paused = False
                    self.trigger_transition("HUB")
                elif pause_action == "THOÁT":
                    self.running = False
                    
            elif self.dialog_ui.active:
                self.dialog_ui.handle_input(ev)
                
            elif self.shop_ui.active:
                if ev.type == pygame.KEYDOWN and ev.key in [pygame.K_ESCAPE, pygame.K_i, pygame.K_TAB, pygame.K_b]:
                    self.shop_ui.close()
                
            elif self.inventory_ui.active:
                # Let inventory handle keyboard closes
                if ev.type == pygame.KEYDOWN and ev.key in [pygame.K_i, pygame.K_TAB]:
                    self.inventory_ui.active = False
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if self.hud_ui.bag_btn_rect.collidepoint(ev.pos):
                        self.sound_mgr.play_sfx("click")
                        self.inventory_ui.active = False
                    elif self.hud_ui.settings_btn_rect.collidepoint(ev.pos):
                        self.sound_mgr.play_sfx("click")
                        self.inventory_ui.active = False
                        self.options_caller = "PAUSED"
                        self.pre_options_state = self.state
                        self.state = "OPTIONS"
                        self.paused = False
                    
            else:
                # Gameplay active keys
                if ev.type == pygame.KEYDOWN:
                    if ev.key in [pygame.K_i, pygame.K_TAB]:
                        self.sound_mgr.play_sfx("click")
                        self.inventory_ui.active = True
                        self.inventory_ui.selected_slot = None
                    elif ev.key == pygame.K_ESCAPE:
                        self.sound_mgr.play_sfx("click")
                        self.paused = True
                    elif ev.key == pygame.K_e:
                        self.sound_mgr.play_sfx("click")
                        self.trigger_interaction()
                    elif ev.key == pygame.K_b:
                        self.sound_mgr.play_sfx("click")
                        self.shop_ui.open()
                    elif ev.key == pygame.K_p:
                        self.player.autopilot = not getattr(self.player, 'autopilot', False)
                        self.settings["control_mode"] = "auto" if self.player.autopilot else "manual"
                elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if self.hud_ui.settings_btn_rect.collidepoint(ev.pos):
                        self.sound_mgr.play_sfx("click")
                        self.options_caller = "PAUSED"
                        self.pre_options_state = self.state
                        self.state = "OPTIONS"
                        self.paused = False
                    elif self.hud_ui.bag_btn_rect.collidepoint(ev.pos):
                        self.sound_mgr.play_sfx("click")
                        self.inventory_ui.active = True
                        self.inventory_ui.selected_slot = None
                    elif self.check_npc_click(ev.pos):
                        self.sound_mgr.play_sfx("click")

                        
        # Pass events to inventory/shop UIs if active
        if self.inventory_ui.active:
            self.inventory_ui.update(events, self.player)
        if self.shop_ui.active:
            self.shop_ui.update(events, self.player)

    def trigger_interaction(self):
        # NPC interaction check
        closest_npc = None
        closest_dist = 9999
        
        npcs_list = self.hub.npcs if self.state == "HUB" else (self.current_level.npcs if self.current_level else [])
        
        for npc in npcs_list:
            dist = math.hypot(npc.x - self.player.x, npc.y - self.player.y)
            if dist < npc.trigger_radius and dist < closest_dist:
                closest_npc = npc
                closest_dist = dist
                
        if closest_npc:
            self.active_npc = closest_npc
            if self.state == "LEVEL":
                self.handle_npc_quest_interaction(closest_npc)
            else:
                # Determine dialogue stage based on game progression
                stage = self.get_dialogue_stage(closest_npc)
                
                # Setup custom callback when dialogue completes
                callback = lambda: self.handle_dialogue_complete(closest_npc, stage)
                
                self.dialog_ui.start_dialogue(
                    closest_npc.name,
                    closest_npc.get_dialogue(stage),
                    closest_npc.color,
                    callback
                )

    def get_dialogue_stage(self, npc):
        num_keys = len(self.player.key_fragments)
        
        if npc.id == "blacksmith":
            if num_keys == 0:
                return "l1_intro"
            elif num_keys == 1:
                return "l1_waiting"
            elif num_keys == 2:
                # Needs metal weapon upgrade
                if self.player.equipped_weapon == "metal_weapon":
                    return "l3_complete"
                else:
                    return "l3_intro"
            elif num_keys >= 4:
                return "l5_intro"
                
        elif npc.id == "healer":
            if num_keys == 0:
                return "l1_intro"
            elif num_keys == 1:
                if self.player.equipped_armor == "heat_armor":
                    return "l2_complete"
                else:
                    return "l2_intro"
            elif num_keys >= 4:
                return "l5_intro"
                
        elif npc.id == "sage":
            if num_keys == 0:
                return "l1_intro"
            elif num_keys == 3:
                return "l4_intro"
            elif num_keys >= 4:
                return "l5_intro"
                
        elif npc.id == "guide":
            return "l1_intro"
            
        return "initial"

    def handle_dialogue_complete(self, npc, stage):
        # Grant rewards / transition quest logs upon completing dialogue stages
        if npc.id == "healer" and stage == "l2_complete":
            if "key_fragment_2" not in self.player.key_fragments:
                self.player.key_fragments.append("key_fragment_2")
                self.player.active_quests.append("Leo Núi Băng & tìm Than, Sắt rèn kiếm")
        elif npc.id == "blacksmith" and stage == "l3_complete":
            if "key_fragment_3" not in self.player.key_fragments:
                self.player.key_fragments.append("key_fragment_3")
                self.player.active_quests.append("Đột nhập Thành Cổ lấy Chìa khóa 4")
        elif npc.id == "sage" and stage == "l4_complete":
            if "key_fragment_4" not in self.player.key_fragments:
                self.player.key_fragments.append("key_fragment_4")
                self.player.active_quests.append("Tiến vào Hang ổ tiêu diệt Rồng lửa!")
        elif npc.id == "healer" and stage == "l5_intro":
            # Give free full heal & 2 potions
            self.player.health = self.player.max_health
            self.player.add_item("food", "Thịt Súp Hồi HP", 3, "consumable")
            
        self.active_npc = None

    def check_npc_click(self, mouse_pos):
        if self.dialog_ui.active or self.shop_ui.active or self.inventory_ui.active or self.paused:
            return False
            
        if self.state == "LEVEL" and self.current_level:
            map_x = mouse_pos[0] + getattr(self.current_level, 'camera_offset_x', 0)
            map_y = mouse_pos[1] + getattr(self.current_level, 'camera_offset_y', 0)
            for npc in self.current_level.npcs:
                dist = math.hypot(npc.x - map_x, npc.y - map_y)
                if dist <= 30:
                    self.handle_npc_quest_interaction(npc)
                    return True
        elif self.state == "HUB":
            for npc in self.hub.npcs:
                dist = math.hypot(npc.x - mouse_pos[0], npc.y - mouse_pos[1])
                if dist <= 30:
                    self.active_npc = npc
                    stage = self.get_dialogue_stage(npc)
                    callback = lambda: self.handle_dialogue_complete(npc, stage)
                    self.dialog_ui.start_dialogue(
                        npc.name,
                        npc.get_dialogue(stage),
                        npc.color,
                        callback
                    )
                    return True
        return False

    def handle_npc_quest_interaction(self, npc):
        player = self.player
        lvl_idx = self.current_level_idx
        
        dialogue_lines = []
        
        if lvl_idx == 1:
            collected = player.current_quest.get("collected", {}) if player.current_quest else {}
            wood_count = collected.get("wood", 0)
            stone_count = collected.get("stone", 0)
            boss_alive = hasattr(self.current_level, 'boss') and self.current_level.boss and self.current_level.boss.active
            
            if wood_count < 10 or stone_count < 10:
                dialogue_lines = [
                    "Chào cậu! Để sinh tồn trong Rừng hoang, cậu cần thu thập nguyên liệu và chế tạo vũ khí.",
                    "Hãy đi khai thác các cây cổ thụ và mỏ đá trong rừng này để thu thập đủ 10 Gỗ và 10 Đá.",
                    f"Hiện tại cậu đang có: Gỗ ({wood_count}/10), Đá ({stone_count}/10).",
                    "Hãy cẩn thận đề phòng bầy sói hoang và rắn độc ẩn nấp nhé!"
                ]
            else:
                if player.equipped_weapon is None or player.equipped_weapon == "":
                    dialogue_lines = [
                        "Tuyệt vời! Cậu đã thu thập đủ 10 Gỗ và 10 Đá.",
                        "Hãy mở Ba lô (phím I) và nhấn vào nút 'Chế tạo' để tạo ra Vũ khí thô sơ ngay!",
                        "Có vũ khí rồi, cậu mới có thể chiến đấu với Sói Chúa ở phía đông bản đồ."
                    ]
                elif boss_alive:
                    dialogue_lines = [
                        "Cậu đã trang bị Vũ khí thô sơ!",
                        "Bây giờ hãy dũng cảm tiến về phía đông bản đồ, tìm và tiêu diệt Sói Chúa để mở cánh cổng Rừng hoang nhé!"
                    ]
                else:
                    dialogue_lines = [
                        "Sói Chúa hung tợn đã bị tiêu diệt! Cánh cổng thời không đã mở ra ở rìa phía đông bản đồ.",
                        "Hãy di chuyển về phía đông và bước qua cánh cổng để trở về Sảnh chính!"
                    ]
                    
        elif lvl_idx == 2:
            collected = player.current_quest.get("collected", {}) if player.current_quest else {}
            hide_count = collected.get("hide", 0)
            bone_count = collected.get("bone", 0)
            boss_alive = hasattr(self.current_level, 'boss') and self.current_level.boss and self.current_level.boss.active
            
            if hide_count < 10 or bone_count < 10:
                dialogue_lines = [
                    "Khí hậu sa mạc này vô cùng nóng rực. Nếu nhiệt độ cơ thể quá cao, cậu sẽ mất HP liên tục!",
                    "Hãy tiêu diệt quái cát sa mạc và bọ cạp cát để thu thập 10 Da thú và 10 Xương quái vật.",
                    f"Hiện tại cậu đang có: Da thú ({hide_count}/10), Xương quái ({bone_count}/10).",
                    "Ta sẽ dùng chúng để may cho cậu chiếc Áo giáp chống nóng để ổn định thân nhiệt."
                ]
            else:
                if player.equipped_armor != "heat_armor" and player.count_item("heat_armor") == 0:
                    dialogue_lines = [
                        "Tuyệt vời! Cậu đã thu thập đủ 10 Da thú và 10 Xương quái vật.",
                        "Hãy mở Ba lô (phím I) và chế tạo bộ 'Áo giáp chống nóng' ngay để bảo vệ cơ thể khỏi cái nóng thiêu đốt!",
                        "Sau đó, hãy đi tìm và hạ gục Quái Cát Chúa khổng lồ ở phía đông sa mạc!"
                    ]
                elif boss_alive:
                    dialogue_lines = [
                        "Cậu đã được trang bị Áo giáp chống nóng! Hãy giữ cơ thể mát mẻ.",
                        "Hãy tiến về phía đông bản đồ, tiêu diệt Quái Cát Chúa để mở cánh cổng thoát sa mạc!"
                    ]
                else:
                    dialogue_lines = [
                        "Quái Cát Chúa đã bị tiêu diệt! Cổng dịch chuyển đã xuất hiện ở phía đông sa mạc.",
                        "Cậu có thể bước qua cổng dịch chuyển đó để quay về Sảnh chính!"
                    ]
                    
        elif lvl_idx == 3:
            collected = player.current_quest.get("collected", {}) if player.current_quest else {}
            ore_count = collected.get("ore", 0)
            coal_count = collected.get("coal", 0)
            boss_alive = any(m.type == "yeti_boss" and m.active for m in self.current_level.monsters) if self.current_level else True
            
            if ore_count < 10 or coal_count < 10:
                dialogue_lines = [
                    "Chào cậu! Để sinh tồn trên đỉnh Núi băng tuyết lạnh giá này, vũ khí thô sơ là không đủ.",
                    "Hãy khai thác các mạch quặng sắt và than đóng băng trên núi tuyết.",
                    f"Ta cần 10 Quặng sắt và 10 Than. Hiện tại cậu có: Sắt ({ore_count}/10), Than ({coal_count}/10).",
                    "Ta sẽ rèn cho cậu thanh 'Kiếm thép' sắc bén giúp gia tăng sát thương cực lớn!"
                ]
            else:
                has_metal = player.equipped_weapon in ["metal_weapon", "ultimate_weapon", "dark_dreadblade", "wave_sword"] or player.count_item("metal_weapon") > 0
                if not has_metal:
                    dialogue_lines = [
                        "Nguyên liệu đã sẵn sàng! Hãy mở Ba lô (phím I) để tự rèn thanh 'Kiếm thép'.",
                        "Có thanh kiếm sắc bén này, cậu mới có thể chém xuyên qua lớp băng bảo vệ của Yeti Chúa tể ở phía đông!"
                    ]
                elif boss_alive:
                    dialogue_lines = [
                        "Kiếm thép đã sẵn sàng trên tay cậu!",
                        "Bây giờ hãy dũng cảm đi lên phía đông bản đồ, tiêu diệt Yeti Chúa tể khổng lồ để giành lấy mảnh chìa khóa thứ ba!"
                    ]
                else:
                    dialogue_lines = [
                        "Yeti Chúa tể đã bị tiêu diệt! Cổng dịch chuyển về Sảnh chính đã mở ở rìa phía đông.",
                        "Hãy nhanh chóng bước qua cổng trước khi cơ thể cậu bị đóng băng hoàn toàn!"
                    ]
                    
        elif lvl_idx == 4:
            collected = player.current_quest.get("collected", {}) if player.current_quest else {}
            has_key = "key_fragment_4" in player.key_fragments or collected.get("key_fragment_4", 0) > 0
            
            if not has_key:
                dialogue_lines = [
                    "Chào dũng sĩ! Cậu đã đặt chân đến hầm ngục Thành cổ bị nguyền rủa.",
                    "Nơi này là một mê cung rắc rối, chứa đầy bẫy gai nguy hiểm ẩn giấu khắp nơi.",
                    "Hãy cẩn thận di chuyển, tìm chiếc Rương cổ ở phía đông nam mê cung để lấy Mảnh chìa khóa cổ thứ tư!",
                    "Tránh dẫm phải các bẫy gai đỏ rực trên đường đi nhé!"
                ]
            else:
                dialogue_lines = [
                    "Tuyệt vời! Cậu đã thu thập được Mảnh chìa khóa cổ thứ tư từ chiếc rương cổ.",
                    "Bây giờ hãy di chuyển về phía đông mê cung để tìm cổng dịch chuyển quay về Sảnh chính.",
                    "Hãy cẩn thận các bẫy gai trên đường đi!"
                ]
                
        elif lvl_idx == 5:
            dragon_alive = hasattr(self.current_level, 'dragon') and self.current_level.dragon and self.current_level.dragon.active
            
            if npc.id == "guide":
                if dragon_alive:
                    dialogue_lines = [
                        "Thời khắc quyết tử đã đến! Rồng Lửa Thượng Cổ đang ngự trị ở trung tâm sào huyệt dung nham phía đông.",
                        "Hãy cẩn thận né tránh các quả cầu lửa khè ra từ nó!",
                        "Cả thế giới đang trông cậy vào cậu dũng sĩ!"
                    ]
                else:
                    dialogue_lines = [
                        "Thật phi thường! Cậu đã đánh bại Rồng Lửa và giải cứu thế giới!",
                        "Cánh cổng chiến thắng đã mở ở phía đông sào huyệt.",
                        "Hãy bước qua cổng để nhận lấy vinh quang vĩnh hằng!"
                    ]
            elif npc.id == "blacksmith":
                if dragon_alive:
                    dialogue_lines = [
                        "Vũ khí tối thượng đã được đánh thức bằng 4 mảnh chìa khóa cổ!",
                        "Thanh kiếm tối thượng của cậu đang rực cháy năng lượng huyền thoại. Hãy dùng nó tiêu diệt Rồng Lửa!",
                        "Chúc cậu may mắn!"
                    ]
                else:
                    dialogue_lines = [
                        "Rồng Lửa khổng lồ cuối cùng đã ngã xuống trước lưỡi kiếm tối thượng!",
                        "Chiến công vĩ đại này sẽ được thợ rèn ta và hậu thế ca tụng ngàn năm!"
                    ]
            elif npc.id == "healer":
                if dragon_alive:
                    dialogue_lines = [
                        "Sức nóng của dung nham có thể thiêu cháy mọi sinh vật. Hãy uống nước và dùng thuốc hồi phục kịp thời!",
                        "Ta chúc cậu bình an vô sự trở về từ ngọn lửa sào huyệt!"
                    ]
                else:
                    dialogue_lines = [
                        "Những vết thương của cậu đã được chữa lành dưới ánh bình minh mới.",
                        "Cảm ơn dũng sĩ đã mang lại sự bình yên vĩnh hằng cho thung lũng của chúng ta!"
                    ]
            elif npc.id == "sage":
                if dragon_alive:
                    dialogue_lines = [
                        "Lời nguyền cổ xưa ngàn năm sẽ chính thức chấm dứt nếu Rồng Lửa bị tiêu diệt.",
                        "Hãy dung hòa sức mạnh tinh thần và vật chất của cậu để chiến đấu!",
                        "Hãy bước lên phía trước và đối đầu với định mệnh của cậu!"
                    ]
                else:
                    dialogue_lines = [
                        "Bóng tối hắc ám đã tan biến hoàn toàn, ngọn lửa tà ác đã lùi xa.",
                        "Tương lai tươi sáng của thế giới đã chính thức bắt đầu từ hôm nay. Cảm ơn cậu rất nhiều!"
                    ]
            else:
                dialogue_lines = [
                    "Chúc cậu may mắn trong cuộc chiến sinh tử này!"
                ]
        else:
            dialogue_lines = [
                "Cố gắng lên dũng sĩ! Hành trình của cậu sắp hoàn thành rồi."
            ]
            
        player.update_quest_progress_string()
        self.dialog_ui.start_dialogue(
            npc.name,
            dialogue_lines,
            npc.color
        )
        self.active_npc = None

    def trigger_transition(self, target_state, target_level_idx=None):
        self.transition_state = "fading_out"
        self.transition_alpha = 0.0
        self.transition_target_state = target_state
        self.transition_target_level_idx = target_level_idx

    def update(self, dt, events):
        # Update transitions if active
        if self.transition_state is not None:
            if self.transition_state == "fading_out":
                self.transition_alpha = min(255.0, self.transition_alpha + dt * 650.0)
                if self.transition_alpha >= 255.0:
                    self.transition_alpha = 255.0
                    self.transition_state = "fading_in"
                    
                    # Apply actual state changes when screen is fully black
                    if self.transition_target_state == "HUB":
                        self.state = "HUB"
                        self.player.x, self.player.y = 640, 500
                        self.player.set_hub_quest()
                    elif self.transition_target_state == "LEVEL":
                        self.load_level(self.transition_target_level_idx)
                    elif self.transition_target_state == "MENU":
                        self.state = "MENU"
                        self.player = Player(640, 500)
            elif self.transition_state == "fading_in":
                self.transition_alpha = max(0.0, self.transition_alpha - dt * 500.0)
                if self.transition_alpha <= 0.0:
                    self.transition_alpha = 0.0
                    self.transition_state = None
                    self.transition_target_state = None
                    self.transition_target_level_idx = None
                    
                    if self.state == "HUB" and self.show_opening_story:
                        self.trigger_opening_story()
                        self.show_opening_story = False
            return # Lock gameplay logic during transition
            
        if self.paused:
            return
            
        # Dialogue system updates
        if self.dialog_ui.active:
            is_ap = getattr(self.player, 'autopilot', False)
            self.dialog_ui.update(dt, autopilot=is_ap)
            return
            
        # Inventory UI blocking
        if self.inventory_ui.active:
            return
        
        # Shop UI blocking
        if self.shop_ui.active:
            return
 
        if self.state == "HUB":
            res = self.hub.update(self.player, pygame.key.get_pressed(), dt, events)
            if res.startswith("load_level_"):
                lvl_idx = int(res.split("_")[-1])
                self.trigger_transition("LEVEL", lvl_idx)
            elif res == "open_shop":
                self.shop_ui.open()
                
            # Automatically load next level during autopilot
            if getattr(self.player, 'autopilot', False) and self.transition_state is None and not self.dialog_ui.active:
                next_lvl = len(self.player.key_fragments) + 1
                if next_lvl <= 5:
                    self.trigger_transition("LEVEL", next_lvl)
                
        elif self.state == "LEVEL":
            if self.current_level:
                res = self.current_level.update(self.player, pygame.key.get_pressed(), dt)
                if res == "clear":
                    # Completed, return to Hub
                    self.trigger_transition("HUB")
                    
                    if self.current_level_idx == 1 and self.player.equipped_weapon is None:
                        self.player.add_item("crude_weapon", "Vũ Khí Thô Sơ", 1, "equipment")
                        self.player.equipped_weapon = "crude_weapon"
                        
                    # Auto save progress
                    save_game(self.player, 0)
                elif res == "game_over":
                    self.state = "GAME_OVER"
                elif res == "victory":
                    self.state = "VICTORY"
                    
        elif self.state == "GAME_OVER":
            # Check keyboard restart
            for ev in events:
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_r:
                        self.state = "MENU"
                        self.player = Player(640, 500)
                        
        elif self.state == "VICTORY":
            # Check keyboard exit to menu
            for ev in events:
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_r:
                        self.state = "MENU"
                        self.player = Player(640, 500)

    def load_level(self, idx):
        self.current_level_idx = idx
        self.state = "LEVEL"
        self.player.x, self.player.y = 60, 360 # Left starting point
        
        if idx == 1:
            self.current_level = Level1(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.player.current_quest = {
                "id": "l1_main_quest",
                "desc": "Thu thập Gỗ & Đá",
                "type": "collect_multi",
                "collected": {"wood": 0, "stone": 0}
            }
        elif idx == 2:
            self.current_level = Level2(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.player.current_quest = {
                "id": "l2_main_quest",
                "desc": "Thu thập Da & Xương",
                "type": "collect_multi",
                "collected": {"hide": 0, "bone": 0}
            }
        elif idx == 3:
            self.current_level = Level3(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.player.current_quest = {
                "id": "l3_main_quest",
                "desc": "Thu thập Sắt & Than",
                "type": "collect_multi",
                "collected": {"ore": 0, "coal": 0}
            }
        elif idx == 4:
            self.current_level = Level4(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.player.x, self.player.y = 96, 352  # Custom spawn for 31x31 maze to align with grid
            self.player.current_quest = {
                "id": "l4_main_quest",
                "desc": "Tìm Chìa khóa 4",
                "type": "collect_key",
                "collected": {"key_fragment_4": 0}
            }
        elif idx == 5:
            self.current_level = Level5(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.player.current_quest = {
                "id": "l5_main_quest",
                "desc": "Tiêu diệt Rồng lửa",
                "type": "kill_boss"
            }
            
        self.player.update_quest_progress_string()
        
        # Instantly check level's initial greeting NPC dialogs
        self.current_level.check_initial_dialogue(self.dialog_ui)

    def draw(self, dt=0.016):
        if self.state == "MENU":
            self.menu_ui.draw_main_menu(self.screen, has_save_file(), dt)
        elif self.state == "OPTIONS":
            self.draw_options()
        elif self.state == "ABOUT":
            self.draw_about()
        else:
            # Draw current active world
            if self.state == "HUB":
                self.hub.draw(self.screen, self.player)
                self.hud_ui.draw(self.screen, self.player, "Sảnh Chính Hub - Nhà Gỗ Ấm Áp", state="HUB")
            elif self.state == "LEVEL":
                if self.current_level:
                    self.current_level.draw(self.screen, self.player)
                    self.hud_ui.draw(self.screen, self.player, self.current_level.name, state="LEVEL")
                    
            # Draw HUD overlays if game active
            if self.inventory_ui.active:
                self.inventory_ui.draw(self.screen, self.player)
                
            if self.shop_ui.active:
                self.shop_ui.draw(self.screen, self.player)
                
            if self.dialog_ui.active:
                self.dialog_ui.draw(self.screen)
                
            if self.paused:
                self.pause_ui.draw(self.screen)
                
            if self.state == "GAME_OVER":
                self.draw_game_over()
            elif self.state == "VICTORY":
                self.draw_victory()

        # Draw transition screen on top of ALL states
        if self.transition_state is not None:
            w, h = self.screen.get_size()
            overlay = pygame.Surface((w, h), pygame.SRCALPHA)
            overlay.fill((10, 12, 22, int(self.transition_alpha)))
            self.screen.blit(overlay, (0, 0))
            
            # If faded out enough, render glowing transition texts
            if self.transition_alpha > 150:
                from core.graphics_helpers import load_inter_font
                font_trans = load_inter_font(20)
                
                # Dynamic text depending on target state
                trans_text = "ĐANG TẢI DỮ LIỆU THẾ GIỚI..."
                if self.transition_target_state == "HUB":
                    trans_text = "ĐANG DI CHUYỂN VỀ SẢNH HUB..."
                elif self.transition_target_state == "LEVEL":
                    level_names = {1: "RỪNG HOANG", 2: "SA MẠC", 3: "NÚI BĂNG", 4: "THÀNH CỔ", 5: "HANG RỒNG"}
                    lvl_name = level_names.get(self.transition_target_level_idx, f"KHU VỰC {self.transition_target_level_idx}")
                    trans_text = f"ĐANG KHỞI TẠO {lvl_name}..."
                
                txt_surf = font_trans.render(trans_text, True, (0, 255, 200))
                self.screen.blit(txt_surf, txt_surf.get_rect(center=(w // 2, h // 2 - 20)))
                
                # Loading progress bar below
                bar_w = 260
                bar_h = 6
                bar_x = (w - bar_w) // 2
                bar_y = h // 2 + 15
                
                # Draw bar container
                pygame.draw.rect(self.screen, (20, 25, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
                
                # Pulse fill width based on alpha / 255
                fill_w = int(bar_w * (self.transition_alpha / 255.0))
                pygame.draw.rect(self.screen, (0, 255, 200), (bar_x, bar_y, fill_w, bar_h), border_radius=3)

    def draw_game_over(self):
        from core.graphics_helpers import load_inter_font, draw_neon_rect
        w, h = self.screen.get_size()
        
        # Soft dark red overlay
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((20, 4, 8, 220))
        self.screen.blit(overlay, (0, 0))
        
        # Center panel
        panel_w, panel_h = 420, 220
        panel_rect = pygame.Rect((w - panel_w) // 2, (h - panel_h) // 2, panel_w, panel_h)
        draw_neon_rect(self.screen, panel_rect, (15, 6, 8), (255, 30, 80), border_width=3, corner_radius=12)
        
        font = load_inter_font(48)
        lbl = font.render("GAME OVER", True, (255, 30, 80))
        l_rect = lbl.get_rect(center=(w // 2, h // 2 - 30))
        self.screen.blit(lbl, l_rect)
        
        font_sub = load_inter_font(18)
        lbl_sub = font_sub.render("Nhấn phím R để quay lại màn hình chính", True, (240, 240, 245))
        ls_rect = lbl_sub.get_rect(center=(w // 2, h // 2 + 35))
        self.screen.blit(lbl_sub, ls_rect)

    def draw_victory(self):
        from core.graphics_helpers import load_inter_font, draw_neon_rect, draw_vertical_gradient
        w, h = self.screen.get_size()
        
        # Victory gradient
        draw_vertical_gradient(self.screen, (15, 12, 5), (3, 2, 0))
        
        panel_w, panel_h = 800, 400
        panel_rect = pygame.Rect((w - panel_w) // 2, (h - panel_h) // 2, panel_w, panel_h)
        draw_neon_rect(self.screen, panel_rect, (10, 8, 4), (255, 215, 0), border_width=3, corner_radius=16)
        
        font = load_inter_font(42)
        lbl = font.render("CHIẾN THẮNG HUYỀN THOẠI!", True, (255, 215, 0))
        l_rect = lbl.get_rect(center=(w // 2, h // 2 - 120))
        self.screen.blit(lbl, l_rect)
        
        font_desc = load_inter_font(18)
        desc_lines = [
            "Bạn đã đánh bại Rồng Lửa khổng lồ và phá giải lời nguyền cổ xưa.",
            "Thế giới thảo nguyên xinh đẹp đã trở lại bình yên.",
            "Tất cả người dân tôn vinh bạn như một người anh hùng đích thực!",
            "",
            "Nhấn phím R để quay lại màn hình chính."
        ]
        
        cy = h // 2 - 30
        for line in desc_lines:
            color = (255, 255, 255) if "phím" not in line else (255, 215, 0)
            desc_surf = font_desc.render(line, True, color)
            d_rect = desc_surf.get_rect(center=(w // 2, cy))
            self.screen.blit(desc_surf, d_rect)
            cy += 35

    def draw_options(self):
        from core.graphics_helpers import load_inter_font, draw_neon_rect, draw_vertical_gradient
        w, h = self.screen.get_size()
        
        # Cyberpunk style background: gradient from deep cyan-blue to black-blue
        draw_vertical_gradient(self.screen, (10, 15, 30), (2, 3, 8))
        
        # Draw some subtle cybergrid lines
        grid_color = (15, 25, 45)
        for i in range(0, w, 40):
            pygame.draw.line(self.screen, grid_color, (i, 0), (i, h), 1)
        for j in range(0, h, 40):
            pygame.draw.line(self.screen, grid_color, (0, j), (w, j), 1)
            
        panel_w, panel_h = 750, 450
        panel_x = (w - panel_w) // 2
        panel_y = (h - panel_h) // 2
        panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        
        # Outer panel with neon cyan glowing border
        draw_neon_rect(self.screen, panel_rect, (8, 10, 20), (0, 255, 200), border_width=3, corner_radius=16)
        
        # Accent corner brackets to look like a futuristic interface
        bracket_color = (0, 255, 200)
        # Top-left corner brackets
        pygame.draw.line(self.screen, bracket_color, (panel_x - 5, panel_y - 5), (panel_x + 25, panel_y - 5), 3)
        pygame.draw.line(self.screen, bracket_color, (panel_x - 5, panel_y - 5), (panel_x - 5, panel_y + 25), 3)
        # Top-right corner brackets
        pygame.draw.line(self.screen, bracket_color, (panel_x + panel_w + 5, panel_y - 5), (panel_x + panel_w - 25, panel_y - 5), 3)
        pygame.draw.line(self.screen, bracket_color, (panel_x + panel_w + 5, panel_y - 5), (panel_x + panel_w + 5, panel_y + 25), 3)
        # Bottom-left corner brackets
        pygame.draw.line(self.screen, bracket_color, (panel_x - 5, panel_y + panel_h + 5), (panel_x + 25, panel_y + panel_h + 5), 3)
        pygame.draw.line(self.screen, bracket_color, (panel_x - 5, panel_y + panel_h + 5), (panel_x - 5, panel_y + panel_h - 25), 3)
        # Bottom-right corner brackets
        pygame.draw.line(self.screen, bracket_color, (panel_x + panel_w + 5, panel_y + panel_h + 5), (panel_x + panel_w - 25, panel_y + panel_h + 5), 3)
        pygame.draw.line(self.screen, bracket_color, (panel_x + panel_w + 5, panel_y + panel_h + 5), (panel_x + panel_w + 5, panel_y + panel_h - 25), 3)
        
        # Load fonts
        font_title = load_inter_font(32)
        font_label = load_inter_font(20)
        font_btn = load_inter_font(15)
        
        # Title text with shadow/glow
        title_text = "HỆ THỐNG CÀI ĐẶT"
        title_surf = font_title.render(title_text, True, (0, 255, 200))
        t_rect = title_surf.get_rect(center=(w // 2, panel_y + 40))
        # Draw shadow
        shadow_surf = font_title.render(title_text, True, (0, 100, 80))
        self.screen.blit(shadow_surf, (t_rect.x + 2, t_rect.y + 2))
        self.screen.blit(title_surf, t_rect)
        
        # Helper function to draw option buttons
        mouse_pos = pygame.mouse.get_pos()
        
        def draw_cyber_button(rect, label, is_active):
            hovered = rect.collidepoint(mouse_pos)
            
            # Colors
            if is_active:
                bg_color = (0, 220, 160) if hovered else (0, 180, 130)
                edge_color = (0, 255, 200)
                text_color = (10, 12, 22)
            else:
                bg_color = (25, 30, 48) if hovered else (14, 18, 30)
                edge_color = (0, 255, 200) if hovered else (60, 75, 95)
                text_color = (240, 240, 250) if hovered else (170, 185, 200)
                
            # Draw button background and border
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=8)
            # Faint glow if hovered or active
            if hovered or is_active:
                glow_color = (0, 255, 200, 60)
                glow_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, glow_color, (0, 0, rect.width, rect.height), 3, border_radius=8)
                self.screen.blit(glow_surf, rect.topleft)
                
            pygame.draw.rect(self.screen, edge_color, rect, 2, border_radius=8)
            
            # Render label centered
            lbl_surf = font_btn.render(label, True, text_color)
            self.screen.blit(lbl_surf, lbl_surf.get_rect(center=rect.center))
            
        # Draw labels and rows
        # Row 1: Âm thanh
        lbl_sound = font_label.render("Âm thanh:", True, (0, 255, 200))
        self.screen.blit(lbl_sound, (panel_x + 60, panel_y + 92))
        
        btn_sound_on = pygame.Rect(panel_x + 280, panel_y + 85, 140, 40)
        btn_sound_off = pygame.Rect(panel_x + 440, panel_y + 85, 140, 40)
        draw_cyber_button(btn_sound_on, "BẬT (ON)", self.settings["sound"] == True)
        draw_cyber_button(btn_sound_off, "TẮT (OFF)", self.settings["sound"] == False)
        
        # Row 2: Điều khiển
        lbl_ctrl = font_label.render("Điều khiển:", True, (0, 255, 200))
        self.screen.blit(lbl_ctrl, (panel_x + 60, panel_y + 172))
        
        btn_ctrl_manual = pygame.Rect(panel_x + 280, panel_y + 165, 180, 40)
        btn_ctrl_auto = pygame.Rect(panel_x + 480, panel_y + 165, 180, 40)
        draw_cyber_button(btn_ctrl_manual, "THỦ CÔNG (MANUAL)", self.settings["control_mode"] == "manual")
        draw_cyber_button(btn_ctrl_auto, "TỰ ĐỘNG (AUTO)", self.settings["control_mode"] == "auto")
        
        # Row 3: Thuật toán AI
        lbl_ai = font_label.render("Thuật toán AI:", True, (0, 255, 200))
        self.screen.blit(lbl_ai, (panel_x + 60, panel_y + 252))
        
        btn_ai_bfs = pygame.Rect(panel_x + 280, panel_y + 245, 90, 40)
        btn_ai_dfs = pygame.Rect(panel_x + 385, panel_y + 245, 90, 40)
        btn_ai_greedy = pygame.Rect(panel_x + 490, panel_y + 245, 105, 40)
        btn_ai_astar = pygame.Rect(panel_x + 610, panel_y + 245, 80, 40)
        draw_cyber_button(btn_ai_bfs, "BFS", self.settings["ai_algorithm"] == "BFS")
        draw_cyber_button(btn_ai_dfs, "DFS", self.settings["ai_algorithm"] == "DFS")
        draw_cyber_button(btn_ai_greedy, "GREEDY", self.settings["ai_algorithm"] == "Greedy")
        draw_cyber_button(btn_ai_astar, "A*", self.settings["ai_algorithm"] == "A*")
        
        # Row 4: Quay lại
        btn_back = pygame.Rect(w // 2 - 100, panel_y + 350, 200, 45)
        
        # Draw back button with a red/orange glowing aesthetic
        back_hovered = btn_back.collidepoint(mouse_pos)
        back_bg = (200, 40, 60) if back_hovered else (150, 20, 40)
        back_border = (255, 80, 100) if back_hovered else (180, 40, 60)
        
        pygame.draw.rect(self.screen, back_bg, btn_back, border_radius=10)
        pygame.draw.rect(self.screen, back_border, btn_back, 2, border_radius=10)
        
        lbl_back = font_label.render("QUAY LẠI", True, (255, 255, 255))
        self.screen.blit(lbl_back, lbl_back.get_rect(center=btn_back.center))

    def trigger_opening_story(self):
        story_texts = [
            "Chào mừng dũng sĩ đến với vương quốc thần thoại Astra!",
            "Một lời nguyền cổ xưa đã bao trùm lên vùng đất xinh đẹp này, biến muôn loài trở nên hung dữ và giam cầm linh hồn thế giới.",
            "Năm mảnh chìa khóa phong ấn đang bị cất giấu ở 5 khu vực hiểm trở nhất: Rừng Hoang, Sa Mạc, Núi Băng, Thành Cổ và cuối cùng là Hang Rồng Thượng Cổ.",
            "Hãy thu thập tài nguyên, chế tạo vũ khí từ rèn dũa rác thải và quặng hiếm, trò chuyện với những NPC đáng tin cậy để tìm kiếm sự giúp đỡ.",
            "Hãy sẵn sàng cho hành trình sinh tồn vĩ đại và giải cứu Astra thoát khỏi bóng tối vĩnh hằng!"
        ]
        self.dialog_ui.start_dialogue(
            "Cốt Truyện Astra Survival",
            story_texts,
            (255, 215, 0) # Gold color
        )

    def draw_about(self):
        from core.graphics_helpers import load_inter_font, draw_neon_rect, draw_vertical_gradient
        w, h = self.screen.get_size()
        draw_vertical_gradient(self.screen, (12, 16, 26), (3, 4, 8))
        
        panel_w, panel_h = 1000, 520
        panel_rect = pygame.Rect((w - panel_w) // 2, (h - panel_h) // 2, panel_w, panel_h)
        draw_neon_rect(self.screen, panel_rect, (10, 12, 22), (0, 255, 200), border_width=2, corner_radius=12)
        
        font_title = load_inter_font(34)
        font_bold = load_inter_font(18)
        font_sub = load_inter_font(15)
        
        title_surf = font_title.render("GIỚI THIỆU HỆ THỐNG TRÍ TUỆ NHÂN TẠO AI", True, (0, 255, 200))
        self.screen.blit(title_surf, title_surf.get_rect(center=(w // 2, h // 2 - 210)))
        
        lines = [
            ("Astra Survival - Trò Chơi Sinh Tồn Việt Nam", (240, 240, 255), True),
            ("Được tích hợp 4 Thuật toán Tìm đường & Trí tuệ Nhân tạo (Pathfinding AI) cốt lõi:", (0, 255, 255), False),
            ("", (160, 175, 190), False),
            ("1. BFS (Breadth-First Search) - Tìm kiếm Chiều rộng:", (255, 215, 0), True),
            ("Duyệt mọi nhánh đi để đảm bảo tìm thấy đường ngắn nhất tối ưu (áp dụng mặc định cho Autopilot).", (160, 175, 190), False),
            ("2. DFS (Depth-First Search) - Tìm kiếm Chiều sâu:", (255, 215, 0), True),
            ("Khám phá tận cùng một hướng đi trước khi quay lui, thích hợp để khám phá các mê cung ngóc ngách.", (160, 175, 190), False),
            ("3. Greedy Best-First Search - Tìm kiếm Tham lam:", (255, 215, 0), True),
            ("Đánh giá và lựa chọn đường đi chỉ dựa trên khoảng cách ước lượng (Heuristic) để hướng tới mục tiêu nhanh nhất.", (160, 175, 190), False),
            ("4. A* (A-Star Algorithm) - Thuật toán Tìm đường Tối ưu:", (255, 215, 0), True),
            ("Kết hợp chi phí thực tế g(n) và ước lượng h(n) giúp AI tính toán né tránh quái vật & chướng ngại vật hoàn hảo.", (160, 175, 190), False),
        ]
        
        cy = h // 2 - 145
        for text, color, is_bold in lines:
            if text == "":
                cy += 12
                continue
            used_font = font_bold if is_bold else font_sub
            line_surf = used_font.render(text, True, color)
            self.screen.blit(line_surf, line_surf.get_rect(center=(w // 2, cy)))
            cy += 28
            
        back_surf = font_bold.render("Nhấn chuột hoặc ESC để quay lại", True, (255, 255, 255))
        self.screen.blit(back_surf, back_surf.get_rect(center=(w // 2, h // 2 + 215)))


