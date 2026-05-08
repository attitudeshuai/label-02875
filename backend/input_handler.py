"""
输入处理模块
负责处理用户输入事件
"""

import pygame
from game_state import GameState
from game_engine import GameEngine
from logger import log_info, log_debug


class InputHandler:
    """
    输入处理类
    
    负责处理所有用户输入事件：
    - 键盘输入
    - 窗口事件
    """
    
    def __init__(self, state: GameState, engine: GameEngine):
        """
        初始化输入处理器
        
        Args:
            state: 游戏状态管理器
            engine: 游戏引擎
        """
        self.state = state
        self.engine = engine
        log_debug("输入处理器初始化完成")
    
    def handle_events(self) -> bool:
        """
        处理所有待处理的事件
        
        Returns:
            bool: 是否继续运行游戏（False 表示退出）
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                log_info("收到窗口关闭事件")
                return False
            
            if event.type == pygame.KEYDOWN:
                if not self._handle_key_down(event.key):
                    return False
        
        return True
    
    def _handle_key_down(self, key: int) -> bool:
        """
        处理按键按下事件
        
        Args:
            key: 按键代码
            
        Returns:
            bool: 是否继续运行游戏
        """
        # ESC 退出游戏
        if key == pygame.K_ESCAPE:
            log_info("用户按下 ESC 退出游戏")
            return False
        
        # R 重新开始
        if key == pygame.K_r:
            log_info("用户重新开始游戏")
            self.state.reset()
            return True
        
        # 未开始状态：等待开始
        if not self.state.started:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.state.start()
            return True
        
        # 游戏结束状态：等待重开
        if self.state.game_over:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.state.reset()
                self.state.start()
            return True
        
        # 暂停/继续
        if key == pygame.K_p:
            self.state.toggle_pause()
            return True
        
        # 暂停状态下可以用空格继续
        if self.state.paused:
            if key == pygame.K_SPACE:
                self.state.unpause()
            return True
        
        # 游戏中的操作
        self._handle_game_input(key)
        return True
    
    def _handle_game_input(self, key: int) -> None:
        """
        处理游戏中的输入
        
        Args:
            key: 按键代码
        """
        if key == pygame.K_LEFT:
            if self.engine.move(-1, 0):
                log_debug("方块左移")
        
        elif key == pygame.K_RIGHT:
            if self.engine.move(1, 0):
                log_debug("方块右移")
        
        elif key == pygame.K_DOWN:
            if self.engine.soft_drop():
                self.state.add_score(1)
                log_debug("软降 +1分")
        
        elif key == pygame.K_UP:
            if self.engine.rotate():
                log_debug("方块旋转")
        
        elif key == pygame.K_SPACE:
            drop_distance = self.engine.hard_drop()
            points = drop_distance * 2
            self.state.add_score(points)
            log_debug(f"硬降 {drop_distance} 格, +{points}分")
        
        elif key == pygame.K_c:
            if self.engine.hold_piece():
                log_debug("暂存方块")
