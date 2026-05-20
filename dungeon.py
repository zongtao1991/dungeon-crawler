import random
from config import MAP_WIDTH, MAP_HEIGHT, ROOM_MIN_SIZE, ROOM_MAX_SIZE, MAX_ROOMS
from config import ENEMY_TYPES, ITEM_TYPES
from entities import Enemy, Item

TILE_WALL = 0
TILE_FLOOR = 1
TILE_STAIRS = 2

class Room:
    def __init__(self, x, y, w, h):
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def center(self):
        return (self.x + self.w // 2, self.y + self.h // 2)

    def intersects(self, other):
        return (self.x <= other.x + other.w and self.x + self.w >= other.x and
                self.y <= other.y + other.h and self.y + self.h >= other.y)

class Dungeon:
    def __init__(self, depth=1):
        self.width = MAP_WIDTH
        self.height = MAP_HEIGHT
        self.depth = depth
        self.tiles = [[TILE_WALL] * self.height for _ in range(self.width)]
        self.rooms = []
        self.visible = [[False] * self.height for _ in range(self.width)]
        self.explored = [[False] * self.height for _ in range(self.width)]
        self.enemies = []
        self.items = []
        self.stairs_pos = None
        self.generate()

    def generate(self):
        self.rooms = []
        for _ in range(MAX_ROOMS):
            w = random.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
            h = random.randint(ROOM_MIN_SIZE, ROOM_MAX_SIZE)
            x = random.randint(1, self.width - w - 2)
            y = random.randint(1, self.height - h - 2)
            new_room = Room(x, y, w, h)

            overlap = False
            for room in self.rooms:
                if new_room.intersects(room):
                    overlap = True
                    break

            if not overlap:
                self.carve_room(new_room)
                if self.rooms:
                    self.connect_rooms(self.rooms[-1], new_room)
                self.rooms.append(new_room)

        # 放置楼梯
        if self.rooms:
            last = self.rooms[-1]
            sx, sy = last.center()
            self.tiles[sx][sy] = TILE_STAIRS
            self.stairs_pos = (sx, sy)

        # 放置怪物和物品
        self.populate()

    def carve_room(self, room):
        for x in range(room.x, room.x + room.w):
            for y in range(room.y, room.y + room.h):
                self.tiles[x][y] = TILE_FLOOR

    def connect_rooms(self, room1, room2):
        x1, y1 = room1.center()
        x2, y2 = room2.center()

        # 先横后竖
        if random.random() < 0.5:
            self.carve_h_tunnel(x1, x2, y1)
            self.carve_v_tunnel(y1, y2, x2)
        else:
            self.carve_v_tunnel(y1, y2, x1)
            self.carve_h_tunnel(x1, x2, y2)

    def carve_h_tunnel(self, x1, x2, y):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.tiles[x][y] = TILE_FLOOR

    def carve_v_tunnel(self, y1, y2, x):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.tiles[x][y] = TILE_FLOOR

    def populate(self):
        for i, room in enumerate(self.rooms):
            if i == 0:
                continue  # 第一个房间是出生点

            # 每个房间放 1-3 个怪
            num_enemies = random.randint(1, 3)
            for _ in range(num_enemies):
                x = random.randint(room.x + 1, room.x + room.w - 2)
                y = random.randint(room.y + 1, room.y + room.h - 2)
                if self.tiles[x][y] == TILE_FLOOR:
                    # 根据深度选择怪物
                    max_tier = min(self.depth, len(ENEMY_TYPES))
                    etype = random.choice(ENEMY_TYPES[:max_tier])
                    self.enemies.append(Enemy(x, y, etype))

            # 放物品
            if random.random() < 0.4:
                x = random.randint(room.x + 1, room.x + room.w - 2)
                y = random.randint(room.y + 1, room.y + room.h - 2)
                if self.tiles[x][y] == TILE_FLOOR:
                    itype = random.choice(ITEM_TYPES)
                    self.items.append(Item(x, y, itype))

    def is_walkable(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        return self.tiles[x][y] != TILE_WALL

    def get_spawn_pos(self):
        if self.rooms:
            return self.rooms[0].center()
        return (self.width // 2, self.height // 2)

    def get_enemy_at(self, x, y):
        for e in self.enemies:
            if e.x == x and e.y == y and not e.dead:
                return e
        return None

    def get_item_at(self, x, y):
        for item in self.items:
            if item.x == x and item.y == y and not item.picked_up:
                return item
        return None

    def remove_dead(self):
        self.enemies = [e for e in self.enemies if not e.dead]
        self.items = [i for i in self.items if not i.picked_up]

    def is_connected(self):
        """检查所有房间是否连通"""
        if not self.rooms:
            return True
        start = self.rooms[0].center()
        visited = set()
        stack = [start]
        while stack:
            x, y = stack.pop()
            if (x, y) in visited:
                continue
            if x < 0 or x >= self.width or y < 0 or y >= self.height:
                continue
            if self.tiles[x][y] == TILE_WALL:
                continue
            visited.add((x, y))
            stack.extend([(x+1,y), (x-1,y), (x,y+1), (x,y-1)])

        for room in self.rooms:
            cx, cy = room.center()
            if (cx, cy) not in visited:
                return False
        return True
