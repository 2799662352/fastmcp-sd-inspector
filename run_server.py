#!/usr/bin/env python3
"""
FastMCP 2.0 官方标准服务器启动脚本
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def main():
    """启动 FastMCP 服务器"""
    try:
        print("🚀 从根目录启动 FastMCP 2.0 官方标准服务器...")
        print(f"📁 项目目录: {project_root}")
        print(f"📁 服务器目录: {project_root / 'fastmcp_minimal'}")
    except UnicodeEncodeError:
        print("启动 FastMCP 2.0 官方标准服务器...")
        print(f"项目目录: {project_root}")
        print(f"服务器目录: {project_root / 'fastmcp_minimal'}")
    print("=" * 60)
    
    # 导入并运行服务器
    try:
        from fastmcp_minimal.server import main as server_main
        server_main()
    except ImportError as e:
        print(f"❌ 导入错误: {e}")
        print("请确保已安装 FastMCP: pip install fastmcp")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()