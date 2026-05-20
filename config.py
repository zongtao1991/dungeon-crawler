# 游戏配置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 960
TILE_SIZE = 32

MAP_WIDTH = 60
MAP_HEIGHT = 40

# 地牢生成
ROOM_MIN_SIZE = 4
ROOM_MAX_SIZE = 10
MAX_ROOMS = 15

# 视野
FOV_RADIUS = 8

# 基础颜色定义
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (64, 64, 64)
COLOR_LIGHT_GRAY = (192, 192, 192)

# 地牢颜色
COLOR_BG = (10, 10, 20)
COLOR_WALL = (70, 55, 45)
COLOR_WALL_HIGHLIGHT = (90, 75, 65)
COLOR_WALL_SHADOW = (50, 40, 30)
COLOR_WALL_SEEN = (35, 28, 22)
COLOR_FLOOR = (45, 45, 55)
COLOR_FLOOR_HIGHLIGHT = (55, 55, 65)
COLOR_FLOOR_SEEN = (22, 22, 28)
COLOR_STAIRS = (80, 200, 80)
COLOR_STAIRS_HIGHLIGHT = (120, 240, 120)

# 玩家颜色
COLOR_PLAYER = (80, 180, 255)
COLOR_PLAYER_HIGHLIGHT = (120, 200, 255)
COLOR_PLAYER_SHADOW = (50, 140, 200)

# UI 颜色
COLOR_TEXT = (220, 220, 220)
COLOR_TEXT_DIM = (150, 150, 150)
COLOR_HP_BAR = (220, 50, 50)
COLOR_HP_BG = (60, 20, 20)
COLOR_HP_BORDER = (100, 40, 40)
COLOR_LOG = (180, 180, 180)
COLOR_UI_PANEL = (20, 20, 30)
COLOR_UI_BORDER = (60, 60, 80)

# 动画
ANIMATION_SPEED = 0.15

# 怪物类型 - 增强版
ENEMY_TYPES = [
    {
        "name": "Rat", 
        "hp": 8, 
        "atk": 2, 
        "def": 0, 
        "xp": 5, 
        "char": "r", 
        "color": (180, 120, 60),
        "body_color": (180, 140, 100),
        "eye_color": (50, 50, 50),
        "description": "一只普通的地牢老鼠"
    },
    {
        "name": "Goblin", 
        "hp": 15, 
        "atk": 4, 
        "def": 1, 
        "xp": 12, 
        "char": "g", 
        "color": (60, 180, 60),
        "body_color": (80, 180, 100),
        "eye_color": (255, 255, 100),
        "description": "绿色皮肤的小型人形生物"
    },
    {
        "name": "Skeleton", 
        "hp": 25, 
        "atk": 6, 
        "def": 2, 
        "xp": 20, 
        "char": "s", 
        "color": (220, 220, 200),
        "body_color": (220, 220, 200),
        "eye_color": (255, 50, 50),
        "description": "复活的不死骷髅战士"
    },
    {
        "name": "Orc", 
        "hp": 40, 
        "atk": 8, 
        "def": 3, 
        "xp": 35, 
        "char": "O", 
        "color": (180, 60, 60),
        "body_color": (160, 100, 80),
        "eye_color": (255, 100, 100),
        "description": "强壮的兽人战士"
    },
    {
        "name": "Troll", 
        "hp": 60, 
        "atk": 12, 
        "def": 5, 
        "xp": 50, 
        "char": "T", 
        "color": (100, 160, 100),
        "body_color": (80, 140, 100),
        "eye_color": (255, 200, 50),
        "description": "巨大的洞穴巨魔，拥有再生能力"
    },
]

# 物品类型 - 增强版
ITEM_TYPES = [
    {
        "name": "Health Potion", 
        "type": "heal", 
        "value": 15, 
        "char": "!", 
        "color": (255, 80, 80),
        "liquid_color": (255, 100, 100),
        "description": "恢复生命值的红色药水"
    },
    {
        "name": "Strength Scroll", 
        "type": "atk_buff", 
        "value": 2, 
        "char": "?", 
        "color": (255, 160, 40),
        "paper_color": (255, 230, 200),
        "description": "增加攻击力的魔法卷轴"
    },
    {
        "name": "Armor Scroll", 
        "type": "def_buff", 
        "value": 1, 
        "char": "?", 
        "color": (100, 160, 255),
        "paper_color": (200, 220, 255),
        "description": "增加防御力的魔法卷轴"
    },
    {
        "name": "Gold", 
        "type": "gold", 
        "value": 10, 
        "char": "$", 
        "color": (255, 215, 0),
        "highlight_color": (255, 240, 150),
        "description": "闪闪发光的金币"
    },
]

# 掉落表：怪物类型 -> 可能掉落的物品及概率
DROP_TABLES = {
    "Rat": [
        {"item": "Health Potion", "chance": 0.3},
    ],
    "Goblin": [
        {"item": "Health Potion", "chance": 0.25},
        {"item": "Gold", "chance": 0.5},
    ],
    "Skeleton": [
        {"item": "Health Potion", "chance": 0.3},
        {"item": "Strength Scroll", "chance": 0.15},
        {"item": "Gold", "chance": 0.4},
    ],
    "Orc": [
        {"item": "Health Potion", "chance": 0.4},
        {"item": "Strength Scroll", "chance": 0.2},
        {"item": "Armor Scroll", "chance": 0.15},
        {"item": "Gold", "chance": 0.5},
    ],
    "Troll": [
        {"item": "Health Potion", "chance": 0.5},
        {"item": "Strength Scroll", "chance": 0.25},
        {"item": "Armor Scroll", "chance": 0.2},
        {"item": "Gold", "chance": 0.6},
    ],
}
