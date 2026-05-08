"""
游戏状态管理模块
负责管理游戏的所有状态数据
"""

from typing import List, Tuple
from tetromino import Tetromino
from constants import (
    GRID_WIDTH, GRID_HEIGHT, INITIAL_FALL_SPEED, MIN_FALL_SPEED,
    SPEED_DECREASE_PER_LEVEL, LINES_PER_LEVEL, SCORE_TABLE
)
from logger import log_info, log_debug, log_warning


class GameState:
    """
    游戏状态管理类
    
    负责管理和维护游戏的所有状态数据，包括：
    - 游戏网格
    - 当前方块和下一个方块
    - 分数、等级、消除行数
    - 游戏运行状态（开始/暂停/结束）
    """
    
    def __init__(self):
        """初始化游戏状态"""
        self.reset()
        log_debug("游戏状态初始化完成")
    
    def reset(self) -> None:
        """重置所有游戏状态"""
        log_debug("重置游戏状态")
        
        # 游戏网格（None 表示空，颜色元组表示已放置的方块）
        self.grid = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        
        # 当前方块和下一个方块
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        
        # 暂存相关
        self.held_piece = None
        self.can_hold = True
        
        # 游戏统计
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        
        # 游戏运行状态
        self.game_over = False
        self.paused = False
        self.started = False
        
        # 下落计时
        self.fall_time = 0
        self.fall_speed = INITIAL_FALL_SPEED
        
        log_debug(f"初始方块: {self.current_piece.shape_name}, 下一个: {self.next_piece.shape_name}")
    
    def start(self) -> None:
        """开始游戏"""
        self.started = True
        self.paused = False
        log_info("游戏开始")
    
    def toggle_pause(self) -> None:
        """切换暂停状态"""
        if self.started and not self.game_over:
            self.paused = not self.paused
            if self.paused:
                log_info("游戏暂停")
            else:
                log_info("游戏继续")
    
    def unpause(self) -> None:
        """取消暂停"""
        self.paused = False
        log_debug("游戏取消暂停")
    
    def set_game_over(self) -> None:
        """设置游戏结束"""
        self.game_over = True
        log_info(f"游戏结束 - 最终分数: {self.score}, 等级: {self.level}, 消除行数: {self.lines_cleared}")
    
    def is_running(self) -> bool:
        """
        检查游戏是否正在运行（可以进行操作）
        
        Returns:
            bool: 游戏是否正在运行
        """
        return self.started and not self.game_over and not self.paused
    
    def add_score(self, points: int) -> None:
        """
        增加分数
        
        Args:
            points: 要增加的分数（必须为非负整数）
        """
        # 输入校验
        if not isinstance(points, int):
            log_warning(f"分数必须是整数，实际: {type(points).__name__}")
            return
        
        if points < 0:
            log_warning(f"分数不能为负数，实际: {points}")
            return
        
        self.score += points
    
    def add_lines(self, lines: int) -> None:
        """
        增加消除行数并更新等级和速度
        
        Args:
            lines: 消除的行数（必须为 0-4 之间的整数）
        """
        # 输入校验
        if not isinstance(lines, int):
            log_warning(f"消除行数必须是整数，实际: {type(lines).__name__}")
            return
        
        if lines <= 0:
            return
        
        # 单次最多消除 4 行
        if lines > 4:
            log_warning(f"消除行数超出范围 (最大 4)，实际: {lines}，将限制为 4")
            lines = 4
        
        old_level = self.level
        
        self.lines_cleared += lines
        
        # 计算分数
        points = SCORE_TABLE.get(lines, 0) * self.level
        self.score += points
        
        # 更新等级
        self.level = self.lines_cleared // LINES_PER_LEVEL + 1
        
        # 更新下落速度
        self.fall_speed = max(
            MIN_FALL_SPEED,
            INITIAL_FALL_SPEED - (self.level - 1) * SPEED_DECREASE_PER_LEVEL
        )
        
        # 记录消行日志
        log_info(f"消除 {lines} 行, 得分 +{points}, 总分: {self.score}, 总行数: {self.lines_cleared}")
        
        # 如果升级了，记录日志
        if self.level > old_level:
            log_info(f"等级提升: {old_level} -> {self.level}, 下落速度: {self.fall_speed}ms")
    
    def update_fall_time(self, dt: int) -> bool:
        """
        更新下落计时器
        
        Args:
            dt: 时间增量（毫秒，必须为非负整数）
            
        Returns:
            bool: 是否应该下落一格
        """
        # 输入校验
        if not isinstance(dt, int):
            log_warning(f"时间增量必须是整数，实际: {type(dt).__name__}")
            return False
        
        if dt < 0:
            log_warning(f"时间增量不能为负数，实际: {dt}")
            return False
        
        # 防止异常大的时间增量导致问题
        max_dt = 10000  # 最大 10 秒
        if dt > max_dt:
            log_warning(f"时间增量过大: {dt}ms，限制为 {max_dt}ms")
            dt = max_dt
        
        self.fall_time += dt
        if self.fall_time >= self.fall_speed:
            self.fall_time = 0
            return True
        return False
    
    def spawn_next_piece(self) -> None:
        """生成下一个方块"""
        self.current_piece = self.next_piece
        self.next_piece = Tetromino()
    
    def get_grid_cell(self, x: int, y: int):
        """
        获取网格单元格的值
        
        Args:
            x: X坐标
            y: Y坐标
            
        Returns:
            网格单元格的颜色或 None
        """
        if 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT:
            return self.grid[y][x]
        return None
    
    def set_grid_cell(self, x: int, y: int, color) -> bool:
        """
        设置网格单元格的值
        
        Args:
            x: X坐标
            y: Y坐标
            color: 颜色值（RGB 元组或 None）
            
        Returns:
            bool: 是否设置成功
        """
        # 坐标类型校验
        if not isinstance(x, int) or not isinstance(y, int):
            log_warning(f"坐标必须是整数，实际: x={type(x).__name__}, y={type(y).__name__}")
            return False
        
        # 边界校验
        if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
            log_debug(f"坐标超出网格范围: ({x}, {y})")
            return False
        
        # 颜色校验
        if color is not None:
            if not isinstance(color, (tuple, list)) or len(color) != 3:
                log_warning(f"颜色格式无效: {color}")
                return False
            if not all(isinstance(c, int) and 0 <= c <= 255 for c in color):
                log_warning(f"颜色分量无效: {color}")
                return False
        
        self.grid[y][x] = color
        return True
    
    def validate_state(self) -> Tuple[bool, List[str]]:
        """
        校验游戏状态的合法性
        
        Returns:
            Tuple[bool, List[str]]: (是否有效, 错误消息列表)
        """
        errors = []
        
        # 校验网格
        if not isinstance(self.grid, list):
            errors.append(f"网格类型错误: {type(self.grid).__name__}")
        elif len(self.grid) != GRID_HEIGHT:
            errors.append(f"网格高度错误: 期望 {GRID_HEIGHT}，实际 {len(self.grid)}")
        else:
            for y, row in enumerate(self.grid):
                if not isinstance(row, list):
                    errors.append(f"网格行 {y} 类型错误: {type(row).__name__}")
                elif len(row) != GRID_WIDTH:
                    errors.append(f"网格行 {y} 宽度错误: 期望 {GRID_WIDTH}，实际 {len(row)}")
        
        # 校验方块
        if self.current_piece is not None and not isinstance(self.current_piece, Tetromino):
            errors.append(f"当前方块类型错误: {type(self.current_piece).__name__}")
        
        if self.next_piece is not None and not isinstance(self.next_piece, Tetromino):
            errors.append(f"下一个方块类型错误: {type(self.next_piece).__name__}")
        
        if self.held_piece is not None and not isinstance(self.held_piece, Tetromino):
            errors.append(f"暂存方块类型错误: {type(self.held_piece).__name__}")
        
        if not isinstance(self.can_hold, bool):
            errors.append(f"can_hold 必须是布尔值: {type(self.can_hold).__name__}")
        
        # 校验数值
        if not isinstance(self.score, int) or self.score < 0:
            errors.append(f"分数无效: {self.score}")
        
        if not isinstance(self.level, int) or self.level < 1:
            errors.append(f"等级无效: {self.level}")
        
        if not isinstance(self.lines_cleared, int) or self.lines_cleared < 0:
            errors.append(f"消除行数无效: {self.lines_cleared}")
        
        # 校验状态一致性
        if not isinstance(self.game_over, bool):
            errors.append(f"game_over 必须是布尔值: {type(self.game_over).__name__}")
        
        if not isinstance(self.paused, bool):
            errors.append(f"paused 必须是布尔值: {type(self.paused).__name__}")
        
        if not isinstance(self.started, bool):
            errors.append(f"started 必须是布尔值: {type(self.started).__name__}")
        
        # 校验下落相关
        if not isinstance(self.fall_time, int) or self.fall_time < 0:
            errors.append(f"下落计时无效: {self.fall_time}")
        
        if not isinstance(self.fall_speed, int) or self.fall_speed < MIN_FALL_SPEED:
            errors.append(f"下落速度无效: {self.fall_speed}")
        
        is_valid = len(errors) == 0
        
        if not is_valid:
            log_warning(f"游戏状态校验失败: {errors}")
        
        return is_valid, errors
    
    def is_state_valid(self) -> bool:
        """
        快速检查游戏状态是否有效
        
        Returns:
            bool: 状态是否有效
        """
        is_valid, _ = self.validate_state()
        return is_valid
