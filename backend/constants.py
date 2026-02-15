"""
常量定义模块
包含游戏中使用的所有常量配置
"""

# 游戏常量
BLOCK_SIZE = 30  # 每个方块的大小（像素）
GRID_WIDTH = 10  # 游戏区域宽度（方块数）
GRID_HEIGHT = 20  # 游戏区域高度（方块数）
SIDEBAR_WIDTH = 200  # 侧边栏宽度
PADDING = 20  # 统一内边距

# 窗口尺寸计算
GAME_AREA_WIDTH = GRID_WIDTH * BLOCK_SIZE
GAME_AREA_HEIGHT = GRID_HEIGHT * BLOCK_SIZE
# 左边距 + 游戏区 + 中间距 + 侧边栏 + 右边距
WINDOW_WIDTH = PADDING + GAME_AREA_WIDTH + PADDING + SIDEBAR_WIDTH + PADDING
WINDOW_HEIGHT = PADDING + GAME_AREA_HEIGHT + PADDING

# 颜色定义 - 使用现代化配色
COLORS = {
    # 背景和UI颜色
    'background': (15, 15, 35),      # 深蓝黑背景
    'sidebar_bg': (25, 25, 50),      # 侧边栏背景
    'panel_bg': (35, 35, 65),        # 面板背景
    'border': (60, 60, 100),         # 边框颜色
    'grid_line': (30, 30, 55),       # 网格线颜色
    
    # 文字颜色
    'white': (255, 255, 255),
    'gray': (150, 150, 170),
    'dark_gray': (80, 80, 100),
    'title': (100, 200, 255),        # 标题颜色
    'score_color': (255, 215, 0),    # 金色分数
    'level_color': (0, 255, 200),    # 青绿色等级
    'lines_color': (255, 100, 150),  # 粉色行数
    
    # 方块颜色 - 更鲜艳
    'cyan': (0, 240, 255),           # I 型方块
    'yellow': (255, 240, 0),         # O 型方块
    'purple': (180, 80, 255),        # T 型方块
    'green': (80, 255, 80),          # S 型方块
    'red': (255, 80, 80),            # Z 型方块
    'blue': (80, 120, 255),          # J 型方块
    'orange': (255, 180, 50),        # L 型方块
}

# 方块形状定义（每种形状有4种旋转状态）
# 每个元组 (x, y) 表示相对于方块原点的偏移
SHAPES = {
    'I': [
        [(0, 1), (1, 1), (2, 1), (3, 1)],
        [(2, 0), (2, 1), (2, 2), (2, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(1, 0), (1, 1), (1, 2), (1, 3)],
    ],
    'O': [
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (2, 1)],
    ],
    'T': [
        [(1, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (1, 2)],
        [(1, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'S': [
        [(1, 0), (2, 0), (0, 1), (1, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(1, 1), (2, 1), (0, 2), (1, 2)],
        [(0, 0), (0, 1), (1, 1), (1, 2)],
    ],
    'Z': [
        [(0, 0), (1, 0), (1, 1), (2, 1)],
        [(2, 0), (1, 1), (2, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 0), (0, 1), (1, 1), (0, 2)],
    ],
    'J': [
        [(0, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (2, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (0, 2), (1, 2)],
    ],
    'L': [
        [(2, 0), (0, 1), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 1), (0, 2)],
        [(0, 0), (1, 0), (1, 1), (1, 2)],
    ],
}

# 形状对应的颜色键名
SHAPE_COLORS = {
    'I': 'cyan',
    'O': 'yellow',
    'T': 'purple',
    'S': 'green',
    'Z': 'red',
    'J': 'blue',
    'L': 'orange',
}

# 中文字体路径列表（按优先级排序）
CHINESE_FONT_PATHS = [
    # macOS 字体
    '/System/Library/Fonts/PingFang.ttc',
    '/System/Library/Fonts/STHeiti Light.ttc',
    '/System/Library/Fonts/Hiragino Sans GB.ttc',
    # Linux 字体
    '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
    # Windows 字体
    'C:/Windows/Fonts/msyh.ttc',
    'C:/Windows/Fonts/simsun.ttc',
]

# 分数计算表（消除行数 -> 基础分数）
SCORE_TABLE = {
    0: 0,
    1: 100,
    2: 300,
    3: 500,
    4: 800,  # Tetris!
}

# 游戏速度设置
INITIAL_FALL_SPEED = 500  # 初始下落速度（毫秒）
MIN_FALL_SPEED = 100  # 最小下落速度（毫秒）
SPEED_DECREASE_PER_LEVEL = 50  # 每级减少的下落时间

# 升级所需消除行数
LINES_PER_LEVEL = 10
