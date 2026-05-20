import sys
import heapq
import pygame
from config import *
from dungeon import Dungeon, TILE_WALL, TILE_FLOOR, TILE_STAIRS
from entities import Player
from fov import compute_fov
from renderer import GraphicsRenderer


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Dungeon Crawler - Enhanced Edition")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.small_font = pygame.font.Font(None, 20)
        
        self.renderer = GraphicsRenderer(self.screen, self.font, self.small_font)
        
        self.depth = 1
        self.log = []
        self.game_over = False
        self.dt = 0
        self.new_level()
    
    def new_level(self):
        self.dungeon = Dungeon(self.depth)
        sx, sy = self.dungeon.get_spawn_pos()
        if hasattr(self, 'player') and self.player:
            self.player.x = sx
            self.player.y = sy
        else:
            self.player = Player(sx, sy)
        self.log = [f"Entered dungeon level {self.depth}"]
        compute_fov(self.dungeon, self.player.x, self.player.y, FOV_RADIUS)
    
    def run(self):
        running = True
        while running:
            self.dt = self.clock.tick(60) / 1000.0
            self.renderer.update_animation(self.dt)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.__init__()
                        continue
                    self.handle_input(event.key)
            
            self.render()
            pygame.display.flip()
        
        pygame.quit()
    
    def handle_input(self, key):
        dx, dy = 0, 0
        if key == pygame.K_UP or key == pygame.K_w: dy = -1
        elif key == pygame.K_DOWN or key == pygame.K_s: dy = 1
        elif key == pygame.K_LEFT or key == pygame.K_a: dx = -1
        elif key == pygame.K_RIGHT or key == pygame.K_d: dx = 1
        elif key == pygame.K_PERIOD:
            pass
        else:
            return
        
        self.try_move(dx, dy)
    
    def try_move(self, dx, dy):
        nx = self.player.x + dx
        ny = self.player.y + dy
        
        if not self.dungeon.is_walkable(nx, ny):
            return
        
        enemy = self.dungeon.get_enemy_at(nx, ny)
        if enemy:
            self.attack(self.player, enemy)
            if enemy.dead:
                self.player.kills += 1
                leveled = self.player.gain_xp(enemy.xp_value)
                self.add_log(f"Killed {enemy.name}! +{enemy.xp_value} XP")
                if leveled:
                    self.add_log(f"Level up! Now level {self.player.level}")
                drops = enemy.generate_drops()
                for drop in drops:
                    self.dungeon.items.append(drop)
                    self.add_log(f"{enemy.name} dropped {drop.name}")
        else:
            self.player.x = nx
            self.player.y = ny
            
            item = self.dungeon.get_item_at(nx, ny)
            if item:
                result = self.player.pickup(item)
                item.picked_up = True
                self.add_log(f"{result}")
            
            if self.dungeon.tiles[nx][ny] == TILE_STAIRS:
                self.depth += 1
                self.new_level()
                return
        
        self.enemy_turn()
        
        compute_fov(self.dungeon, self.player.x, self.player.y, FOV_RADIUS)
        self.dungeon.remove_dead()
    
    def attack(self, attacker, defender):
        import random
        base_dmg = attacker.atk + random.randint(-1, 1)
        reduction = min(base_dmg - 1, defender.def_stat)
        actual = defender.take_damage(base_dmg)
        if reduction > 0:
            self.add_log(f"{attacker.name} hits {defender.name} for {actual} dmg (DEF -{reduction})")
        else:
            self.add_log(f"{attacker.name} hits {defender.name} for {actual} dmg")
    
    def enemy_turn(self):
        for enemy in self.dungeon.enemies:
            if enemy.dead:
                continue
            
            dist = abs(enemy.x - self.player.x) + abs(enemy.y - self.player.y)
            
            if dist <= FOV_RADIUS:
                enemy.awake = True
            
            if not enemy.awake:
                continue
            
            if dist == 1:
                self.attack(enemy, self.player)
                if self.player.hp <= 0:
                    self.game_over = True
                    self.add_log("You died! Press R to restart")
                continue
            
            path = self.find_path(enemy.x, enemy.y, self.player.x, self.player.y)
            if path and len(path) > 1:
                nx, ny = path[1]
                if not self.dungeon.get_enemy_at(nx, ny) and (nx, ny) != (self.player.x, self.player.y):
                    enemy.x = nx
                    enemy.y = ny
    
    def find_path(self, sx, sy, ex, ey):
        if sx == ex and sy == ey:
            return [(sx, sy)]
        
        open_set = [(0, (sx, sy))]
        came_from = {}
        cost_so_far = {}
        cost_so_far[(sx, sy)] = 0
        max_iter = 500
        
        iterations = 0
        while open_set and iterations < max_iter:
            iterations += 1
            current_cost, (cx, cy) = heapq.heappop(open_set)
            
            if (cx, cy) == (ex, ey):
                path = []
                while (cx, cy) in came_from:
                    path.append((cx, cy))
                    cx, cy = came_from[(cx, cy)]
                path.append((sx, sy))
                return list(reversed(path))
            
            if current_cost > cost_so_far.get((cx, cy), float('inf')):
                continue
            
            for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                nx, ny = cx + dx, cy + dy
                if self.dungeon.is_walkable(nx, ny):
                    new_cost = cost_so_far[(cx, cy)] + 1
                    if new_cost < cost_so_far.get((nx, ny), float('inf')):
                        cost_so_far[(nx, ny)] = new_cost
                        came_from[(nx, ny)] = (cx, cy)
                        heapq.heappush(open_set, (new_cost, (nx, ny)))
        
        return None
    
    def add_log(self, msg):
        self.log.append(msg)
        if len(self.log) > 10:
            self.log.pop(0)
    
    def render(self):
        self.screen.fill(COLOR_BG)
        
        offset_x = SCREEN_WIDTH // 2 - self.player.x * TILE_SIZE
        offset_y = SCREEN_HEIGHT // 2 - self.player.y * TILE_SIZE
        
        for x in range(self.dungeon.width):
            for y in range(self.dungeon.height):
                sx = x * TILE_SIZE + offset_x
                sy = y * TILE_SIZE + offset_y
                
                if sx < -TILE_SIZE or sx > SCREEN_WIDTH or sy < -TILE_SIZE or sy > SCREEN_HEIGHT:
                    continue
                
                visible = self.dungeon.visible[x][y]
                explored = self.dungeon.explored[x][y]
                
                if visible:
                    if self.dungeon.tiles[x][y] == TILE_WALL:
                        self.renderer.draw_wall(sx, sy, visible=True)
                    elif self.dungeon.tiles[x][y] == TILE_STAIRS:
                        self.renderer.draw_floor(sx, sy, visible=True)
                        self.renderer.draw_stairs(sx, sy, visible=True)
                    else:
                        self.renderer.draw_floor(sx, sy, visible=True)
                elif explored:
                    if self.dungeon.tiles[x][y] == TILE_WALL:
                        self.renderer.draw_wall(sx, sy, visible=False, explored=True)
                    else:
                        self.renderer.draw_floor(sx, sy, visible=False, explored=True)
        
        for item in self.dungeon.items:
            if not item.picked_up and self.dungeon.visible[item.x][item.y]:
                sx = item.x * TILE_SIZE + offset_x
                sy = item.y * TILE_SIZE + offset_y
                self.renderer.draw_item(sx, sy, item)
        
        for enemy in self.dungeon.enemies:
            if not enemy.dead and self.dungeon.visible[enemy.x][enemy.y]:
                sx = enemy.x * TILE_SIZE + offset_x
                sy = enemy.y * TILE_SIZE + offset_y
                self.renderer.draw_enemy(sx, sy, enemy)
        
        sx = self.player.x * TILE_SIZE + offset_x
        sy = self.player.y * TILE_SIZE + offset_y
        self.renderer.draw_player(sx, sy)
        
        self.render_ui()
    
    def render_ui(self):
        p = self.player
        
        panel_padding = 15
        panel_spacing = 10
        
        bar_w = 250
        bar_h = 20
        bx, by = panel_padding, panel_padding
        hp_ratio = p.hp / p.max_hp if p.max_hp > 0 else 0
        
        pygame.draw.rect(self.screen, COLOR_UI_PANEL, 
                        (bx - 5, by - 5, bar_w + 10, bar_h + 10), 
                        border_radius=5)
        pygame.draw.rect(self.screen, COLOR_UI_BORDER, 
                        (bx - 5, by - 5, bar_w + 10, bar_h + 10), 2,
                        border_radius=5)
        
        pygame.draw.rect(self.screen, COLOR_HP_BG, (bx, by, bar_w, bar_h), border_radius=3)
        pygame.draw.rect(self.screen, COLOR_HP_BAR, 
                        (bx, by, int(bar_w * hp_ratio), bar_h), border_radius=3)
        pygame.draw.rect(self.screen, COLOR_HP_BORDER, (bx, by, bar_w, bar_h), 1, border_radius=3)
        
        hp_text = self.font.render(f"HP: {p.hp}/{p.max_hp}", True, COLOR_WHITE)
        hp_text_rect = hp_text.get_rect(center=(bx + bar_w // 2, by + bar_h // 2))
        self.screen.blit(hp_text, hp_text_rect)
        
        info_y = by + bar_h + panel_spacing + 10
        info = [
            f"Level: {p.level}  XP: {p.xp}/{p.xp_to_next()}  Gold: {p.gold}",
            f"ATK: {p.atk}  DEF: {p.def_stat}  Depth: {self.depth}  Kills: {p.kills}",
        ]
        
        for i, line in enumerate(info):
            text = self.small_font.render(line, True, COLOR_TEXT)
            text_bg = pygame.Surface((text.get_width() + 10, text.get_height() + 4))
            text_bg.fill(COLOR_UI_PANEL)
            text_bg.set_alpha(200)
            self.screen.blit(text_bg, (bx - 5, info_y + i * 22 - 2))
            self.screen.blit(text, (bx, info_y + i * 22))
        
        log_panel_height = 180
        log_panel_y = SCREEN_HEIGHT - log_panel_height - panel_padding
        
        log_surface = pygame.Surface((SCREEN_WIDTH // 2 + 100, log_panel_height))
        log_surface.fill(COLOR_UI_PANEL)
        log_surface.set_alpha(230)
        self.screen.blit(log_surface, (panel_padding - 5, log_panel_y - 5))
        
        pygame.draw.rect(self.screen, COLOR_UI_BORDER,
                        (panel_padding - 5, log_panel_y - 5, 
                         SCREEN_WIDTH // 2 + 100, log_panel_height), 2)
        
        log_title = self.small_font.render("--- Message Log ---", True, COLOR_TEXT_DIM)
        self.screen.blit(log_title, (panel_padding, log_panel_y))
        
        log_start_y = log_panel_y + 25
        for i, msg in enumerate(self.log[-8:]):
            color = COLOR_LOG
            if "died" in msg or "Killed" in msg:
                color = (255, 100, 100)
            elif "Healed" in msg or "Level up" in msg:
                color = (100, 255, 100)
            elif "Got" in msg and "gold" in msg:
                color = (255, 215, 0)
            
            text = self.small_font.render(msg, True, color)
            self.screen.blit(text, (panel_padding + 10, log_start_y + i * 18))
        
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            game_over_font = pygame.font.Font(None, 64)
            go_text = game_over_font.render("YOU DIED", True, (255, 50, 50))
            go_text_rect = go_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(go_text, go_text_rect)
            
            restart_text = self.font.render("Press R to restart", True, (200, 200, 200))
            restart_text_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(restart_text, restart_text_rect)
        
        help_text = self.small_font.render(
            "WASD/Arrows: Move  .: Wait  Attack by walking into enemies  Stairs: Go down", 
            True, COLOR_TEXT_DIM
        )
        help_bg = pygame.Surface((help_text.get_width() + 20, help_text.get_height() + 10))
        help_bg.fill(COLOR_UI_PANEL)
        help_bg.set_alpha(200)
        self.screen.blit(help_bg, (SCREEN_WIDTH // 2 - help_text.get_width() // 2 - 10, 
                                    SCREEN_HEIGHT - help_text.get_height() - 15))
        self.screen.blit(help_text, (SCREEN_WIDTH // 2 - help_text.get_width() // 2,
                                     SCREEN_HEIGHT - help_text.get_height() - 10))


if __name__ == "__main__":
    Game().run()
