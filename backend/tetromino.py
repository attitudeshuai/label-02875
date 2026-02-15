"""
方块类模块
定义俄罗斯方块的 Tetromino 类
"""

import random
from constants import SHAPES, SHAPE_COLORS, COLORS, GRID_WIDTH
from logger import log_warning


class Tetromino:
    """
    俄罗斯方块类
    
    表示游戏中的一个方块，包含形状、颜色、位置和旋转状态。
    支持7种标准方块类型：I、O、T、S、Z、J、L
    """
    
    # 有效的方块类型
    VALID_SHAPES = frozenset(SHAPES.keys())
    
    def __init__(self, shape_name: str = None):
        """
        初始化方块
        
        Args:
            shape_name: 方块类型名称（I/O/T/S/Z/J/L），为 None 时随机选择
            
        Raises:
            ValueError: 如果提供了无效的形状名称
        """
        # 输入校验
        if shape_name is not None:
            if not isinstance(shape_name, str):
                log_warning(f"shape_name 类型错误: {type(shape_name).__name__}，使用随机形状")
                shape_name = None
            elif shape_name not in self.VALID_SHAPES:
                log_warning(f"无效的形状名称: {shape_name}，使用随机形状")
                shape_name = None
        
        if shape_name is None:
            shape_name = random.choice(list(SHAPES.keys()))
        
        self.shape_name = shape_name
        self.shape = SHAPES[shape_name]
        self.color = COLORS[SHAPE_COLORS[shape_name]]
        self._rotation = 0  # 旋转状态 (0-3)
        self._x = GRID_WIDTH // 2 - 2  # 初始X位置（居中）
        self._y = 0  # 初始Y位置（顶部）
    
    @property
    def rotation(self) -> int:
        """获取旋转状态"""
        return self._rotation
    
    @rotation.setter
    def rotation(self, value: int) -> None:
        """设置旋转状态，自动规范化到 0-3 范围"""
        if not isinstance(value, int):
            log_warning(f"旋转状态必须是整数，实际: {type(value).__name__}")
            return
        # 自动规范化到 0-3 范围
        self._rotation = value % 4
    
    @property
    def x(self) -> int:
        """获取 X 坐标"""
        return self._x
    
    @x.setter
    def x(self, value: int) -> None:
        """设置 X 坐标"""
        if not isinstance(value, int):
            log_warning(f"X 坐标必须是整数，实际: {type(value).__name__}")
            return
        self._x = value
    
    @property
    def y(self) -> int:
        """获取 Y 坐标"""
        return self._y
    
    @y.setter
    def y(self, value: int) -> None:
        """设置 Y 坐标"""
        if not isinstance(value, int):
            log_warning(f"Y 坐标必须是整数，实际: {type(value).__name__}")
            return
        self._y = value
    
    def get_blocks(self) -> list:
        """
        获取当前方块的所有格子位置
        
        Returns:
            list: 包含所有格子坐标的列表，每个元素为 (x, y) 元组
        """
        return [(self.x + dx, self.y + dy) 
                for dx, dy in self.shape[self.rotation]]
    
    def rotate(self) -> None:
        """顺时针旋转方块90度"""
        self._rotation = (self._rotation + 1) % 4
    
    def rotate_back(self) -> None:
        """逆时针旋转方块90度（用于撤销旋转）"""
        self._rotation = (self._rotation - 1) % 4
    
    def clone(self) -> 'Tetromino':
        """
        创建方块的副本
        
        Returns:
            Tetromino: 当前方块的深拷贝
        """
        new_piece = Tetromino(self.shape_name)
        new_piece._rotation = self._rotation
        new_piece._x = self._x
        new_piece._y = self._y
        return new_piece
    
    def is_valid(self) -> bool:
        """
        检查方块状态是否有效
        
        Returns:
            bool: 方块状态是否有效
        """
        return (
            self.shape_name in self.VALID_SHAPES and
            isinstance(self._rotation, int) and
            0 <= self._rotation <= 3 and
            isinstance(self._x, int) and
            isinstance(self._y, int)
        )
