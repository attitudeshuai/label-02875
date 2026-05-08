"""
渲染模块
负责游戏画面的渲染
"""

import pygame
from constants import (
    BLOCK_SIZE, GRID_WIDTH, GRID_HEIGHT, SIDEBAR_WIDTH, PADDING,
    GAME_AREA_WIDTH, GAME_AREA_HEIGHT, WINDOW_WIDTH, WINDOW_HEIGHT,
    COLORS, CHINESE_FONT_PATHS
)
from game_state import GameState
from game_engine import GameEngine
from logger import log_info, log_warning, log_error, log_debug
from exceptions import FontLoadError


class Renderer:
    """
    渲染器类
    
    负责所有游戏画面的渲染：
    - 游戏区域
    - 侧边栏
    - 覆盖层（开始/暂停/结束界面）
    """
    
    def __init__(self, screen: pygame.Surface, state: GameState, engine: GameEngine):
        """
        初始化渲染器
        
        Args:
            screen: Pygame 显示表面
            state: 游戏状态管理器
            engine: 游戏引擎
            
        Raises:
            FontLoadError: 字体加载完全失败时抛出
        """
        self.screen = screen
        self.state = state
        self.engine = engine
        
        # 游戏区域偏移（留出边距）
        self.game_offset_x = PADDING
        self.game_offset_y = PADDING
        
        # 加载字体
        self._load_fonts()
        
        log_info("渲染器初始化完成")
    
    def _load_fonts(self) -> None:
        """
        加载游戏字体
        
        尝试按优先级加载中文字体，如果全部失败则使用默认字体。
        """
        self.font_small = None
        self.font_medium = None
        self.font_large = None
        self.font_title = None
        
        loaded_font_path = None
        
        # 尝试加载中文字体
        for font_path in CHINESE_FONT_PATHS:
            try:
                self.font_small = pygame.font.Font(font_path, 16)
                self.font_medium = pygame.font.Font(font_path, 20)
                self.font_large = pygame.font.Font(font_path, 28)
                self.font_title = pygame.font.Font(font_path, 36)
                loaded_font_path = font_path
                log_info(f"成功加载中文字体: {font_path}")
                break
            except FileNotFoundError:
                log_debug(f"字体文件不存在: {font_path}")
                continue
            except OSError as e:
                log_debug(f"无法加载字体 {font_path}: {e}")
                continue
            except pygame.error as e:
                log_warning(f"Pygame 加载字体失败 {font_path}: {e}")
                continue
        
        # 如果没有找到中文字体，使用默认字体
        if self.font_small is None:
            log_warning("未找到中文字体，使用默认字体（中文可能无法正常显示）")
            try:
                self.font_small = pygame.font.Font(None, 20)
                self.font_medium = pygame.font.Font(None, 24)
                self.font_large = pygame.font.Font(None, 32)
                self.font_title = pygame.font.Font(None, 42)
                log_info("成功加载默认字体")
            except pygame.error as e:
                log_warning(f"默认字体加载失败: {e}，尝试系统字体兜底")
                try:
                    # 兜底：使用系统字体，避免字体加载失败阻止游戏运行
                    self.font_small = pygame.font.SysFont(None, 20)
                    self.font_medium = pygame.font.SysFont(None, 24)
                    self.font_large = pygame.font.SysFont(None, 32)
                    self.font_title = pygame.font.SysFont(None, 42)
                    log_info("成功使用系统字体兜底")
                except pygame.error as e2:
                    log_error(f"系统字体兜底失败: {e2}")
                    raise FontLoadError(details=str(e2))
    
    def render(self) -> None:
        """渲染完整的游戏画面"""
        # 背景
        self.screen.fill(COLORS['background'])
        
        # 绘制游戏区域和侧边栏
        self._draw_game_area()
        self._draw_sidebar()
        
        # 覆盖层（按优先级显示）
        if not self.state.started:
            self._draw_start_screen()
        elif self.state.game_over:
            self._draw_game_over()
        elif self.state.paused:
            self._draw_pause()
        
        pygame.display.flip()
    
    # ==================== 方块绘制 ====================
    
    def _draw_block(self, x: int, y: int, color: tuple, alpha: int = 255,
                   offset_x: int = 0, offset_y: int = 0) -> None:
        """
        绘制单个方块（带3D效果）
        
        Args:
            x: 网格X坐标
            y: 网格Y坐标
            color: 方块颜色
            alpha: 透明度 (0-255)
            offset_x: 像素X偏移
            offset_y: 像素Y偏移
        """
        px = offset_x + x * BLOCK_SIZE
        py = offset_y + y * BLOCK_SIZE
        
        if alpha < 255:
            # 幽灵方块（半透明）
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
    
    # ==================== 游戏区域 ====================
    
    def _draw_game_area(self) -> None:
        """绘制游戏区域"""
        # 游戏区域边框
        game_rect = pygame.Rect(self.game_offset_x - 3, self.game_offset_y - 3,
                               GAME_AREA_WIDTH + 6, GAME_AREA_HEIGHT + 6)
        pygame.draw.rect(self.screen, COLORS['border'], game_rect, border_radius=5)
        
        # 游戏区域背景
        game_inner = pygame.Rect(self.game_offset_x, self.game_offset_y,
                                GAME_AREA_WIDTH, GAME_AREA_HEIGHT)
        pygame.draw.rect(self.screen, (10, 10, 25), game_inner)
        
        # 绘制网格线
        self._draw_grid_lines()
        
        # 绘制已放置的方块
        self._draw_placed_blocks()
        
        # 绘制幽灵方块
        self._draw_ghost_piece()
        
        # 绘制当前方块
        self._draw_current_piece()
    
    def _draw_grid_lines(self) -> None:
        """绘制网格线"""
        for x in range(GRID_WIDTH + 1):
            pygame.draw.line(self.screen, COLORS['grid_line'],
                           (self.game_offset_x + x * BLOCK_SIZE, self.game_offset_y),
                           (self.game_offset_x + x * BLOCK_SIZE, self.game_offset_y + GAME_AREA_HEIGHT))
        for y in range(GRID_HEIGHT + 1):
            pygame.draw.line(self.screen, COLORS['grid_line'],
                           (self.game_offset_x, self.game_offset_y + y * BLOCK_SIZE),
                           (self.game_offset_x + GAME_AREA_WIDTH, self.game_offset_y + y * BLOCK_SIZE))
    
    def _draw_placed_blocks(self) -> None:
        """绘制已放置的方块"""
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                cell = self.state.get_grid_cell(x, y)
                if cell is not None:
                    self._draw_block(x, y, cell, 
                                   offset_x=self.game_offset_x, offset_y=self.game_offset_y)
    
    def _draw_ghost_piece(self) -> None:
        """绘制幽灵方块"""
        ghost_y = self.engine.get_ghost_position()
        for x, y in self.state.current_piece.get_blocks():
            ghost_block_y = y + (ghost_y - self.state.current_piece.y)
            if ghost_block_y >= 0:
                self._draw_block(x, ghost_block_y, self.state.current_piece.color, alpha=40,
                               offset_x=self.game_offset_x, offset_y=self.game_offset_y)
    
    def _draw_current_piece(self) -> None:
        """绘制当前方块"""
        for x, y in self.state.current_piece.get_blocks():
            if y >= 0:
                self._draw_block(x, y, self.state.current_piece.color,
                               offset_x=self.game_offset_x, offset_y=self.game_offset_y)
    
    # ==================== 侧边栏 ====================
    
    def _draw_sidebar(self) -> None:
        """绘制侧边栏"""
        # 侧边栏位置和尺寸
        sidebar_x = self.game_offset_x + GAME_AREA_WIDTH + PADDING
        sidebar_width = SIDEBAR_WIDTH
        sidebar_y = self.game_offset_y
        sidebar_height = GAME_AREA_HEIGHT
        
        # 侧边栏背景
        sidebar_rect = pygame.Rect(sidebar_x, sidebar_y, sidebar_width, sidebar_height)
        pygame.draw.rect(self.screen, COLORS['sidebar_bg'], sidebar_rect, border_radius=10)
        
        # 内边距和面板尺寸
        inner_padding = 10
        panel_width = sidebar_width - inner_padding * 2
        panel_x = sidebar_x + inner_padding
        panel_gap = 10
        
        # 各面板高度
        hold_panel_height = 120
        next_panel_height = 120
        stat_panel_height = 75
        controls_height = 150
        
        # 计算总高度并垂直居中
        total_content_height = (hold_panel_height + panel_gap +
                               next_panel_height + panel_gap + 
                               stat_panel_height * 3 + panel_gap * 2 + 
                               panel_gap + controls_height)
        start_y = sidebar_y + (sidebar_height - total_content_height) // 2
        
        # 暂存方块区域
        current_y = start_y
        self._draw_hold_piece_panel(panel_x, current_y, panel_width, hold_panel_height,
                                     sidebar_x, sidebar_width)
        current_y += hold_panel_height + panel_gap
        
        # 下一个方块区域
        self._draw_next_piece_panel(panel_x, current_y, panel_width, next_panel_height, 
                                    sidebar_x, sidebar_width)
        current_y += next_panel_height + panel_gap
        
        # 统计面板
        self._draw_stat_panel(panel_x, current_y, panel_width, stat_panel_height,
                             '分 数', self.state.score, COLORS['score_color'])
        current_y += stat_panel_height + panel_gap
        
        self._draw_stat_panel(panel_x, current_y, panel_width, stat_panel_height,
                             '等 级', self.state.level, COLORS['level_color'])
        current_y += stat_panel_height + panel_gap
        
        self._draw_stat_panel(panel_x, current_y, panel_width, stat_panel_height,
                             '消除行数', self.state.lines_cleared, COLORS['lines_color'])
        current_y += stat_panel_height + panel_gap
        
        # 控制说明
        self._draw_controls_panel(panel_x, current_y, panel_width, controls_height)
    
    def _draw_hold_piece_panel(self, x: int, y: int, width: int, height: int,
                                sidebar_x: int, sidebar_width: int) -> None:
        """绘制暂存方块面板"""
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], panel_rect, 2, border_radius=10)
        
        title = self.font_medium.render('暂存', True, COLORS['title'])
        title_rect = title.get_rect(centerx=sidebar_x + sidebar_width // 2, top=y + 8)
        self.screen.blit(title, title_rect)
        
        if self.state.hold_piece is None:
            placeholder = self.font_small.render('(空)', True, COLORS['dark_gray'])
            placeholder_rect = placeholder.get_rect(centerx=sidebar_x + sidebar_width // 2,
                                                    centery=y + height // 2 + 10)
            self.screen.blit(placeholder, placeholder_rect)
        else:
            preview_block_size = 20
            blocks = self.state.hold_piece.shape[0]
            
            min_x = min(b[0] for b in blocks)
            max_x = max(b[0] for b in blocks)
            min_y = min(b[1] for b in blocks)
            max_y = max(b[1] for b in blocks)
            
            block_width = (max_x - min_x + 1) * preview_block_size
            block_height = (max_y - min_y + 1) * preview_block_size
            
            preview_x = sidebar_x + (sidebar_width - block_width) // 2
            preview_y = y + 38 + (height - 45 - block_height) // 2
            
            alpha = 255 if self.state.can_hold else 120
            
            for dx, dy in blocks:
                px = preview_x + (dx - min_x) * preview_block_size
                py = preview_y + (dy - min_y) * preview_block_size
                
                if alpha < 255:
                    s = pygame.Surface((preview_block_size - 2, preview_block_size - 2),
                                       pygame.SRCALPHA)
                    s.fill((*self.state.hold_piece.color, alpha))
                    self.screen.blit(s, (px + 1, py + 1))
                    pygame.draw.rect(self.screen, (*self.state.hold_piece.color, alpha),
                                   (px + 1, py + 1, preview_block_size - 2, preview_block_size - 2), 1)
                else:
                    rect = pygame.Rect(px + 1, py + 1, preview_block_size - 2, preview_block_size - 2)
                    pygame.draw.rect(self.screen, self.state.hold_piece.color, rect, border_radius=3)
                    
                    lighter = tuple(min(255, c + 60) for c in self.state.hold_piece.color)
                    pygame.draw.line(self.screen, lighter, (px + 3, py + 3),
                                   (px + preview_block_size - 5, py + 3), 1)
    
    def _draw_next_piece_panel(self, x: int, y: int, width: int, height: int,
                                sidebar_x: int, sidebar_width: int) -> None:
        """绘制下一个方块面板"""
        # 面板背景
        panel_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], panel_rect, 2, border_radius=10)
        
        # 标题
        title = self.font_medium.render('下一个', True, COLORS['title'])
        title_rect = title.get_rect(centerx=sidebar_x + sidebar_width // 2, top=y + 8)
        self.screen.blit(title, title_rect)
        
        # 绘制预览方块
        preview_block_size = 20
        blocks = self.state.next_piece.shape[0]
        
        min_x = min(b[0] for b in blocks)
        max_x = max(b[0] for b in blocks)
        min_y = min(b[1] for b in blocks)
        max_y = max(b[1] for b in blocks)
        
        block_width = (max_x - min_x + 1) * preview_block_size
        block_height = (max_y - min_y + 1) * preview_block_size
        
        preview_x = sidebar_x + (sidebar_width - block_width) // 2
        preview_y = y + 38 + (height - 45 - block_height) // 2
        
        for dx, dy in blocks:
            px = preview_x + (dx - min_x) * preview_block_size
            py = preview_y + (dy - min_y) * preview_block_size
            rect = pygame.Rect(px + 1, py + 1, preview_block_size - 2, preview_block_size - 2)
            pygame.draw.rect(self.screen, self.state.next_piece.color, rect, border_radius=3)
            
            # 高光
            lighter = tuple(min(255, c + 60) for c in self.state.next_piece.color)
            pygame.draw.line(self.screen, lighter, (px + 3, py + 3), (px + preview_block_size - 5, py + 3), 1)
    
    def _draw_stat_panel(self, x: int, y: int, width: int, height: int,
                        title: str, value, value_color: tuple) -> None:
        """绘制统计面板"""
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
    
    def _draw_controls_panel(self, x: int, y: int, width: int, height: int) -> None:
        """绘制控制说明面板"""
        # 面板背景
        controls_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], controls_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['border'], controls_rect, 2, border_radius=10)
        
        # 标题
        title = self.font_medium.render('操作说明', True, COLORS['title'])
        title_rect = title.get_rect(centerx=x + width // 2, top=y + 8)
        self.screen.blit(title, title_rect)
        
        # 控制说明内容
        controls = [
            ('← →', '移动'),
            ('↑', '旋转'),
            ('↓', '加速'),
            ('空格', '落下'),
            ('C', '暂存'),
            ('P', '暂停'),
            ('R', '重开'),
        ]
        
        ctrl_y = y + 35
        for key, desc in controls:
            key_surface = self.font_small.render(key, True, COLORS['title'])
            self.screen.blit(key_surface, (x + 15, ctrl_y))
            desc_surface = self.font_small.render(desc, True, COLORS['gray'])
            self.screen.blit(desc_surface, (x + 65, ctrl_y))
            ctrl_y += 18
    
    # ==================== 覆盖层 ====================
    
    def _draw_overlay(self, alpha: int = 200) -> None:
        """绘制半透明覆盖层"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        self.screen.blit(overlay, (0, 0))
    
    def _draw_start_screen(self) -> None:
        """绘制开始界面"""
        self._draw_overlay(220)
        
        # 中央面板
        panel_width = 340
        panel_height = 280
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=20)
        pygame.draw.rect(self.screen, COLORS['title'], panel_rect, 3, border_radius=20)
        
        # 游戏标题
        title = self.font_title.render('俄罗斯方块', True, COLORS['title'])
        title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 50)
        self.screen.blit(title, title_rect)
        
        # 英文副标题
        subtitle = self.font_medium.render('TETRIS', True, COLORS['gray'])
        subtitle_rect = subtitle.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 90)
        self.screen.blit(subtitle, subtitle_rect)
        
        # 分隔线
        line_y = panel_y + 120
        pygame.draw.line(self.screen, COLORS['border'], 
                        (panel_x + 30, line_y), (panel_x + panel_width - 30, line_y), 2)
        
        # 开始提示
        start_text = self.font_large.render('按 空格键 开始游戏', True, COLORS['score_color'])
        start_rect = start_text.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 160)
        self.screen.blit(start_text, start_rect)
        
        # 或者提示
        or_text = self.font_small.render('或按 Enter 键', True, COLORS['gray'])
        or_rect = or_text.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 195)
        self.screen.blit(or_text, or_rect)
        
        # 控制说明
        controls_text = '← → 移动 | ↑ 旋转 | ↓ 加速 | P 暂停'
        ctrl = self.font_small.render(controls_text, True, COLORS['dark_gray'])
        ctrl_rect = ctrl.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 245)
        self.screen.blit(ctrl, ctrl_rect)
    
    def _draw_game_over(self) -> None:
        """绘制游戏结束画面"""
        self._draw_overlay(200)
        
        # 中央面板
        panel_width = 300
        panel_height = 200
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, (255, 80, 80), panel_rect, 3, border_radius=15)
        
        # 标题
        title = self.font_title.render('游戏结束', True, COLORS['red'])
        title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 45)
        self.screen.blit(title, title_rect)
        
        # 最终分数
        score_text = self.font_large.render(f'最终分数: {self.state.score}', True, COLORS['score_color'])
        score_rect = score_text.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 100)
        self.screen.blit(score_text, score_rect)
        
        # 提示
        hint = self.font_medium.render('按 R 重新开始', True, COLORS['gray'])
        hint_rect = hint.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 150)
        self.screen.blit(hint, hint_rect)
    
    def _draw_pause(self) -> None:
        """绘制暂停画面"""
        self._draw_overlay(200)
        
        # 中央面板
        panel_width = 280
        panel_height = 160
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, COLORS['panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, COLORS['border'], panel_rect, 3, border_radius=15)
        
        # 标题
        title = self.font_title.render('游戏暂停', True, COLORS['title'])
        title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 50)
        self.screen.blit(title, title_rect)
        
        # 副标题
        subtitle = self.font_medium.render('按 P 继续游戏', True, COLORS['gray'])
        subtitle_rect = subtitle.get_rect(centerx=WINDOW_WIDTH // 2, centery=panel_y + 100)
        self.screen.blit(subtitle, subtitle_rect)
