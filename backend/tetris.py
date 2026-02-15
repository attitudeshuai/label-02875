"""
俄罗斯方块游戏
使用 Pygame 实现

控制方式：
- 左箭头：左移
- 右箭头：右移
- 上箭头：旋转
- 下箭头：加速下落
- 空格键：直接落到底部
- P：暂停/继续
- R：重新开始
- ESC：退出游戏
"""

import pygame
import random
import sys

# 初始化 Pygame
pygame.init()

# 游戏常量
BLOCK_SIZE = 30  # 每个方块的大小
GRID_WIDTH = 10  # 游戏区域宽度（方块数）
GRID_HEIGHT = 20  # 游戏区域高度（方块数）
SIDEBAR_WIDTH = 200  # 侧边栏宽度
PADDING = 20  # 统一内边距

# 窗口尺寸
GAME_AREA_WIDTH = GRID_WIDTH * BLOCK_SIZE
GAME_AREA_HEIGHT = GRID_HEIGHT * BLOCK_SIZE
# 左边距 + 游戏区 + 中间距 + 侧边栏 + 右边距
WINDOW_WIDTH = PADDING + GAME_AREA_WIDTH + PADDING + SIDEBAR_WIDTH + PADDING
WINDOW_HEIGHT = PADDING + GAME_AREA_HEIGHT + PADDING

# 颜色定义 - 使用更现代的配色
COLORS = {
    'background': (15, 15, 35),      # 深蓝黑背景
    'sidebar_bg': (25, 25, 50),      # 侧边栏背景
    'panel_bg': (35, 35, 65),        # 面板背景
    'border': (60, 60, 100),         # 边框颜色
    'grid_line': (30, 30, 55),       # 网格线颜色
    'white': (255, 255, 255),
    'gray': (150, 150, 170),
    'dark_gray': (80, 80, 100),
    'title': (100, 200, 255),        # 标题颜色
    'score_color': (255, 215, 0),    # 金色分数
    'level_color': (0, 255, 200),    # 青绿色等级
    'lines_color': (255, 100, 150),  # 粉色行数
    # 方块颜色 - 更鲜艳
    'cyan': (0, 240, 255),           # I
    'yellow': (255, 240, 0),         # O
    'purple': (180, 80, 255),        # T
    'green': (80, 255, 80),          # S
    'red': (255, 80, 80),            # Z
    'blue': (80, 120, 255),          # J
    'orange': (255, 180, 50),        # L
}

# 方块形状定义（每种形状有4种旋转状态）
SHAPES = {
    'I': [
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ],
    'O': [
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ],
    'T': [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'S': [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 1), (2, 1), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'Z': [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    'J': [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    'L': [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
}

# 形状对应的颜色
SHAPE_COLORS = {
    'I': 'cyan',
    'O': 'yellow',
    'T': 'purple',
    'S': 'green',
    'Z': 'red',
    'J': 'blue',
    'L': 'orange',
}


class Tetromino:
    """俄罗斯方块类"""
    
    def __init__(self, shape_name=None):
        if shape_name is None:
            shape_name = random.choice(list(SHAPES.keys()))
        self.shape_name = shape_name
        self.shape = SHAPES[shape_name]
        self.color = COLORS[SHAPE_COLORS[shape_name]]
        self.rotation = 0
        self.x = GRID_WIDTH // 2 - 2
        self.y = 0
    
    def get_blocks(self):
        """获取当前方块的所有格子位置"""
        return [(self.x + dx, self.y + dy) 
                for dx, dy in self.shape[self.rotation]]
    
    def rotate(self):
        """旋转方块"""
        self.rotation = (self.rotation + 1) % 4
    
    def rotate_back(self):
        """反向旋转方块"""
        self.rotation = (self.rotation - 1) % 4


class TetrisGame:
    """俄罗斯方块游戏主类"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption('俄罗斯方块 - Tetris')
        self.clock = pygame.time.Clock()
        
        # 游戏区域偏移（留出边距）
        self.game_offset_x = PADDING
        self.game_offset_y = PADDING
        
        # 加载字体
        self.load_fonts()
        
        self.reset_game()
    
    def load_fonts(self):
        """加载字体"""
        # 中文字体路径列表
        chinese_font_paths = [
            # macOS 字体
            '/System/Library/Fonts/PingFang.ttc',
            '/System/Library/Fonts/STHeiti Light.ttc',
            '/System/Library/Fonts/Hiragino Sans GB.ttc',
            # Linux 字体 (Docker 容器中安装的文泉驿字体)
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
            '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
            '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
            # Windows 字体
            'C:/Windows/Fonts/msyh.ttc',
            'C:/Windows/Fonts/simsun.ttc',
        ]
        
        # 尝试加载中文字体
        self.font_small = None
        self.font_medium = None
        self.font_large = None
        self.font_title = None
        
        for font_path in chinese_font_paths:
            try:
                self.font_small = pygame.font.Font(font_path, 16)
                self.font_medium = pygame.font.Font(font_path, 20)
                self.font_large = pygame.font.Font(font_path, 28)
                self.font_title = pygame.font.Font(font_path, 36)
                break
            except:
                continue
        
        # 如果没有找到中文字体，使用默认字体
        if self.font_small is None:
            self.font_small = pygame.font.Font(None, 20)
            self.font_medium = pygame.font.Font(None, 24)
            self.font_large = pygame.font.Font(None, 32)
            self.font_title = pygame.font.Font(None, 42)
    
    def reset_game(self):
        """重置游戏"""
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.game_over = False
        self.paused = False
        self.started = False  # 游戏是否已开始
        self.fall_time = 0
        self.fall_speed = 500
    
    def start_game(self):
        """开始游戏"""
        self.started = True
        self.paused = False
    
    def valid_position(self, piece, offset_x=0, offset_y=0):
        """检查方块位置是否有效"""
        for x, y in piece.get_blocks():
            new_x = x + offset_x
            new_y = y + offset_y
            
            if new_x < 0 or new_x >= GRID_WIDTH:
                return False
            if new_y >= GRID_HEIGHT:
                return False
            if new_y >= 0 and self.grid[new_y][new_x] is not None:
                return False
        
        return True
    
    def lock_piece(self):
        """将当前方块锁定到网格"""
        for x, y in self.current_piece.get_blocks():
            if y >= 0:
                self.grid[y][x] = self.current_piece.color
        
        lines = self.clear_lines()
        self.lines_cleared += lines
        
        score_table = {0: 0, 1: 100, 2: 300, 3: 500, 4: 800}
        self.score += score_table.get(lines, 0) * self.level
        
        self.level = self.lines_cleared // 10 + 1
        self.fall_speed = max(100, 500 - (self.level - 1) * 50)
        
        self.current_piece = self.next_piece
        self.next_piece = Tetromino()
        
        if not self.valid_position(self.current_piece):
            self.game_over = True
    
    def clear_lines(self):
        """清除完整的行"""
        lines_to_clear = []
        for y in range(GRID_HEIGHT):
            if all(self.grid[y][x] is not None for x in range(GRID_WIDTH)):
                lines_to_clear.append(y)
        
        for y in lines_to_clear:
            del self.grid[y]
            self.grid.insert(0, [None for _ in range(GRID_WIDTH)])
        
        return len(lines_to_clear)
    
    def move(self, dx, dy):
        """移动当前方块"""
        if self.valid_position(self.current_piece, dx, dy):
            self.current_piece.x += dx
            self.current_piece.y += dy
            return True
        return False
    
    def rotate(self):
        """旋转当前方块"""
        self.current_piece.rotate()
        if not self.valid_position(self.current_piece):
            for offset in [1, -1, 2, -2]:
                if self.valid_position(self.current_piece, offset, 0):
                    self.current_piece.x += offset
                    return
            self.current_piece.rotate_back()
    
    def hard_drop(self):
        """直接落到底部"""
        while self.move(0, 1):
            self.score += 2
        self.lock_piece()
    
    def get_ghost_position(self):
        """获取幽灵方块位置"""
        ghost_y = self.current_piece.y
        while self.valid_position(self.current_piece, 0, ghost_y - self.current_piece.y + 1):
            ghost_y += 1
        return ghost_y
    
    def draw_rounded_rect(self, surface, color, rect, radius=8):
        """绘制圆角矩形"""
        pygame.draw.rect(surface, color, rect, border_radius=radius)
    
    def draw_block(self, x, y, color, alpha=255, offset_x=0, offset_y=0):
        """绘制单个方块（带3D效果）"""
        px = offset_x + x * BLOCK_SIZE
        py = offset_y + y * BLOCK_SIZE
        
        if alpha < 255:
            # 幽灵方块
            s = pygame.Surface((BLOCK_SIZE - 2, BLOCK_SIZE - 2), pygame.SRCALPHA)
            s.fill((*color, alpha))
            self.screen.blit(s, (px + 1, py + 1))
            pygame.draw.rect(self.screen, (*color, alpha), 
                           (px + 1, py + 1, BLOCK_SIZE - 2, BLOCK_SIZE - 2), 1)
        else:
            # 主体
            rect = pygame.Rect(px + 1, py + 1, BLOCK_SIZE - 2, BLOCK_SIZE - 2)
            pygame.draw.rect(self.screen, color, rect, border_radius=3)
            
            # 高光（左上）
            lighter = tuple(min(255, c + 60) for c in color)
            pygame.draw.line(self.screen, lighter, (px + 3, py + 3), (px + BLOCK_SIZE - 5, py + 3), 2)
            pygame.draw.line(self.screen, lighter, (px + 3, py + 3), (px + 3, py + BLOCK_SIZE - 5), 2)
            
            # 阴影（右下）
            darker = tuple(max(0, c - 60) for c in color)
            pygame.draw.line(self.screen, darker, (px + BLOCK_SIZE - 3, py + 5), 
                           (px + BLOCK_SIZE - 3, py + BLOCK_SIZE - 3), 2)
            pygame.draw.line(self.screen, darker, (px + 5, py + BLOCK_SIZE - 3), 
                           (px + BLOCK_SIZE - 3, py + BLOCK_SIZE - 3), 2)
    
    def draw_game_area(self):
        """绘制游戏区域"""
        # 游戏区域背景
        game_rect = pygame.Rect(self.game_offset_x - 3, self.game_offset_y - 3,
                               GAME_AREA_WIDTH + 6, GAME_AREA_HEIGHT + 6)
        pygame.draw.rect(self.screen, COLORS['border'], game_rect, border_radius=5)
        
        game_inner = pygame.Rect(self.game_offset_x, self.game_offset_y,
                                GAME_AREA_WIDTH, GAME_AREA_HEIGHT)
        pygame.draw.rect(self.screen, (10, 10, 25), game_inner)
        
        # 绘制网格线
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, COLORS['grid_line'],
                           (self.game_offset_x + x * BLOCK_SIZE, self.game_offset_y),
                           (self.game_offset_x + x * BLOCK_SIZE, self.game_offset_y + GAME_AREA_HEIGHT))
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, COLORS['grid_line'],
                           (self.game_offset_x, self.game_offset_y + y * BLOCK_SIZE),
                           (self.game_offset_x + GAME_AREA_WIDTH, self.game_offset_y + y * BLOCK_SIZE))
        
        # 绘制已放置的方块
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if self.grid[y][x] is not None:
                    self.draw_block(x, y, self.grid[y][x], 
                                  offset_x=self.game_offset_x, offset_y=self.game_offset_y)
        
        # 绘制幽灵方块
        ghost_y = self.get_ghost_position()
        for x, y in self.current_piece.get_blocks():
            ghost_block_y = y + (ghost_y - self.current_piece.y)
            if ghost_block_y >= 0:
                self.draw_block(x, ghost_block_y, self.current_piece.color, alpha=40,
                              offset_x=self.game_offset_x, offset_y=self.game_offset_y)
        
        # 绘制当前方块
        for x, y in self.current_piece.get_blocks():
            if y >= 0:
                self.draw_block(x, y, self.current_piece.color,
                              offset_x=self.game_offset_x, offset_y=self.game_offset_y)
    
    def draw_panel(self, x, y, width, height, title, value, value_color):
        """绘制信息面板"""
        # 面板背景
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], panel_rect, 2, border_radius=10)
        
        # 标题
        title_surface = self.font_medium.render(title, True, COLORS['gray'])
        title_rect = title_surface.get_rect(centerx=x + width // 2, top=y + 12)
        self.screen.blit(title_surface, title_rect)
        
        # 数值
        value_surface = self.font_large.render(str(value), True, value_color)
        value_rect = value_surface.get_rect(centerx=x + width // 2, top=y + 40)
        self.screen.blit(value_surface, value_rect)
    
    def draw_sidebar(self):
        """绘制侧边栏"""
        # 侧边栏起始位置：游戏区域右边 + 间距
        sidebar_x = self.game_offset_x + GAME_AREA_WIDTH + PADDING
        sidebar_width = SIDEBAR_WIDTH
        sidebar_y = self.game_offset_y  # 与游戏区域顶部对齐
        sidebar_height = GAME_AREA_HEIGHT  # 与游戏区域高度相同
        
        # 侧边栏背景
        sidebar_rect = pygame.Rect(sidebar_x, sidebar_y, sidebar_width, sidebar_height)
        pygame.draw.rect(self.screen, COLORS['sidebar_bg'], sidebar_rect, border_radius=10)
        
        # 内边距
        inner_padding = 10
        panel_width = sidebar_width - inner_padding * 2
        panel_x = sidebar_x + inner_padding
        
        # === 计算各面板高度，使其均匀分布 ===
        # 面板间距
        panel_gap = 10
        # 下一个方块区域高度
        next_panel_height = 120
        # 统计面板高度
        stat_panel_height = 75
        # 控制说明高度
        controls_height = 150
        
        # 计算总高度
        total_content_height = (next_panel_height + panel_gap + 
                               stat_panel_height * 3 + panel_gap * 2 + 
                               panel_gap + controls_height)
        
        # 计算起始Y位置使内容垂直居中
        start_y = sidebar_y + (sidebar_height - total_content_height) // 2
        
        # === 下一个方块区域 ===
        next_panel_y = start_y
        next_rect = pygame.Rect(panel_x, next_panel_y, panel_width, next_panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], next_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], next_rect, 2, border_radius=10)
        
        # "下一个" 标题
        next_title = self.font_medium.render('下一个', True, COLORS['title'])
        next_title_rect = next_title.get_rect(centerx=sidebar_x + sidebar_width // 2, top=next_panel_y + 8)
        self.screen.blit(next_title, next_title_rect)
        
        # 绘制下一个方块预览
        preview_block_size = 20
        blocks = self.next_piece.shape[0]
        min_x = min(b[0] for b in blocks)
        max_x = max(b[0] for b in blocks)
        min_y = min(b[1] for b in blocks)
        max_y = max(b[1] for b in blocks)
        
        block_width = (max_x - min_x + 1) * preview_block_size
        block_height = (max_y - min_y + 1) * preview_block_size
        
        preview_x = sidebar_x + (sidebar_width - block_width) // 2
        preview_y = next_panel_y + 38 + (next_panel_height - 45 - block_height) // 2
        
        for dx, dy in blocks:
            px = preview_x + (dx - min_x) * preview_block_size
            py = preview_y + (dy - min_y) * preview_block_size
            rect = pygame.Rect(px + 1, py + 1, preview_block_size - 2, preview_block_size - 2)
            pygame.draw.rect(self.screen, self.next_piece.color, rect, border_radius=3)
            # 高光
            lighter = tuple(min(255, c + 60) for c in self.next_piece.color)
            pygame.draw.line(self.screen, lighter, (px + 3, py + 3), (px + preview_block_size - 5, py + 3), 1)
        
        # === 统计信息面板 ===
        current_y = next_panel_y + next_panel_height + panel_gap
        
        # 分数面板
        self.draw_panel(panel_x, current_y, panel_width, stat_panel_height, 
                       '分 数', self.score, COLORS['score_color'])
        current_y += stat_panel_height + panel_gap
        
        # 等级面板
        self.draw_panel(panel_x, current_y, panel_width, stat_panel_height,
                       '等 级', self.level, COLORS['level_color'])
        current_y += stat_panel_height + panel_gap
        
        # 消除行数面板
        self.draw_panel(panel_x, current_y, panel_width, stat_panel_height,
                       '消除行数', self.lines_cleared, COLORS['lines_color'])
        current_y += stat_panel_height + panel_gap
        
        # === 控制说明 ===
        controls_y = current_y
        controls_rect = pygame.Rect(panel_x, controls_y, panel_width, controls_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], controls_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], controls_rect, 2, border_radius=10)
        
        # 控制说明标题
        ctrl_title = self.font_medium.render('操作说明', True, COLORS['title'])
        ctrl_title_rect = ctrl_title.get_rect(centerx=panel_x + panel_width // 2, top=controls_y + 8)
        self.screen.blit(ctrl_title, ctrl_title_rect)
        
        # 控制说明内容
        controls = [
            ('← →', '移动'),
            ('↑', '旋转'),
            ('↓', '加速'),
            ('空格', '落下'),
            ('P', '暂停'),
            ('R', '重开'),
        ]
        
        ctrl_y = controls_y + 35
        for key, desc in controls:
            # 按键
            key_surface = self.font_small.render(key, True, COLORS['title'])
            self.screen.blit(key_surface, (panel_x + 15, ctrl_y))
            # 描述
            desc_surface = self.font_small.render(desc, True, COLORS['gray'])
            self.screen.blit(desc_surface, (panel_x + 65, ctrl_y))
            ctrl_y += 18
    
    def draw_start_screen(self):
        """绘制开始界面"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.screen.blit(overlay, (0, 0))
        
        # 中央面板
        panel_width = 340
        panel_height = 280
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=20)
        pygame.draw.rect(self.screen, COLORS['title'], panel_rect, 3, border_radius=20)
        
        # 游戏标题
        title_surface = self.font_title.render('俄罗斯方块', True, COLORS['title'])
        title_rect = title_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 50)
        self.screen.blit(title_surface, title_rect)
        
        # 英文副标题
        sub_surface = self.font_medium.render('TETRIS', True, COLORS['gray'])
        sub_rect = sub_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 90)
        self.screen.blit(sub_surface, sub_rect)
        
        # 分隔线
        line_y = panel_y + 120
        pygame.draw.line(self.screen, COLORS['border'], 
                        (panel_x + 30, line_y), (panel_x + panel_width - 30, line_y), 2)
        
        # 开始提示
        start_surface = self.font_large.render('按 空格键 开始游戏', True, COLORS['score_color'])
        start_rect = start_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 160)
        self.screen.blit(start_surface, start_rect)
        
        # 或者提示
        or_surface = self.font_small.render('或按 Enter 键', True, COLORS['gray'])
        or_rect = or_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 195)
        self.screen.blit(or_surface, or_rect)
        
        # 控制说明
        controls_text = '← → 移动 | ↑ 旋转 | ↓ 加速 | P 暂停'
        ctrl_surface = self.font_small.render(controls_text, True, COLORS['dark_gray'])
        ctrl_rect = ctrl_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 245)
        self.screen.blit(ctrl_surface, ctrl_rect)
    
    def draw_overlay(self, title, subtitle, title_color=None):
        """绘制覆盖层"""
        if title_color is None:
            title_color = COLORS['white']
            
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # 中央面板
        panel_width = 280
        panel_height = 160
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, COLORS['border'], panel_rect, 3, border_radius=15)
        
        # 标题
        title_surface = self.font_title.render(title, True, title_color)
        title_rect = title_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 50)
        self.screen.blit(title_surface, title_rect)
        
        # 副标题
        sub_surface = self.font_medium.render(subtitle, True, COLORS['gray'])
        sub_rect = sub_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 100)
        self.screen.blit(sub_surface, sub_rect)
    
    def draw_game_over(self):
        """绘制游戏结束画面"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # 中央面板
        panel_width = 300
        panel_height = 200
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (255, 80, 80), panel_rect, 3, border_radius=15)
        
        # 游戏结束
        title_surface = self.font_title.render('游戏结束', True, COLORS['red'])
        title_rect = title_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 45)
        self.screen.blit(title_surface, title_rect)
        
        # 最终分数
        score_surface = self.font_large.render(f'最终分数: {self.score}', True, COLORS['score_color'])
        score_rect = score_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 100)
        self.screen.blit(score_surface, score_rect)
        
        # 提示
        hint_surface = self.font_medium.render('按 R 重新开始', True, COLORS['gray'])
        hint_rect = hint_surface.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 150)
        self.screen.blit(hint_surface, hint_rect)
    
    def draw_pause(self):
        """绘制暂停画面"""
        self.draw_overlay('游戏暂停', '按 P 继续游戏', COLORS['title'])
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                # 重新开始游戏
                if event.key == pygame.K_r:
                    self.reset_game()
                    return True
                
                # 未开始状态：等待开始
                if not self.started:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.start_game()
                    continue
                
                # 游戏结束状态：等待重开
                if self.game_over:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.reset_game()
                        self.start_game()
                    continue
                
                # 暂停/继续
                if event.key == pygame.K_p:
                    self.paused = not self.paused
                    continue
                
                # 暂停状态下也可以用空格继续
                if self.paused:
                    if event.key == pygame.K_SPACE:
                        self.paused = False
                    continue
                
                # 游戏中的操作
                if event.key == pygame.K_LEFT:
                    self.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    self.move(1, 0)
                elif event.key == pygame.K_DOWN:
                    if self.move(0, 1):
                        self.score += 1
                elif event.key == pygame.K_UP:
                    self.rotate()
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()
        
        return True
    
    def update(self, dt):
        """更新游戏状态"""
        if not self.started or self.game_over or self.paused:
            return
        
        self.fall_time += dt
        if self.fall_time >= self.fall_speed:
            self.fall_time = 0
            if not self.move(0, 1):
                self.lock_piece()
    
    def draw(self):
        """绘制游戏画面"""
        # 背景
        self.screen.fill(COLORS['background'])
        
        # 绘制游戏区域和侧边栏
        self.draw_game_area()
        self.draw_sidebar()
        
        # 覆盖层（按优先级显示）
        if not self.started:
            self.draw_start_screen()
        elif self.game_over:
            self.draw_game_over()
        elif self.paused:
            self.draw_pause()
        
        pygame.display.flip()
    
    def run(self):
        """运行游戏主循环"""
        running = True
        while running:
            dt = self.clock.tick(60)
            
            running = self.handle_events()
            self.update(dt)
            self.draw()
        
        pygame.quit()
        sys.exit()


if __name__ == '__main__':
    game = TetrisGame()
    game.run()
