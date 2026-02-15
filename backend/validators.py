"""
输入校验模块
提供各类输入和状态的校验功能
"""

from typing import Any, Optional, Tuple, List
from constants import GRID_WIDTH, GRID_HEIGHT, SHAPES
from logger import log_warning, log_debug


class ValidationResult:
    """校验结果类"""
    
    def __init__(self, is_valid: bool, error_message: str = None):
        self.is_valid = is_valid
        self.error_message = error_message
    
    def __bool__(self) -> bool:
        return self.is_valid
    
    @staticmethod
    def success() -> 'ValidationResult':
        return ValidationResult(True)
    
    @staticmethod
    def failure(message: str) -> 'ValidationResult':
        return ValidationResult(False, message)


def validate_integer(value: Any, name: str, min_val: int = None, max_val: int = None) -> ValidationResult:
    """
    校验整数值
    
    Args:
        value: 要校验的值
        name: 参数名称（用于错误消息）
        min_val: 最小值（可选）
        max_val: 最大值（可选）
        
    Returns:
        ValidationResult: 校验结果
    """
    if not isinstance(value, int):
        return ValidationResult.failure(f"{name} 必须是整数，实际类型: {type(value).__name__}")
    
    if min_val is not None and value < min_val:
        return ValidationResult.failure(f"{name} 不能小于 {min_val}，实际值: {value}")
    
    if max_val is not None and value > max_val:
        return ValidationResult.failure(f"{name} 不能大于 {max_val}，实际值: {value}")
    
    return ValidationResult.success()


def validate_non_negative(value: Any, name: str) -> ValidationResult:
    """
    校验非负整数
    
    Args:
        value: 要校验的值
        name: 参数名称
        
    Returns:
        ValidationResult: 校验结果
    """
    return validate_integer(value, name, min_val=0)


def validate_positive(value: Any, name: str) -> ValidationResult:
    """
    校验正整数
    
    Args:
        value: 要校验的值
        name: 参数名称
        
    Returns:
        ValidationResult: 校验结果
    """
    return validate_integer(value, name, min_val=1)


def validate_grid_coordinates(x: int, y: int) -> ValidationResult:
    """
    校验网格坐标是否在有效范围内
    
    Args:
        x: X 坐标
        y: Y 坐标
        
    Returns:
        ValidationResult: 校验结果
    """
    if not isinstance(x, int) or not isinstance(y, int):
        return ValidationResult.failure(f"坐标必须是整数，实际: x={type(x).__name__}, y={type(y).__name__}")
    
    if x < 0 or x >= GRID_WIDTH:
        return ValidationResult.failure(f"X 坐标超出范围 [0, {GRID_WIDTH-1}]，实际值: {x}")
    
    if y < 0 or y >= GRID_HEIGHT:
        return ValidationResult.failure(f"Y 坐标超出范围 [0, {GRID_HEIGHT-1}]，实际值: {y}")
    
    return ValidationResult.success()


def validate_shape_name(shape_name: str) -> ValidationResult:
    """
    校验方块形状名称是否有效
    
    Args:
        shape_name: 形状名称
        
    Returns:
        ValidationResult: 校验结果
    """
    if shape_name is None:
        return ValidationResult.success()  # None 表示随机选择，是有效的
    
    if not isinstance(shape_name, str):
        return ValidationResult.failure(f"形状名称必须是字符串，实际类型: {type(shape_name).__name__}")
    
    valid_shapes = list(SHAPES.keys())
    if shape_name not in valid_shapes:
        return ValidationResult.failure(f"无效的形状名称: {shape_name}，有效值: {valid_shapes}")
    
    return ValidationResult.success()


def validate_rotation(rotation: int) -> ValidationResult:
    """
    校验旋转状态是否有效
    
    Args:
        rotation: 旋转状态 (0-3)
        
    Returns:
        ValidationResult: 校验结果
    """
    return validate_integer(rotation, "旋转状态", min_val=0, max_val=3)


def validate_color(color: Any) -> ValidationResult:
    """
    校验颜色值是否有效
    
    Args:
        color: 颜色值（RGB 元组或 None）
        
    Returns:
        ValidationResult: 校验结果
    """
    if color is None:
        return ValidationResult.success()
    
    if not isinstance(color, (tuple, list)):
        return ValidationResult.failure(f"颜色必须是元组或列表，实际类型: {type(color).__name__}")
    
    if len(color) != 3:
        return ValidationResult.failure(f"颜色必须包含 3 个分量 (RGB)，实际: {len(color)}")
    
    for i, component in enumerate(color):
        if not isinstance(component, int):
            return ValidationResult.failure(f"颜色分量必须是整数，分量 {i}: {type(component).__name__}")
        if component < 0 or component > 255:
            return ValidationResult.failure(f"颜色分量必须在 [0, 255] 范围内，分量 {i}: {component}")
    
    return ValidationResult.success()


def validate_move_direction(dx: int, dy: int) -> ValidationResult:
    """
    校验移动方向是否有效
    
    Args:
        dx: X 方向移动量
        dy: Y 方向移动量
        
    Returns:
        ValidationResult: 校验结果
    """
    if not isinstance(dx, int) or not isinstance(dy, int):
        return ValidationResult.failure(f"移动量必须是整数，实际: dx={type(dx).__name__}, dy={type(dy).__name__}")
    
    # 限制单次移动距离，防止异常输入
    max_move = 10
    if abs(dx) > max_move or abs(dy) > max_move:
        return ValidationResult.failure(f"移动距离过大: dx={dx}, dy={dy}，最大允许: {max_move}")
    
    return ValidationResult.success()


def validate_time_delta(dt: int) -> ValidationResult:
    """
    校验时间增量是否有效
    
    Args:
        dt: 时间增量（毫秒）
        
    Returns:
        ValidationResult: 校验结果
    """
    if not isinstance(dt, int):
        return ValidationResult.failure(f"时间增量必须是整数，实际类型: {type(dt).__name__}")
    
    if dt < 0:
        return ValidationResult.failure(f"时间增量不能为负数，实际值: {dt}")
    
    # 防止异常大的时间增量（超过 10 秒可能是错误）
    max_dt = 10000
    if dt > max_dt:
        log_warning(f"时间增量异常大: {dt}ms，将被限制为 {max_dt}ms")
        return ValidationResult.failure(f"时间增量过大: {dt}，最大允许: {max_dt}ms")
    
    return ValidationResult.success()


def validate_score(score: int) -> ValidationResult:
    """
    校验分数是否有效
    
    Args:
        score: 分数值
        
    Returns:
        ValidationResult: 校验结果
    """
    return validate_non_negative(score, "分数")


def validate_level(level: int) -> ValidationResult:
    """
    校验等级是否有效
    
    Args:
        level: 等级值
        
    Returns:
        ValidationResult: 校验结果
    """
    return validate_positive(level, "等级")


def validate_lines(lines: int) -> ValidationResult:
    """
    校验消除行数是否有效
    
    Args:
        lines: 消除的行数
        
    Returns:
        ValidationResult: 校验结果
    """
    result = validate_non_negative(lines, "消除行数")
    if not result:
        return result
    
    # 单次最多消除 4 行
    if lines > 4:
        return ValidationResult.failure(f"单次消除行数不能超过 4，实际值: {lines}")
    
    return ValidationResult.success()


def validate_grid(grid: List[List]) -> ValidationResult:
    """
    校验游戏网格是否有效
    
    Args:
        grid: 游戏网格
        
    Returns:
        ValidationResult: 校验结果
    """
    if not isinstance(grid, list):
        return ValidationResult.failure(f"网格必须是列表，实际类型: {type(grid).__name__}")
    
    if len(grid) != GRID_HEIGHT:
        return ValidationResult.failure(f"网格高度错误: 期望 {GRID_HEIGHT}，实际 {len(grid)}")
    
    for y, row in enumerate(grid):
        if not isinstance(row, list):
            return ValidationResult.failure(f"网格行 {y} 必须是列表，实际类型: {type(row).__name__}")
        
        if len(row) != GRID_WIDTH:
            return ValidationResult.failure(f"网格行 {y} 宽度错误: 期望 {GRID_WIDTH}，实际 {len(row)}")
        
        for x, cell in enumerate(row):
            if cell is not None:
                color_result = validate_color(cell)
                if not color_result:
                    return ValidationResult.failure(f"网格单元格 ({x}, {y}) 颜色无效: {color_result.error_message}")
    
    return ValidationResult.success()


def safe_validate(validator_func, *args, log_errors: bool = True, **kwargs) -> bool:
    """
    安全执行校验，捕获异常
    
    Args:
        validator_func: 校验函数
        *args: 传递给校验函数的参数
        log_errors: 是否记录错误日志
        **kwargs: 传递给校验函数的关键字参数
        
    Returns:
        bool: 校验是否通过
    """
    try:
        result = validator_func(*args, **kwargs)
        if not result and log_errors:
            log_warning(f"校验失败: {result.error_message}")
        return result.is_valid
    except Exception as e:
        if log_errors:
            log_warning(f"校验过程发生异常: {e}")
        return False
