"""
异常定义模块
定义游戏中使用的自定义异常类
"""


class TetrisError(Exception):
    """俄罗斯方块游戏基础异常类"""
    
    def __init__(self, message: str, details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message}: {self.details}"
        return self.message


class PygameInitError(TetrisError):
    """Pygame 初始化失败异常"""
    
    def __init__(self, details: str = None):
        super().__init__("Pygame 初始化失败", details)


class FontLoadError(TetrisError):
    """字体加载失败异常"""
    
    def __init__(self, font_path: str = None, details: str = None):
        self.font_path = font_path
        message = "字体加载失败"
        if font_path:
            message = f"字体加载失败: {font_path}"
        super().__init__(message, details)


class ResourceLoadError(TetrisError):
    """资源加载失败异常"""
    
    def __init__(self, resource_type: str, resource_name: str = None, details: str = None):
        self.resource_type = resource_type
        self.resource_name = resource_name
        message = f"{resource_type}加载失败"
        if resource_name:
            message = f"{resource_type}加载失败: {resource_name}"
        super().__init__(message, details)


class GameStateError(TetrisError):
    """游戏状态错误异常"""
    
    def __init__(self, details: str = None):
        super().__init__("游戏状态错误", details)


class InvalidInputError(TetrisError):
    """无效输入异常"""
    
    def __init__(self, param_name: str, value, expected: str = None):
        self.param_name = param_name
        self.value = value
        self.expected = expected
        message = f"无效输入参数 '{param_name}': {value}"
        if expected:
            message += f" (期望: {expected})"
        super().__init__(message)


class BoundaryError(TetrisError):
    """边界错误异常"""
    
    def __init__(self, param_name: str, value, min_val=None, max_val=None):
        self.param_name = param_name
        self.value = value
        self.min_val = min_val
        self.max_val = max_val
        
        if min_val is not None and max_val is not None:
            details = f"值 {value} 超出范围 [{min_val}, {max_val}]"
        elif min_val is not None:
            details = f"值 {value} 小于最小值 {min_val}"
        elif max_val is not None:
            details = f"值 {value} 大于最大值 {max_val}"
        else:
            details = f"值 {value} 超出有效范围"
        
        super().__init__(f"参数 '{param_name}' 边界错误", details)
