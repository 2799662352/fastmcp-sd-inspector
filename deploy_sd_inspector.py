#!/usr/bin/env python3
"""
部署 Stable Diffusion Inspector 到 FastMCP 项目
使用 GitHub MCP 工具克隆并集成前端项目
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(cmd, cwd=None):
    """安全执行命令"""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"❌ 命令失败: {cmd}")
            print(f"错误输出: {result.stderr}")
            return False
        print(f"✅ 成功: {cmd}")
        return True
    except Exception as e:
        print(f"❌ 执行错误: {e}")
        return False

def deploy_sd_inspector():
    """部署 SD Inspector"""
    print("🚀 开始部署 Stable Diffusion Inspector...")
    
    # 项目根目录
    project_root = Path(__file__).parent
    frontend_dir = project_root / "frontend" / "sd-inspector"
    
    print(f"📁 项目目录: {project_root}")
    print(f"📁 前端目录: {frontend_dir}")
    
    # 确保目录存在
    frontend_dir.mkdir(parents=True, exist_ok=True)
    
    # 克隆项目（如果还没有的话）
    if not (frontend_dir / ".git").exists():
        print("📥 克隆 SD Inspector 项目...")
        clone_cmd = f"git clone https://github.com/Akegarasu/stable-diffusion-inspector.git {frontend_dir}"
        if not run_command(clone_cmd):
            return False
    else:
        print("📦 项目已存在，更新代码...")
        if not run_command("git pull", cwd=frontend_dir):
            return False
    
    # 检查 Node.js 和 npm
    print("🔍 检查环境...")
    if not run_command("node --version"):
        print("❌ 需要安装 Node.js")
        return False
    
    # 安装依赖
    print("📦 安装前端依赖...")
    if not run_command("npm install", cwd=frontend_dir):
        print("⚠️ npm install 失败，尝试 yarn...")
        if not run_command("yarn install", cwd=frontend_dir):
            print("❌ 依赖安装失败")
            return False
    
    # 构建项目
    print("🔨 构建前端项目...")
    if not run_command("npm run build", cwd=frontend_dir):
        if not run_command("yarn build", cwd=frontend_dir):
            print("❌ 构建失败")
            return False
    
    # 创建集成配置
    print("⚙️ 创建集成配置...")
    create_integration_files(project_root, frontend_dir)
    
    print("✅ SD Inspector 部署完成!")
    print(f"🌐 前端文件位置: {frontend_dir / 'dist'}")
    print("🎯 可以通过 FastMCP 服务器访问 SD Inspector 功能")
    
    return True

def create_integration_files(project_root, frontend_dir):
    """创建集成所需的文件"""
    
    # 创建 FastMCP 集成工具
    integration_content = '''"""
FastMCP + SD Inspector 集成模块
提供图片分析和 SD 相关的 MCP 工具
"""

from fastmcp import FastMCP
from pathlib import Path
import json
import base64
from typing import Dict, Any

# SD Inspector 前端路径
SD_INSPECTOR_PATH = Path(__file__).parent / "frontend" / "sd-inspector" / "dist"

@mcp.tool()
def serve_sd_inspector() -> Dict[str, Any]:
    """提供 SD Inspector 前端界面访问"""
    try:
        index_file = SD_INSPECTOR_PATH / "index.html"
        if index_file.exists():
            return {
                "success": True,
                "message": "SD Inspector 前端已部署",
                "path": str(SD_INSPECTOR_PATH),
                "access_url": "通过文件系统访问或设置静态文件服务"
            }
        else:
            return {
                "success": False,
                "message": "SD Inspector 前端未找到，请运行部署脚本"
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

@mcp.tool()
def analyze_sd_image_frontend(image_base64: str) -> Dict[str, Any]:
    """
    为前端提供图片分析接口
    结合 SD Inspector 的前端功能
    """
    # 这里可以调用 SD Inspector 的核心分析逻辑
    # 或者返回前端处理的指引
    return {
        "message": "请使用 SD Inspector 前端界面上传图片进行分析",
        "frontend_path": str(SD_INSPECTOR_PATH / "index.html"),
        "features": [
            "提示词提取",
            "生成参数分析", 
            "模型信息识别",
            "元数据解析"
        ]
    }

@mcp.resource("sd-inspector://frontend")
def get_sd_inspector_frontend() -> Dict[str, Any]:
    """获取 SD Inspector 前端资源信息"""
    return {
        "name": "Stable Diffusion Inspector",
        "description": "AI 图片生成参数分析工具",
        "version": "1.0.0",
        "path": str(SD_INSPECTOR_PATH),
        "features": [
            "PNG info 提取",
            "EXIF 数据分析",
            "SD 模型识别",
            "生成参数解析"
        ],
        "supported_formats": ["PNG", "JPEG", "WebP", "BMP", "AVIF"],
        "model_formats": ["PT", "PTH", "CKPT", "Safetensors", "BIN"]
    }
'''
    
    # 写入集成文件
    integration_file = project_root / "fastmcp_minimal" / "sd_inspector_integration.py"
    with open(integration_file, 'w', encoding='utf-8') as f:
        f.write(integration_content)
    
    # 更新主服务器文件
    server_addition = '''

# ============ SD Inspector 集成 ============
# 在 server.py 末尾添加以下导入
try:
    from .sd_inspector_integration import *
    print("✅ SD Inspector 集成模块加载成功")
except ImportError as e:
    print(f"⚠️ SD Inspector 集成模块加载失败: {e}")
'''
    
    print("📝 集成文件已创建")
    print(f"📁 集成模块: {integration_file}")
    print("💡 请手动将以下代码添加到 fastmcp_minimal/server.py 末尾:")
    print(server_addition)

if __name__ == "__main__":
    try:
        deploy_sd_inspector()
    except KeyboardInterrupt:
        print("\n👋 部署被用户中断")
    except Exception as e:
        print(f"❌ 部署失败: {e}")
        sys.exit(1)