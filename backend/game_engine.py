"""
游戏引擎模块
负责游戏核心逻辑，包括碰撞检测、方块移动、消行等
"""

from constants import GRID_WIDTH, GRID_HEIGHT
from tetromino import Tetromino
from game_state import GameState
from logger import log_info, log_debug, log_warning


class GameEngine:
    """
    游戏引擎类
    
    负责处理游戏的核心逻辑：
    - 碰撞检测
    - 方块移动和旋转
    - 方块锁定
    - 消行判断
    - 游戏结束判断
    """
    
    def __init__(self, state: GameState):
        """
        初始化游戏引擎
        
        Args:
            state: 游戏状态管理器
            
        Raises:
            TypeError: 如果 state 不是 GameState 实例
        """
        # 输入校验
        if state is None:
            raise TypeError("游戏状态管理器不能为 None")
        if not isinstance(state, GameState):
            raise TypeError(f"state 必须是 GameState 实例，实际: {type(state).__name__}")
        
        self.state = state
        log_debug("游戏引擎初始化完成")
    
    def valid_position(self, piece: Tetromino, offset_x: int = 0, offset_y: int = 0) -> bool:
        """
        检查方块位置是否有效
        
        Args:
            piece: 要检查的方块
            offset_x: X方向偏移
            offset_y: Y方向偏移
            
        Returns:
            bool: 位置是否有效
        """
        # 输入校验
        if piece is None:
            log_warning("检查位置时方块为 None")
            return False
        
        if not isinstance(piece, Tetromino):
            log_warning(f"piece 必须是 Tetromino 实例，实际: {type(piece).__name__}")
            return False
        
        if not isinstance(offset_x, int) or not isinstance(offset_y, int):
            log_warning(f"偏移量必须是整数，实际: offset_x={type(offset_x).__name__}, offset_y={type(offset_y).__name__}")
            return False
        
        # 限制偏移量范围，防止异常输入
        max_offset = GRID_WIDTH + GRID_HEIGHT
        if abs(offset_x) > max_offset or abs(offset_y) > max_offset:
            log_warning(f"偏移量过大: offset_x={offset_x}, offset_y={offset_y}")
            return False
        
        for x, y in piece.get_blocks():
            new_x = x + offset_x
            new_y = y + offset_y
            
            # 检查左右边界
            if new_x < 0 or new_x >= GRID_WIDTH:
                return False
            
            # 检查底部边界
            if new_y >= GRID_HEIGHT:
                return False
            
            # 检查与已放置方块的碰撞
            if new_y >= 0 and self.state.grid[new_y][new_x] is not None:
                return False
        
        return True
    
    def move(self, dx: int, dy: int) -> bool:
        """
        移动当前方块
        
        Args:
            dx: X方向移动量（整数）
            dy: Y方向移动量（整数）
            
        Returns:
            bool: 是否成功移动
        """
        # 输入校验
        if not isinstance(dx, int) or not isinstance(dy, int):
            log_warning(f"移动量必须是整数，实际: dx={type(dx).__name__}, dy={type(dy).__name__}")
            return False
        
        # 限制单次移动距离
        max_move = 10
        if abs(dx) > max_move or abs(dy) > max_move:
            log_warning(f"移动距离过大: dx={dx}, dy={dy}")
            return False
        
        # 检查当前方块是否有效
        if self.state.current_piece is None:
            log_warning("当前方块为 None，无法移动")
            return False
        
        if self.valid_position(self.state.current_piece, dx, dy):
            self.state.current_piece.x += dx
            self.state.current_piece.y += dy
            return True
        return False
    
    def rotate(self) -> bool:
        """
        旋转当前方块（带墙踢检测）
        
        Returns:
            bool: 是否成功旋转
        """
        self.state.current_piece.rotate()
        
        # 检查旋转后的位置是否有效
        if self.valid_position(self.state.current_piece):
            return True
        
        # 尝试墙踢（wall kick）
        for offset in [1, -1, 2, -2]:
            if self.valid_position(self.state.current_piece, offset, 0):
                self.state.current_piece.x += offset
                return True
        
        # 无法放置，撤销旋转
        self.state.current_piece.rotate_back()
        return False
    
    def hold(self) -> bool:
        """
        暂存当前方块（按 C 键）
        
        Returns:
            bool: 是否成功暂存
        """
        if not self.state.can_hold:
            log_debug("暂存失败：本次方块已暂存过")
            return False
        
        if self.state.current_piece is None:
            log_warning("暂存失败：当前方块为 None")
            return False
        
        log_debug(f"暂存方块: 类型={self.state.current_piece.shape_name}")
        
        current_shape_name = self.state.current_piece.shape_name
        
        if self.state.hold_piece is None:
            self.state.hold_piece = Tetromino(current_shape_name)
            self.state.spawn_next_piece()
        else:
            held_shape_name = self.state.hold_piece.shape_name
            self.state.hold_piece = Tetromino(current_shape_name)
            self.state.current_piece = Tetromino(held_shape_name)
        
        self.state.can_hold = False
        self.state.fall_time = 0
        
        log_debug(f"暂存槽方块: {self.state.hold_piece.shape_name if self.state.hold_piece else '空'}")
        log_debug(f"当前方块: {self.state.current_piece.shape_name}")
        
        return True
    
    def hard_drop(self) -> int:
        """
        直接落到底部
        
        Returns:
            int: 下落的格数
        """
        drop_distance = 0
        while self.move(0, 1):
            drop_distance += 1
        self.lock_piece()
        return drop_distance
    
    def soft_drop(self) -> bool:
        """
        软降（加速下落一格）
        
        Returns:
            bool: 是否成功下落
        """
        return self.move(0, 1)
    
    def lock_piece(self) -> None:
        """将当前方块锁定到网格"""
        piece = self.state.current_piece
        log_debug(f"锁定方块: 类型={piece.shape_name}, 位置=({piece.x}, {piece.y})")
        
        # 将方块添加到网格
        for x, y in piece.get_blocks():
            if y >= 0:
                self.state.set_grid_cell(x, y, piece.color)
        
        # 清除完整的行
        lines = self._clear_lines()
        self.state.add_lines(lines)
        
        # 生成新方块
        self.state.spawn_next_piece()
        self.state.can_hold = True
        log_debug(f"生成新方块: 类型={self.state.current_piece.shape_name}")
        
        # 检查游戏结束
        if not self.valid_position(self.state.current_piece):
            log_info("新方块无法放置，游戏结束")
            self.state.set_game_over()
    
    def _clear_lines(self) -> int:
        """
        清除完整的行
        
        Returns:
            int: 清除的行数
        
        Note:
            清除行数会记录在日志中
        """
        lines_to_clear = []
        
        for y in range(GRID_HEIGHT):
            if all(self.state.grid[y][x] is not None for x in range(GRID_WIDTH)):
                lines_to_clear.append(y)
        
        for y in lines_to_clear:
            del self.state.grid[y]
            self.state.grid.insert(0, [None for _ in range(GRID_WIDTH)])
        
        cleared_count = len(lines_to_clear)
        if cleared_count > 0:
            log_debug(f"消除 {cleared_count} 行")
        
        return cleared_count
    
    def get_ghost_position(self) -> int:
        """
        获取幽灵方块的Y位置（预览落点）
        
        Returns:
            int: 幽灵方块的Y坐标
        """
        ghost_y = self.state.current_piece.y
        while self.valid_position(self.state.current_piece, 0, ghost_y - self.state.current_piece.y + 1):
            ghost_y += 1
        return ghost_y
    
    def update(self, dt: int) -> None:
        """
        更新游戏逻辑
        
        Args:
            dt: 时间增量（毫秒，必须为非负整数）
        """
        # 输入校验（基础检查，详细校验在 update_fall_time 中）
        if not isinstance(dt, int) or dt < 0:
            return
        
        if not self.state.is_running():
            return
        
        # 检查是否需要自动下落
        if self.state.update_fall_time(dt):
            if not self.move(0, 1):
                self.lock_piece()
