"""
游戏主控制器模块
负责组合各个模块并运行游戏主循环
"""

import pygame
import sys
from constants import WINDOW_WIDTH, WINDOW_HEIGHT
from game_state import GameState
from game_engine import GameEngine
from input_handler import InputHandler
from renderer import Renderer
from logger import log_info, log_warning, log_error
from exceptions import PygameInitError, TetrisError


class TetrisGame:
    """
    俄罗斯方块游戏主控制器
    
    负责：
    - 初始化 Pygame 和游戏窗口
    - 组合各个功能模块
    - 运行游戏主循环
    - 处理全局异常
    """
    
    def __init__(self):
        """
        初始化游戏
        
        Raises:
            PygameInitError: Pygame 初始化失败时抛出
        """
        log_info("=" * 50)
        log_info("俄罗斯方块游戏启动中...")
        log_info("=" * 50)
        
        # 初始化 Pygame
        self._init_pygame()
        
        # 创建游戏窗口
        self._create_window()
        
        # 初始化各功能模块
        self._init_modules()
        
        log_info("游戏初始化完成，准备就绪")
    
    def _init_pygame(self) -> None:
        """
        初始化 Pygame
        
        Raises:
            PygameInitError: 初始化失败时抛出
        """
        log_info("正在初始化 Pygame...")
        
        try:
            result = pygame.init()
            success_count, fail_count = result
            
            if fail_count > 0:
                log_warning(f"Pygame 部分模块初始化失败: 成功 {success_count}, 失败 {fail_count}")
            else:
                log_info(f"Pygame 初始化成功: {success_count} 个模块")
            
            # 检查关键模块是否初始化成功
            if not pygame.display.get_init():
                raise PygameInitError("显示模块初始化失败")
            
            if not pygame.font.get_init():
                log_warning("字体模块未初始化，尝试手动初始化...")
                pygame.font.init()
                if not pygame.font.get_init():
                    raise PygameInitError("字体模块初始化失败")
                log_info("字体模块手动初始化成功")
                
        except pygame.error as e:
            log_error(f"Pygame 初始化错误: {e}")
            raise PygameInitError(details=str(e))
    
    def _create_window(self) -> None:
        """
        创建游戏窗口
        
        Raises:
            PygameInitError: 窗口创建失败时抛出
        """
        log_info(f"正在创建游戏窗口 ({WINDOW_WIDTH}x{WINDOW_HEIGHT})...")
        
        try:
            self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
            pygame.display.set_caption('俄罗斯方块 - Tetris')
            self.clock = pygame.time.Clock()
            log_info("游戏窗口创建成功")
        except pygame.error as e:
            log_error(f"游戏窗口创建失败: {e}")
            raise PygameInitError(details=f"窗口创建失败: {e}")
    
    def _init_modules(self) -> None:
        """
        初始化各功能模块
        
        Raises:
            TetrisError: 模块初始化失败时抛出
        """
        log_info("正在初始化游戏模块...")
        
        try:
            self.state = GameState()
            log_info("游戏状态管理器初始化完成")
            
            self.engine = GameEngine(self.state)
            log_info("游戏引擎初始化完成")
            
            self.input_handler = InputHandler(self.state, self.engine)
            log_info("输入处理器初始化完成")
            
            self.renderer = Renderer(self.screen, self.state, self.engine)
            # renderer 的日志在其内部记录
            
        except TetrisError:
            # 重新抛出自定义异常
            raise
        except Exception as e:
            log_error(f"模块初始化失败: {e}", exc_info=True)
            raise TetrisError("游戏模块初始化失败", details=str(e))
    
    def run(self) -> None:
        """
        运行游戏主循环
        
        处理游戏循环中的所有异常，确保程序能够优雅退出。
        """
        log_info("游戏主循环开始")
        running = True
        
        try:
            while running:
                # 控制帧率，获取时间增量
                dt = self.clock.tick(60)
                
                # 处理输入事件
                running = self.input_handler.handle_events()
                
                # 更新游戏逻辑
                self.engine.update(dt)
                
                # 渲染画面
                self.renderer.render()
                
        except KeyboardInterrupt:
            log_info("收到中断信号，正在退出...")
        except pygame.error as e:
            log_error(f"Pygame 运行时错误: {e}", exc_info=True)
        except Exception as e:
            log_error(f"游戏运行时发生未知错误: {e}", exc_info=True)
        finally:
            self._cleanup()
    
    def _cleanup(self) -> None:
        """清理资源并退出"""
        log_info("正在清理游戏资源...")
        
        try:
            pygame.quit()
            log_info("Pygame 已关闭")
        except Exception as e:
            log_error(f"清理资源时发生错误: {e}")
        
        log_info("游戏已退出")
        log_info("=" * 50)
