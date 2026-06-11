import json
import os

SAVE_FILE = "save_data.json"

def save_game(player, current_level_idx):
    save_data = {
        "health": player.health,
        "hunger": player.hunger,
        "thirst": player.thirst,
        "stamina": player.stamina,
        "temperature": player.temperature,
        "gold": player.gold,
        "inventory": player.inventory,
        "equipped_weapon": player.equipped_weapon,
        "equipped_armor": player.equipped_armor,
        "key_fragments": player.key_fragments,
        "active_quests": player.active_quests,
        "completed_quests": player.completed_quests,
        "current_level_idx": current_level_idx
    }
    
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        print("Lỗi khi lưu game:", e)
        return False

def load_game(player):
    if not os.path.exists(SAVE_FILE):
        return None
        
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            save_data = json.load(f)
            
        # Restore player properties
        player.health = save_data.get("health", 100)
        player.hunger = save_data.get("hunger", 100)
        player.thirst = save_data.get("thirst", 100)
        player.stamina = save_data.get("stamina", 100)
        player.temperature = save_data.get("temperature", 37.0)
        player.gold = save_data.get("gold", 120)
        player.inventory = save_data.get("inventory", [])
        player.equipped_weapon = save_data.get("equipped_weapon", None)
        player.equipped_armor = save_data.get("equipped_armor", None)
        player.key_fragments = save_data.get("key_fragments", [])
        player.active_quests = save_data.get("active_quests", [])
        player.completed_quests = save_data.get("completed_quests", [])
        
        return save_data.get("current_level_idx", 0)
    except Exception as e:
        print("Lỗi khi tải game:", e)
        return None

def has_save_file():
    return os.path.exists(SAVE_FILE)
