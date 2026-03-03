"""
俄罗斯方块游戏 - 程序入口

使用 Pygame 实现的经典俄罗斯方块游戏

控制方式：
- 左箭头：左移
- 右箭头：右移
- 上箭头：旋转
- 下箭头：加速下落
- 空格键：直接落到底部
- P：暂停/继续
- R：重新开始
- ESC：退出游戏

命令行参数：
- --debug: 启用调试模式，显示详细日志
- --help: 显示帮助信息
"""

import sys
import argparse
from logger import log_info, log_error, enable_debug_mode
from exceptions import TetrisError, PygameInitError, FontLoadError


def parse_arguments() -> argparse.Namespace:
    """
    解析命令行参数
    
    Returns:
        argparse.Namespace: 解析后的参数
    """
    parser = argparse.ArgumentParser(
        description='俄罗斯方块游戏 - 使用 Pygame 实现的经典俄罗斯方块',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
控制方式:
  ← →      左右移动
  ↑        旋转方块
  ↓        加速下落
  空格     直接落到底部
  P        暂停/继续
  R        重新开始
  ESC      退出游戏
        '''
    )
    
    parser.add_argument(
        '--debug', '-d',
        action='store_true',
        help='启用调试模式，显示详细日志信息'
    )
    
    parser.add_argument(
        '--version', '-v',
        action='version',
        version='俄罗斯方块 v1.0.0'
    )
    
    return parser.parse_args()


def main() -> int:
    """
    游戏主入口函数
    
    Returns:
        int: 退出码（0 表示正常退出，1 表示异常退出）
    """
    # 解析命令行参数
    args = parse_arguments()
    
    # 如果启用调试模式，设置日志级别
    if args.debug:
        enable_debug_mode()
        log_info("调试模式已启用")
    
    try:
        # 延迟导入，确保日志先初始化
        from game import TetrisGame
        
        game = TetrisGame()
        game.run()
        return 0
        
    except PygameInitError as e:
        log_error(f"游戏初始化失败: {e}")
        print(f"\n错误: {e}")
        print("请确保您的系统支持图形界面，并且已正确安装 Pygame。")
        print("尝试运行: pip install pygame --upgrade")
        return 1
        
    except FontLoadError as e:
        log_error(f"字体加载失败: {e}")
        print(f"\n错误: {e}")
        print("字体加载失败且无法使用兜底字体，无法启动游戏。")
        # 渲染器已有多级兜底（默认字体 + 系统字体），此处仅在极端环境下触发
        return 1
        
    except TetrisError as e:
        log_error(f"游戏错误: {e}")
        print(f"\n游戏错误: {e}")
        return 1
        
    except ImportError as e:
        log_error(f"依赖导入失败: {e}")
        print(f"\n错误: 缺少必要的依赖库")
        print(f"详情: {e}")
        print("\n请运行以下命令安装依赖:")
        print("  pip install -r requirements.txt")
        return 1
        
    except KeyboardInterrupt:
        log_info("用户中断程序")
        print("\n游戏已退出")
        return 0
        
    except Exception as e:
        log_error(f"未知错误: {e}", exc_info=True)
        print(f"\n发生未知错误: {e}")
        print("请查看日志文件 (tetris.log) 获取详细信息。")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
