import pygame
import math
from config import *


class GraphicsRenderer:
    """高级图形渲染器 - 实现地牢游戏的视觉效果"""
    
    def __init__(self, screen, font, small_font):
        self.screen = screen
        self.font = font
        self.small_font = small_font
        self.tile_size = TILE_SIZE
        self.animation_time = 0
        
        self._precompute_tile_patterns()
    
    def _precompute_tile_patterns(self):
        """预计算瓦片图案"""
        self.floor_pattern = pygame.Surface((self.tile_size, self.tile_size))
        self.floor_pattern.set_colorkey((0, 0, 0))
        
        for x in range(0, self.tile_size, 4):
            for y in range(0, self.tile_size, 4):
                if (x + y) % 8 == 0:
                    pygame.draw.rect(self.floor_pattern, (5, 5, 8), (x, y, 4, 4))
    
    def _color_lerp(self, color1, color2, t):
        """颜色插值"""
        return (
            int(color1[0] + (color2[0] - color1[0]) * t),
            int(color1[1] + (color2[1] - color1[1]) * t),
            int(color1[2] + (color2[2] - color1[2]) * t)
        )
    
    def _draw_gradient_rect(self, surface, rect, color_start, color_end, vertical=True):
        """绘制渐变矩形"""
        x, y, w, h = rect
        if vertical:
            for i in range(h):
                t = i / max(h - 1, 1)
                color = self._color_lerp(color_start, color_end, t)
                pygame.draw.line(surface, color, (x, y + i), (x + w - 1, y + i))
        else:
            for i in range(w):
                t = i / max(w - 1, 1)
                color = self._color_lerp(color_start, color_end, t)
                pygame.draw.line(surface, color, (x + i, y), (x + i, y + h - 1))
    
    def _draw_shadow(self, surface, rect, shadow_depth=4):
        """绘制阴影效果"""
        x, y, w, h = rect
        shadow_color = (0, 0, 0, 100)
        
        temp_surface = pygame.Surface((w, h), pygame.SRCALPHA)
        temp_surface.fill((0, 0, 0, 0))
        
        for i in range(shadow_depth):
            alpha = int(60 * (1 - i / shadow_depth))
            edge_color = (0, 0, 0, alpha)
            pygame.draw.line(temp_surface, edge_color, (i, h - i - 1), (w - i - 1, h - i - 1))
            pygame.draw.line(temp_surface, edge_color, (w - i - 1, i), (w - i - 1, h - i - 1))
        
        surface.blit(temp_surface, (x, y))
    
    def _draw_highlight(self, surface, rect, highlight_depth=2):
        """绘制高光效果"""
        x, y, w, h = rect
        
        for i in range(highlight_depth):
            alpha = int(120 * (1 - i / highlight_depth))
            edge_color = (255, 255, 255, alpha)
            temp_surface = pygame.Surface((w, h), pygame.SRCALPHA)
            temp_surface.fill((0, 0, 0, 0))
            pygame.draw.line(temp_surface, edge_color, (i, i), (w - i - 1, i))
            pygame.draw.line(temp_surface, edge_color, (i, i), (i, h - i - 1))
            surface.blit(temp_surface, (x, y))
    
    def draw_wall(self, x, y, visible=True, explored=False):
        """绘制墙壁"""
        if visible:
            base_color = COLOR_WALL
            highlight_color = COLOR_WALL_HIGHLIGHT
            shadow_color = COLOR_WALL_SHADOW
        elif explored:
            base_color = COLOR_WALL_SEEN
            highlight_color = self._color_lerp(COLOR_WALL_SEEN, (50, 40, 35), 0.3)
            shadow_color = self._color_lerp(COLOR_WALL_SEEN, (25, 20, 15), 0.3)
        else:
            return
        
        rect = (x, y, self.tile_size, self.tile_size)
        
        self._draw_gradient_rect(self.screen, rect, highlight_color, shadow_color, vertical=True)
        
        pygame.draw.rect(self.screen, base_color, (x + 2, y + 2, self.tile_size - 4, self.tile_size - 4))
        
        brick_size = 8
        for brick_y in range(0, self.tile_size, brick_size):
            offset = (brick_y // brick_size) % 2 * (brick_size // 2)
            for brick_x in range(-offset, self.tile_size, brick_size):
                bx = x + max(0, brick_x)
                bw = min(brick_size, self.tile_size - max(0, brick_x))
                if bw > 0:
                    pygame.draw.line(self.screen, shadow_color, 
                                    (bx, y + brick_y), (bx + bw - 1, y + brick_y), 1)
                    if brick_x >= 0 and brick_x + brick_size <= self.tile_size:
                        pygame.draw.line(self.screen, shadow_color,
                                        (x + brick_x, y + brick_y), (x + brick_x, y + brick_y + brick_size - 1), 1)
        
        if visible:
            self._draw_highlight(self.screen, rect, 1)
            self._draw_shadow(self.screen, rect, 2)
    
    def draw_floor(self, x, y, visible=True, explored=False):
        """绘制地板"""
        if visible:
            base_color = COLOR_FLOOR
            highlight_color = COLOR_FLOOR_HIGHLIGHT
        elif explored:
            base_color = COLOR_FLOOR_SEEN
            highlight_color = self._color_lerp(COLOR_FLOOR_SEEN, (30, 30, 40), 0.5)
        else:
            return
        
        rect = (x, y, self.tile_size, self.tile_size)
        
        pygame.draw.rect(self.screen, base_color, rect)
        
        if visible:
            tile_hash = (int(x / self.tile_size) * 31 + int(y / self.tile_size)) % 100
            if tile_hash < 30:
                spot_color = self._color_lerp(base_color, (30, 30, 40), 0.3)
                spot_x = x + 4 + (tile_hash % 5) * 4
                spot_y = y + 4 + ((tile_hash * 7) % 5) * 4
                pygame.draw.circle(self.screen, spot_color, (spot_x, spot_y), 2)
            
            self.screen.blit(self.floor_pattern, (x, y))
    
    def draw_stairs(self, x, y, visible=True):
        """绘制楼梯"""
        if not visible:
            return
        
        rect = (x, y, self.tile_size, self.tile_size)
        
        pygame.draw.rect(self.screen, COLOR_FLOOR, rect)
        
        stair_color = COLOR_STAIRS
        highlight_color = COLOR_STAIRS_HIGHLIGHT
        
        num_steps = 4
        step_height = self.tile_size // num_steps
        
        for i in range(num_steps):
            step_y = y + i * step_height
            step_width = self.tile_size - i * (self.tile_size // (num_steps * 2))
            step_x = x + (self.tile_size - step_width) // 2
            
            step_rect = (step_x, step_y, step_width, step_height)
            pygame.draw.rect(self.screen, stair_color, step_rect)
            
            pygame.draw.line(self.screen, highlight_color,
                           (step_x, step_y), (step_x + step_width - 1, step_y), 1)
            
            pygame.draw.line(self.screen, self._color_lerp(stair_color, (0, 0, 0), 0.3),
                           (step_x, step_y + step_height - 1), 
                           (step_x + step_width - 1, step_y + step_height - 1), 1)
        
        pulse = (math.sin(self.animation_time * 2) + 1) / 2
        glow_color = self._color_lerp(stair_color, highlight_color, 0.5 + pulse * 0.5)
        glow_surface = pygame.Surface((self.tile_size, self.tile_size), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*glow_color, 30), (0, 0, self.tile_size, self.tile_size))
        self.screen.blit(glow_surface, (x, y))
    
    def draw_player(self, x, y):
        """绘制玩家角色"""
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        
        pulse = (math.sin(self.animation_time * 3) + 1) / 2
        glow_radius = int(self.tile_size * 0.8)
        glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        
        for i in range(glow_radius, 0, -2):
            alpha = int(20 * (1 - i / glow_radius))
            color = (*COLOR_PLAYER, alpha)
            pygame.draw.circle(glow_surface, color, (glow_radius, glow_radius), i)
        
        self.screen.blit(glow_surface, (center_x - glow_radius, center_y - glow_radius))
        
        body_radius = int(self.tile_size * 0.35)
        pygame.draw.circle(self.screen, COLOR_PLAYER_SHADOW, 
                          (center_x + 2, center_y + 2), body_radius)
        
        pygame.draw.circle(self.screen, COLOR_PLAYER, 
                          (center_x, center_y), body_radius)
        
        pygame.draw.circle(self.screen, COLOR_PLAYER_HIGHLIGHT,
                          (center_x, center_y), body_radius, 2)
        
        eye_y = center_y - 2
        eye_offset = 4
        eye_radius = 2
        
        pygame.draw.circle(self.screen, COLOR_WHITE,
                          (center_x - eye_offset, eye_y), eye_radius)
        pygame.draw.circle(self.screen, COLOR_WHITE,
                          (center_x + eye_offset, eye_y), eye_radius)
        
        pygame.draw.circle(self.screen, (30, 30, 50),
                          (center_x - eye_offset, eye_y), 1)
        pygame.draw.circle(self.screen, (30, 30, 50),
                          (center_x + eye_offset, eye_y), 1)
    
    def draw_enemy(self, x, y, enemy):
        """绘制敌人"""
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        
        body_color = enemy.body_color if hasattr(enemy, 'body_color') else enemy.color
        eye_color = enemy.eye_color if hasattr(enemy, 'eye_color') else (255, 50, 50)
        
        enemy_type = enemy.name.lower() if hasattr(enemy, 'name') else 'unknown'
        
        if enemy_type == 'rat':
            self._draw_rat(center_x, center_y, body_color, eye_color)
        elif enemy_type == 'goblin':
            self._draw_goblin(center_x, center_y, body_color, eye_color)
        elif enemy_type == 'skeleton':
            self._draw_skeleton(center_x, center_y, body_color, eye_color)
        elif enemy_type == 'orc':
            self._draw_orc(center_x, center_y, body_color, eye_color)
        elif enemy_type == 'troll':
            self._draw_troll(center_x, center_y, body_color, eye_color)
        else:
            self._draw_generic_enemy(center_x, center_y, body_color, eye_color)
        
        if hasattr(enemy, 'hp') and hasattr(enemy, 'max_hp') and enemy.hp < enemy.max_hp:
            bar_width = self.tile_size - 4
            bar_height = 4
            bar_x = x + 2
            bar_y = y + 2
            
            hp_ratio = enemy.hp / enemy.max_hp
            
            pygame.draw.rect(self.screen, (60, 20, 20), (bar_x, bar_y, bar_width, bar_height))
            
            hp_color = self._color_lerp((220, 50, 50), (50, 220, 50), hp_ratio)
            pygame.draw.rect(self.screen, hp_color, 
                            (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))
    
    def _draw_rat(self, cx, cy, body_color, eye_color):
        """绘制老鼠"""
        body_width = 12
        body_height = 8
        pygame.draw.ellipse(self.screen, body_color,
                           (cx - body_width // 2, cy - body_height // 2, body_width, body_height))
        
        ear_size = 4
        pygame.draw.circle(self.screen, self._color_lerp(body_color, (255, 200, 200), 0.5),
                          (cx - 4, cy - 5), ear_size)
        pygame.draw.circle(self.screen, self._color_lerp(body_color, (255, 200, 200), 0.5),
                          (cx + 4, cy - 5), ear_size)
        
        pygame.draw.circle(self.screen, eye_color, (cx - 3, cy - 1), 2)
        pygame.draw.circle(self.screen, eye_color, (cx + 3, cy - 1), 2)
        
        pygame.draw.line(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.3),
                        (cx + body_width // 2, cy), (cx + body_width // 2 + 6, cy + 4), 1)
    
    def _draw_goblin(self, cx, cy, body_color, eye_color):
        """绘制哥布林"""
        body_radius = 10
        pygame.draw.circle(self.screen, body_color, (cx, cy), body_radius)
        
        pygame.draw.polygon(self.screen, body_color,
                           [(cx - 8, cy - 5), (cx - 14, cy - 12), (cx - 6, cy - 8)])
        pygame.draw.polygon(self.screen, body_color,
                           [(cx + 8, cy - 5), (cx + 14, cy - 12), (cx + 6, cy - 8)])
        
        pygame.draw.circle(self.screen, eye_color, (cx - 4, cy - 2), 3)
        pygame.draw.circle(self.screen, eye_color, (cx + 4, cy - 2), 3)
        
        pygame.draw.circle(self.screen, (0, 0, 0), (cx - 4, cy - 2), 1)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx + 4, cy - 2), 1)
        
        pygame.draw.rect(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.3),
                        (cx - 3, cy + 2, 6, 3))
    
    def _draw_skeleton(self, cx, cy, body_color, eye_color):
        """绘制骷髅"""
        head_radius = 10
        pygame.draw.circle(self.screen, body_color, (cx, cy), head_radius)
        
        pygame.draw.circle(self.screen, (0, 0, 0), (cx - 4, cy - 2), 4)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx + 4, cy - 2), 4)
        
        eye_glow = (math.sin(self.animation_time * 4) + 1) / 2
        glow_color = self._color_lerp((100, 20, 20), eye_color, eye_glow)
        pygame.draw.circle(self.screen, glow_color, (cx - 4, cy - 2), 2)
        pygame.draw.circle(self.screen, glow_color, (cx + 4, cy - 2), 2)
        
        pygame.draw.polygon(self.screen, (0, 0, 0),
                           [(cx, cy + 1), (cx - 2, cy + 4), (cx + 2, cy + 4)])
        
        pygame.draw.rect(self.screen, (0, 0, 0), (cx - 5, cy + 5, 10, 4))
        for i in range(-2, 3):
            pygame.draw.line(self.screen, body_color,
                           (cx + i * 2, cy + 5), (cx + i * 2, cy + 9), 1)
    
    def _draw_orc(self, cx, cy, body_color, eye_color):
        """绘制兽人"""
        body_radius = 12
        pygame.draw.circle(self.screen, body_color, (cx, cy), body_radius)
        
        pygame.draw.circle(self.screen, eye_color, (cx - 5, cy - 3), 3)
        pygame.draw.circle(self.screen, eye_color, (cx + 5, cy - 3), 3)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx - 5, cy - 3), 1)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx + 5, cy - 3), 1)
        
        pygame.draw.rect(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.4),
                        (cx - 5, cy + 2, 10, 5))
        
        pygame.draw.rect(self.screen, (255, 255, 255), (cx - 4, cy + 4, 2, 4))
        pygame.draw.rect(self.screen, (255, 255, 255), (cx + 2, cy + 4, 2, 4))
        
        pygame.draw.line(self.screen, (150, 100, 80),
                        (cx - 10, cy - 5), (cx - 8, cy - 10), 2)
        pygame.draw.line(self.screen, (150, 100, 80),
                        (cx + 10, cy - 5), (cx + 8, cy - 10), 2)
    
    def _draw_troll(self, cx, cy, body_color, eye_color):
        """绘制巨魔"""
        body_radius = 14
        pygame.draw.circle(self.screen, body_color, (cx, cy), body_radius)
        
        pygame.draw.circle(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.2),
                          (cx - 8, cy + 2), 3)
        pygame.draw.circle(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.2),
                          (cx + 6, cy - 4), 2)
        pygame.draw.circle(self.screen, self._color_lerp(body_color, (0, 0, 0), 0.2),
                          (cx + 2, cy + 6), 2)
        
        eye_y = cy - 4
        pygame.draw.circle(self.screen, eye_color, (cx - 5, eye_y), 4)
        pygame.draw.circle(self.screen, eye_color, (cx + 5, eye_y), 4)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx - 5, eye_y), 2)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx + 5, eye_y), 2)
        
        brow_color = self._color_lerp(body_color, (0, 0, 0), 0.4)
        pygame.draw.polygon(self.screen, brow_color,
                           [(cx - 9, eye_y - 4), (cx - 2, eye_y - 2), (cx - 8, eye_y - 2)])
        pygame.draw.polygon(self.screen, brow_color,
                           [(cx + 9, eye_y - 4), (cx + 2, eye_y - 2), (cx + 8, eye_y - 2)])
        
        mouth_color = self._color_lerp(body_color, (0, 0, 0), 0.5)
        pygame.draw.ellipse(self.screen, mouth_color,
                           (cx - 6, cy + 3, 12, 6))
        
        pygame.draw.rect(self.screen, (255, 255, 255), (cx - 4, cy + 5, 3, 4))
        pygame.draw.rect(self.screen, (255, 255, 255), (cx + 1, cy + 5, 3, 4))
    
    def _draw_generic_enemy(self, cx, cy, body_color, eye_color):
        """绘制通用敌人"""
        body_radius = 10
        pygame.draw.circle(self.screen, body_color, (cx, cy), body_radius)
        pygame.draw.circle(self.screen, eye_color, (cx - 3, cy - 2), 2)
        pygame.draw.circle(self.screen, eye_color, (cx + 3, cy - 2), 2)
    
    def draw_item(self, x, y, item):
        """绘制物品"""
        center_x = x + self.tile_size // 2
        center_y = y + self.tile_size // 2
        
        item_type = item.item_type if hasattr(item, 'item_type') else 'unknown'
        
        float_offset = math.sin(self.animation_time * 2 + x * 0.1) * 2
        
        if item_type == 'heal':
            self._draw_potion(center_x, center_y + float_offset, item)
        elif item_type in ['atk_buff', 'def_buff']:
            self._draw_scroll(center_x, center_y + float_offset, item)
        elif item_type == 'gold':
            self._draw_gold(center_x, center_y + float_offset, item)
        else:
            self._draw_generic_item(center_x, center_y + float_offset, item)
    
    def _draw_potion(self, cx, cy, item):
        """绘制药水"""
        liquid_color = item.liquid_color if hasattr(item, 'liquid_color') else item.color
        
        potion_width = 10
        potion_height = 14
        
        pygame.draw.rect(self.screen, (200, 200, 220),
                        (cx - potion_width // 2 - 1, cy - potion_height // 2, 
                         potion_width + 2, potion_height), 1)
        
        pygame.draw.ellipse(self.screen, liquid_color,
                           (cx - potion_width // 2, cy - potion_height // 2 + 2,
                            potion_width, potion_height - 4))
        
        pygame.draw.rect(self.screen, (180, 160, 140),
                        (cx - 3, cy - potion_height // 2 - 3, 6, 4))
        
        shine_x = cx - potion_width // 2 + 2
        pygame.draw.line(self.screen, (255, 255, 255),
                        (shine_x, cy - 2), (shine_x, cy + 2), 1)
    
    def _draw_scroll(self, cx, cy, item):
        """绘制卷轴"""
        paper_color = item.paper_color if hasattr(item, 'paper_color') else (255, 230, 200)
        
        scroll_width = 12
        scroll_height = 10
        
        pygame.draw.rect(self.screen, paper_color,
                        (cx - scroll_width // 2, cy - scroll_height // 2,
                         scroll_width, scroll_height))
        
        roll_radius = 2
        pygame.draw.circle(self.screen, 
                          self._color_lerp(paper_color, (150, 130, 100), 0.3),
                          (cx - scroll_width // 2, cy), roll_radius)
        pygame.draw.circle(self.screen,
                          self._color_lerp(paper_color, (150, 130, 100), 0.3),
                          (cx + scroll_width // 2, cy), roll_radius)
        
        rune_color = item.color
        for i in range(-1, 2):
            pygame.draw.line(self.screen, rune_color,
                           (cx - 3, cy + i * 3 - 1), (cx + 3, cy + i * 3 - 1), 1)
        
        magic_glow = (math.sin(self.animation_time * 3) + 1) / 2
        glow_surface = pygame.Surface((scroll_width + 4, scroll_height + 4), pygame.SRCALPHA)
        pygame.draw.rect(glow_surface, (*rune_color, int(20 * magic_glow)),
                        (0, 0, scroll_width + 4, scroll_height + 4))
        self.screen.blit(glow_surface, (cx - scroll_width // 2 - 2, cy - scroll_height // 2 - 2))
    
    def _draw_gold(self, cx, cy, item):
        """绘制金币"""
        highlight_color = item.highlight_color if hasattr(item, 'highlight_color') else (255, 240, 150)
        base_color = item.color
        
        coin_radius = 6
        
        shine_offset = math.sin(self.animation_time * 2) * 0.3 + 0.5
        
        pygame.draw.circle(self.screen, 
                          self._color_lerp(base_color, (150, 120, 0), 0.3),
                          (cx + 1, cy + 1), coin_radius)
        
        pygame.draw.circle(self.screen, base_color, (cx, cy), coin_radius)
        
        pygame.draw.arc(self.screen, highlight_color,
                       (cx - coin_radius + 1, cy - coin_radius + 1,
                        coin_radius * 2 - 2, coin_radius * 2 - 2),
                       math.pi * 0.7, math.pi * 1.3, 1)
        
        symbol_color = self._color_lerp(base_color, (150, 100, 0), 0.5)
        pygame.draw.circle(self.screen, symbol_color, (cx, cy), coin_radius - 2, 1)
        
        text_surface = self.small_font.render("$", True, symbol_color)
        text_rect = text_surface.get_rect(center=(cx, cy))
        self.screen.blit(text_surface, text_rect)
    
    def _draw_generic_item(self, cx, cy, item):
        """绘制通用物品"""
        pygame.draw.circle(self.screen, item.color, (cx, cy), 6)
        pygame.draw.circle(self.screen, (255, 255, 255), (cx - 2, cy - 2), 2)
    
    def update_animation(self, dt):
        """更新动画时间"""
        self.animation_time += dt
