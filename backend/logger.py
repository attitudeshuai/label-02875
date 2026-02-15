"""
日志模块
提供统一的日志记录功能，支持控制台和文件输出
"""

import logging
import sys
import os
from datetime import datetime
from typing import Optional


# 日志配置常量
LOG_FORMAT = '[%(asctime)s] [%(levelname)s] [%(module)s:%(lineno)d] %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'
LOG_FILE_NAME = 'tetris.log'
DEFAULT_LOG_LEVEL = logging.INFO


def get_log_file_path() -> str:
    """
    获取日志文件路径
    
    日志文件存放在程序运行目录下
    
    Returns:
        str: 日志文件的完整路径
    """
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, LOG_FILE_NAME)


def setup_logger(
    name: str = 'tetris',
    level: int = DEFAULT_LOG_LEVEL,
    enable_file_logging: bool = True
) -> logging.Logger:
    """
    设置并返回日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        enable_file_logging: 是否启用文件日志
        
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # 日志格式
    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器（可选）
    if enable_file_logging:
        try:
            log_file_path = get_log_file_path()
            file_handler = logging.FileHandler(
                log_file_path,
                mode='a',
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)  # 文件记录更详细的日志
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (IOError, OSError) as e:
            # 文件日志创建失败不应影响程序运行
            logger.warning(f"无法创建日志文件: {e}")
    
    return logger


# 创建全局日志记录器
logger = setup_logger()


def log_info(message: str) -> None:
    """
    记录信息级别日志
    
    用于记录正常的程序运行信息，如：
    - 程序启动/退出
    - 游戏开始/暂停/结束
    - 重要状态变更
    
    Args:
        message: 日志消息
    """
    logger.info(message)


def log_warning(message: str) -> None:
    """
    记录警告级别日志
    
    用于记录潜在问题，如：
    - 资源加载使用了备选方案
    - 配置项缺失使用默认值
    - 非致命性错误
    
    Args:
        message: 日志消息
    """
    logger.warning(message)


def log_error(message: str, exc_info: bool = False) -> None:
    """
    记录错误级别日志
    
    用于记录错误和异常，如：
    - 初始化失败
    - 资源加载失败
    - 运行时异常
    
    Args:
        message: 错误消息
        exc_info: 是否包含异常堆栈信息（建议在 except 块中设为 True）
    """
    logger.error(message, exc_info=exc_info)


def log_debug(message: str) -> None:
    """
    记录调试级别日志
    
    用于记录详细的调试信息，如：
    - 方块移动/旋转
    - 碰撞检测结果
    - 消行操作
    - 分数计算
    
    Args:
        message: 日志消息
    """
    logger.debug(message)


def set_log_level(level: int) -> None:
    """
    动态设置日志级别
    
    Args:
        level: logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR
    """
    logger.setLevel(level)
    for handler in logger.handlers:
        if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
            handler.setLevel(level)
    log_info(f"日志级别已设置为: {logging.getLevelName(level)}")


def enable_debug_mode() -> None:
    """启用调试模式（显示 DEBUG 级别日志）"""
    set_log_level(logging.DEBUG)


def disable_debug_mode() -> None:
    """禁用调试模式（仅显示 INFO 及以上级别日志）"""
    set_log_level(logging.INFO)
