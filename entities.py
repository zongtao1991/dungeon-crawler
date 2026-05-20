import copy

class Entity:
    def __init__(self, x, y, char, name, color, hp, atk, def_stat):
        self.x = x
        self.y = y
        self.char = char
        self.name = name
        self.color = color
        self.hp = hp
        self.max_hp = hp
        self.atk = atk
        self.def_stat = def_stat
        self.dead = False

    def take_damage(self, amount):
        dmg = max(1, amount - self.def_stat)
        self.hp -= dmg
        if self.hp <= 0:
            self.hp = 0
            self.dead = True
        return dmg

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, "@", "Player", (80, 180, 255), 50, 8, 2)
        self.xp = 0
        self.level = 1
        self.gold = 0
        self.inventory = []
        self.kills = 0

    def xp_to_next(self):
        return self.level * 20

    def gain_xp(self, amount):
        self.xp += amount
        leveled = False
        while self.xp >= self.xp_to_next():
            self.xp -= self.xp_to_next()
            self.level += 1
            self.max_hp += 10
            self.hp = self.max_hp
            self.atk += 1
            self.def_stat += 1
            leveled = True
        return leveled

    def pickup(self, item):
        if item.item_type == "heal":
            heal = min(item.value, self.max_hp - self.hp)
            self.hp += heal
            return f"Healed {heal} HP"
        elif item.item_type == "atk_buff":
            self.atk += item.value
            return f"ATK +{item.value}"
        elif item.item_type == "def_buff":
            self.def_stat += item.value
            return f"DEF +{item.value}"
        elif item.item_type == "gold":
            self.gold += item.value
            return f"Got {item.value} gold"
        return "Picked up item"

class Enemy(Entity):
    def __init__(self, x, y, etype):
        super().__init__(
            x, y,
            etype["char"], etype["name"], etype["color"],
            etype["hp"], etype["atk"], etype["def"]
        )
        self.xp_value = etype["xp"]
        self.awake = False
        self.etype_name = etype["name"]
        self.body_color = etype.get("body_color", etype["color"])
        self.eye_color = etype.get("eye_color", (255, 50, 50))

    def generate_drops(self):
        """根据掉落表随机生成掉落物品"""
        import random
        from config import DROP_TABLES, ITEM_TYPES

        drops = []
        table = DROP_TABLES.get(self.etype_name, [])
        for entry in table:
            if random.random() < entry["chance"]:
                # 查找对应的物品类型
                for itype in ITEM_TYPES:
                    if itype["name"] == entry["item"]:
                        drops.append(Item(self.x, self.y, itype))
                        break
        return drops

class Item:
    def __init__(self, x, y, itype):
        self.x = x
        self.y = y
        self.char = itype["char"]
        self.name = itype["name"]
        self.color = itype["color"]
        self.item_type = itype["type"]
        self.value = itype["value"]
        self.picked_up = False
        self.liquid_color = itype.get("liquid_color", itype["color"])
        self.paper_color = itype.get("paper_color", (255, 230, 200))
        self.highlight_color = itype.get("highlight_color", (255, 240, 150))

    def clone(self):
        return copy.copy(self)
