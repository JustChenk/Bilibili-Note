#!/usr/bin/env python3
"""
Bilibili-Note 入口脚本
"""

import sys
import os

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from bilibili_note.main import cli

if __name__ == '__main__':
    cli()