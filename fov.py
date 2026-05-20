import math

def compute_fov(dungeon, px, py, radius):
    """用光线投射算法计算视野"""
    # 清除当前可见状态
    for x in range(dungeon.width):
        for y in range(dungeon.height):
            dungeon.visible[x][y] = False

    # 玩家所在位置始终可见
    dungeon.visible[px][py] = True
    dungeon.explored[px][py] = True

    # 360度投射光线
    num_rays = 360
    for i in range(num_rays):
        angle = (2 * math.pi * i) / num_rays
        raycast(dungeon, px, py, angle, radius)

def raycast(dungeon, ox, oy, angle, max_dist):
    """单条光线投射"""
    dx = math.cos(angle)
    dy = math.sin(angle)

    x = float(ox)
    y = float(oy)

    for _ in range(int(max_dist)):
        x += dx
        y += dy

        ix = int(round(x))
        iy = int(round(y))

        # 越界检查
        if ix < 0 or ix >= dungeon.width or iy < 0 or iy >= dungeon.height:
            break

        dungeon.visible[ix][iy] = True
        dungeon.explored[ix][iy] = True

        # 碰到墙壁就停止
        if dungeon.tiles[ix][iy] == 0:  # TILE_WALL
            break
