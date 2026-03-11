"""
FastMCP 2.0 官方标准服务器
完全按照 https://github.com/jlowin/fastmcp 官方文档构建的 MCP 服务器
展示所有核心功能：Tools, Resources, Prompts, Context
"""

from fastmcp import FastMCP, Context, Image
import asyncio
import json
import math
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

# SD Inspector 集成
try:
    from .sd_analyzer import sd_analyzer
    SD_ANALYZER_AVAILABLE = True
except ImportError:
    SD_ANALYZER_AVAILABLE = False

# 创建 FastMCP 服务器实例 - 完全按照官方标准
mcp = FastMCP(
    name="FastMCP Official Demo Server",
    instructions="""这是一个完全按照 FastMCP 2.0 官方文档构建的 MCP 服务器。

本服务器展示了 FastMCP 的所有核心功能：
- Tools: 可执行的函数，用于计算、API调用等
- Resources: 只读数据源，类似 GET 请求
- Prompts: 可重用的消息模板
- Context: 访问 MCP 会话功能

使用说明：
1. 使用工具进行数学计算、文本处理等操作
2. 访问资源获取配置信息、用户数据等
3. 使用提示模板生成标准化的 LLM 交互
4. 通过 Context 实现日志记录、LLM 采样等高级功能

这个服务器完全符合 FastMCP 2.0 官方标准和最佳实践。"""
)

# 模拟数据存储
USERS_DATA = {
    "1": {"name": "张三", "age": 25, "city": "北京", "email": "zhangsan@example.com", "status": "active"},
    "2": {"name": "李四", "age": 30, "city": "上海", "email": "lisi@example.com", "status": "active"},
    "3": {"name": "王五", "age": 28, "city": "广州", "email": "wangwu@example.com", "status": "inactive"},
    "4": {"name": "赵六", "age": 35, "city": "深圳", "email": "zhaoliu@example.com", "status": "active"}
}

CONFIG_DATA = {
    "version": "2.5.1",
    "environment": "development",
    "features": ["tools", "resources", "prompts", "context", "llm_sampling"],
    "created_at": "2025-01-27",
    "server_info": {
        "name": "FastMCP Official Demo Server",
        "description": "Official FastMCP 2.0 demonstration server with all features",
        "author": "FastMCP Team",
        "documentation": "https://gofastmcp.com",
        "repository": "https://github.com/jlowin/fastmcp"
    },
    "capabilities": {
        "tools": 8,
        "resources": 6,
        "prompts": 4,
        "context_features": ["logging", "llm_sampling", "http_requests", "progress_reporting"]
    }
}

# ============ 工具 (Tools) - 按照官方文档标准 ============

@mcp.tool()
def add_numbers(a: float, b: float) -> float:
    """将两个数字相加
    
    这是一个基础的数学工具，演示了 FastMCP 工具的基本用法。
    
    Args:
        a: 第一个数字
        b: 第二个数字
        
    Returns:
        两数之和
    """
    return a + b

@mcp.tool()
def multiply_numbers(a: float, b: float) -> float:
    """将两个数字相乘
    
    Args:
        a: 第一个数字
        b: 第二个数字
        
    Returns:
        两数之积
    """
    return a * b

@mcp.tool()
def calculate_circle_area(radius: float) -> Dict[str, Any]:
    """计算圆的面积和周长
    
    Args:
        radius: 圆的半径
        
    Returns:
        包含面积、周长和半径信息的字典
        
    Raises:
        ValueError: 当半径为负数时
    """
    if radius < 0:
        raise ValueError("半径不能为负数")
    
    area = math.pi * radius ** 2
    circumference = 2 * math.pi * radius
    
    return {
        "radius": radius,
        "area": round(area, 4),
        "circumference": round(circumference, 4),
        "diameter": radius * 2,
        "formula": "π × r²"
    }

@mcp.tool()
def reverse_string(text: str) -> str:
    """反转字符串
    
    Args:
        text: 要反转的字符串
        
    Returns:
        反转后的字符串
    """
    return text[::-1]

@mcp.tool()
def get_current_time() -> Dict[str, str]:
    """获取当前时间信息
    
    Returns:
        包含多种时间格式的字典
    """
    now = datetime.now()
    return {
        "timestamp": now.isoformat(),
        "formatted": now.strftime("%Y-%m-%d %H:%M:%S"),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": now.strftime("%A"),
        "timezone": str(now.astimezone().tzinfo)
    }

@mcp.tool()
async def process_with_context(message: str, ctx: Context) -> str:
    """演示使用 Context 的工具 - 官方推荐模式
    
    这个工具展示了如何使用 Context 对象进行日志记录和进度报告。
    
    Args:
        message: 要处理的消息
        ctx: MCP 上下文对象
        
    Returns:
        处理后的消息
    """
    # 使用 Context 记录开始日志
    await ctx.info(f"开始处理消息: {message}")
    
    # 报告进度
    await ctx.report_progress(0, 100, "开始处理...")
    
    # 模拟处理步骤
    steps = ["验证输入", "转换格式", "应用规则", "生成结果"]
    for i, step in enumerate(steps):
        await ctx.info(f"执行步骤 {i+1}: {step}")
        await ctx.report_progress((i+1) * 25, 100, step)
        await asyncio.sleep(0.1)  # 模拟处理时间
    
    # 转换为大写
    result = message.upper()
    
    # 记录完成日志
    await ctx.info(f"处理完成: {result}")
    
    return f"✅ 已处理: {result}"

@mcp.tool()
async def analyze_text_with_llm(text: str, ctx: Context, analysis_type: str = "sentiment") -> str:
    """使用 LLM 分析文本 - 演示 Context.sample() 功能
    
    Args:
        text: 要分析的文本
        analysis_type: 分析类型 (sentiment, summary, keywords)
        ctx: MCP 上下文对象
        
    Returns:
        LLM 分析结果
    """
    await ctx.info(f"正在进行 {analysis_type} 分析: {text[:50]}...")
    
    try:
        # 根据分析类型构建不同的提示
        prompts = {
            "sentiment": f"请分析以下文本的情感倾向（积极/消极/中性）:\n\n{text}",
            "summary": f"请用一句话总结以下文本的主要内容:\n\n{text}",
            "keywords": f"请提取以下文本的关键词（用逗号分隔）:\n\n{text}"
        }
        
        prompt = prompts.get(analysis_type, prompts["sentiment"])
        
        # 使用 Context 的 sample 方法请求 LLM 分析
        response = await ctx.sample(prompt)
        
        await ctx.info(f"{analysis_type} 分析完成")
        return f"📊 {analysis_type.title()} 分析结果:\n{response.text}"
        
    except Exception as e:
        await ctx.error(f"LLM 分析失败: {str(e)}")
        return f"❌ 分析失败: {str(e)}"

@mcp.tool()
def analyze_sd_image(image_path: str) -> Dict[str, Any]:
    """分析 Stable Diffusion 生成的图片
    
    提取图片中的生成参数，包括提示词、采样器设置、模型信息等。
    支持 PNG、JPEG、WebP 等格式。
    
    Args:
        image_path: 图片文件路径
        
    Returns:
        包含图片分析结果的字典，包括：
        - 基本信息：格式、尺寸、文件名
        - SD 参数：提示词、负向提示词、步数、CFG等
        - 元数据：EXIF、PNG text chunks等
    """
    if not SD_ANALYZER_AVAILABLE:
        return {
            "success": False,
            "error": "SD 分析器不可用，请安装 Pillow: pip install Pillow",
            "install_command": "pip install Pillow"
        }
    
    try:
        result = sd_analyzer.analyze_image_file(image_path)
        
        # 添加分析统计
        if result.get("success"):
            result["analysis_info"] = {
                "analyzer": "FastMCP SD Inspector",
                "timestamp": datetime.now().isoformat(),
                "features_detected": []
            }
            
            # 检测功能
            if result.get("sd_parameters", {}).get("prompt"):
                result["analysis_info"]["features_detected"].append("Prompt found")
            if result.get("sd_parameters", {}).get("negative_prompt"):
                result["analysis_info"]["features_detected"].append("Negative prompt found")
            if result.get("sd_parameters", {}).get("steps"):
                result["analysis_info"]["features_detected"].append("Generation steps found")
            if result.get("metadata"):
                result["analysis_info"]["features_detected"].append("Metadata extracted")
        
        return result
        
    except Exception as e:
        return {
            "success": False,
            "error": f"图片分析过程中出错: {str(e)}"
        }

@mcp.tool()
def extract_sd_prompt(image_path: str) -> Dict[str, Any]:
    """快速提取 SD 图片的提示词
    
    专门用于快速获取图片的正向和负向提示词。
    
    Args:
        image_path: 图片文件路径
        
    Returns:
        包含提示词信息的字典
    """
    if not SD_ANALYZER_AVAILABLE:
        return {
            "success": False,
            "error": "SD 分析器不可用，请安装 Pillow"
        }
    
    try:
        result = sd_analyzer.analyze_image_file(image_path)
        
        if not result.get("success"):
            return result
        
        sd_params = result.get("sd_parameters", {})
        
        return {
            "success": True,
            "filename": result.get("filename"),
            "format": result.get("format"),
            "prompt": sd_params.get("prompt", ""),
            "negative_prompt": sd_params.get("negative_prompt", ""),
            "has_parameters": bool(sd_params.get("parsed", False)),
            "raw_text": result.get("raw_text", "")
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"提示词提取失败: {str(e)}"
        }

@mcp.tool()
def batch_analyze_sd_images(directory_path: str, file_extensions: List[str] = None) -> Dict[str, Any]:
    """批量分析目录中的 SD 图片
    
    Args:
        directory_path: 图片目录路径
        file_extensions: 文件扩展名列表，默认 ['.png', '.jpg', '.jpeg']
        
    Returns:
        批量分析结果
    """
    if not SD_ANALYZER_AVAILABLE:
        return {
            "success": False,
            "error": "SD 分析器不可用"
        }
    
    if file_extensions is None:
        file_extensions = ['.png', '.jpg', '.jpeg', '.webp']
    
    try:
        path = Path(directory_path)
        if not path.exists() or not path.is_dir():
            return {
                "success": False,
                "error": f"目录不存在或不是有效目录: {directory_path}"
            }
        
        results = {
            "success": True,
            "directory": str(path.absolute()),
            "total_files": 0,
            "analyzed_files": 0,
            "files_with_sd_data": 0,
            "results": [],
            "summary": {}
        }
        
        # 扫描文件
        for ext in file_extensions:
            for file_path in path.glob(f"*{ext}"):
                results["total_files"] += 1
                
                # 分析单个文件
                analysis = sd_analyzer.analyze_image_file(str(file_path))
                if analysis.get("success"):
                    results["analyzed_files"] += 1
                    
                    # 检查是否有 SD 数据
                    if analysis.get("sd_parameters", {}).get("parsed"):
                        results["files_with_sd_data"] += 1
                    
                    # 简化结果
                    simple_result = {
                        "filename": file_path.name,
                        "has_sd_data": bool(analysis.get("sd_parameters", {}).get("parsed")),
                        "prompt_length": len(analysis.get("sd_parameters", {}).get("prompt", "")),
                        "format": analysis.get("format"),
                        "size": analysis.get("size")
                    }
                    results["results"].append(simple_result)
        
        # 生成摘要
        results["summary"] = {
            "sd_data_rate": f"{results['files_with_sd_data']}/{results['analyzed_files']}" if results['analyzed_files'] > 0 else "0/0",
            "success_rate": f"{results['analyzed_files']}/{results['total_files']}" if results['total_files'] > 0 else "0/0"
        }
        
        return results
        
    except Exception as e:
        return {
            "success": False,
            "error": f"批量分析失败: {str(e)}"
        }

@mcp.tool()
def list_files_in_directory(directory_path: str, file_extension: str = "") -> Dict[str, Any]:
    """列出目录中的文件
    
    Args:
        directory_path: 目录路径
        file_extension: 文件扩展名过滤器（可选）
        
    Returns:
        包含文件列表和统计信息的字典
    """
    try:
        path = Path(directory_path)
        if not path.exists():
            return {"error": f"目录 {directory_path} 不存在", "files": [], "count": 0}
        
        if not path.is_dir():
            return {"error": f"{directory_path} 不是一个目录", "files": [], "count": 0}
        
        # 获取文件列表
        files = []
        for f in path.iterdir():
            if f.is_file():
                if not file_extension or f.suffix.lower() == file_extension.lower():
                    files.append({
                        "name": f.name,
                        "size": f.stat().st_size,
                        "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                        "extension": f.suffix
                    })
        
        # 按名称排序
        files.sort(key=lambda x: x["name"])
        
        return {
            "directory": str(path.absolute()),
            "files": files,
            "count": len(files),
            "filter": file_extension or "无",
            "total_size": sum(f["size"] for f in files)
        }
        
    except Exception as e:
        return {"error": f"访问目录时出错: {str(e)}", "files": [], "count": 0}

# ============ 资源 (Resources) - 按照官方文档标准 ============

@mcp.resource("config://app")
def get_app_config() -> Dict[str, Any]:
    """获取应用配置信息 - 静态资源示例"""
    return CONFIG_DATA

@mcp.resource("config://version")
def get_version() -> str:
    """获取版本信息 - 简单静态资源"""
    return CONFIG_DATA["version"]

@mcp.resource("users://{user_id}/profile")
def get_user_profile(user_id: str) -> Dict[str, Any]:
    """根据用户ID获取用户资料 - 动态资源模板示例
    
    Args:
        user_id: 用户ID
        
    Returns:
        用户资料字典
    """
    if user_id not in USERS_DATA:
        return {
            "error": f"用户 {user_id} 不存在",
            "available_users": list(USERS_DATA.keys())
        }
    
    user = USERS_DATA[user_id].copy()
    user["id"] = user_id
    user["last_accessed"] = datetime.now().isoformat()
    return user

@mcp.resource("users://list")
def get_users_list() -> Dict[str, Any]:
    """获取所有用户列表"""
    return {
        "users": USERS_DATA,
        "total_count": len(USERS_DATA),
        "active_count": sum(1 for u in USERS_DATA.values() if u.get("status") == "active"),
        "last_updated": datetime.now().isoformat()
    }

@mcp.resource("stats://server")
def get_server_stats() -> Dict[str, Any]:
    """获取服务器统计信息"""
    return {
        "server_name": mcp.name,
        "uptime_seconds": time.time(),
        "tools_count": len(CONFIG_DATA["capabilities"]["tools"]) if isinstance(CONFIG_DATA["capabilities"]["tools"], list) else CONFIG_DATA["capabilities"]["tools"],
        "resources_count": CONFIG_DATA["capabilities"]["resources"],
        "prompts_count": CONFIG_DATA["capabilities"]["prompts"],
        "memory_usage": "模拟数据",
        "last_request": datetime.now().isoformat(),
        "status": "running"
    }

@mcp.resource("sd-inspector://info")
def get_sd_inspector_info() -> Dict[str, Any]:
    """获取 SD Inspector 功能信息"""
    return {
        "name": "FastMCP SD Inspector",
        "description": "集成的 Stable Diffusion 图片分析工具",
        "version": "1.0.0",
        "available": SD_ANALYZER_AVAILABLE,
        "features": [
            "PNG info 提取",
            "EXIF 数据分析", 
            "SD 生成参数解析",
            "提示词提取",
            "批量图片分析"
        ],
        "supported_formats": ["PNG", "JPEG", "JPG", "WebP", "BMP"],
        "tools": [
            "analyze_sd_image - 完整图片分析",
            "extract_sd_prompt - 快速提示词提取", 
            "batch_analyze_sd_images - 批量分析"
        ],
        "requirements": {
            "python_packages": ["Pillow"],
            "install_command": "pip install Pillow"
        }
    }

@mcp.resource("sd-inspector://stats")  
def get_sd_analysis_stats() -> Dict[str, Any]:
    """获取 SD 分析统计信息"""
    return {
        "analyzer_status": "ready" if SD_ANALYZER_AVAILABLE else "not_available",
        "session_info": {
            "startup_time": datetime.now().isoformat(),
            "analyzer_version": "1.0.0",
            "integration": "FastMCP Native"
        },
        "capabilities": {
            "image_formats": ["PNG", "JPEG", "WebP", "BMP"],
            "metadata_extraction": ["EXIF", "PNG text", "tEXt chunks"],
            "sd_parameters": [
                "positive_prompt",
                "negative_prompt", 
                "steps",
                "cfg_scale",
                "sampler",
                "seed",
                "model",
                "size"
            ]
        }
    }

@mcp.resource("files://{file_path}")
async def read_file_content(file_path: str, ctx: Context) -> Dict[str, Any]:
    """读取文件内容 - 异步资源示例
    
    Args:
        file_path: 文件路径
        ctx: MCP 上下文对象
        
    Returns:
        文件内容和元数据
    """
    await ctx.info(f"正在读取文件: {file_path}")
    
    try:
        path = Path(file_path)
        if not path.exists():
            return {"error": f"文件 {file_path} 不存在"}
        
        if not path.is_file():
            return {"error": f"{file_path} 不是一个文件"}
        
        # 读取文件内容
        content = path.read_text(encoding='utf-8')
        stat = path.stat()
        
        await ctx.info(f"成功读取文件: {len(content)} 字符")
        
        return {
            "path": str(path.absolute()),
            "content": content,
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "encoding": "utf-8",
            "lines": len(content.splitlines())
        }
        
    except Exception as e:
        await ctx.error(f"读取文件失败: {str(e)}")
        return {"error": f"读取文件失败: {str(e)}"}

# ============ 提示 (Prompts) - 按照官方文档标准 ============

@mcp.prompt()
def analyze_sd_image_prompt(image_analysis: str) -> str:
    """生成 SD 图片分析报告的提示"""
    return f"""请基于以下 Stable Diffusion 图片分析结果，生成一份详细的分析报告：

分析数据：
{image_analysis}

请从以下几个方面进行分析：

1. **图片基本信息**
   - 文件格式和尺寸
   - 是否包含 SD 生成数据

2. **生成参数分析**
   - 提示词质量和风格
   - 参数设置的合理性
   - 可能的改进建议

3. **技术细节**
   - 采样器选择
   - 步数和 CFG 设置
   - 随机种子影响

4. **复现指导**
   - 如何使用这些参数
   - 可能的变化建议

请用专业但易懂的语言撰写分析报告。"""

@mcp.prompt()
def sd_prompt_generator(subject: str, style: str = "realistic", quality: str = "high") -> str:
    """生成 SD 提示词的模板"""
    return f"""请为以下主题生成 Stable Diffusion 提示词：

主题：{subject}
风格：{style}
质量要求：{quality}

请生成：

1. **正向提示词**
   - 主体描述：详细描述{subject}
   - 风格控制：体现{style}风格
   - 质量标签：确保{quality}质量
   - 构图元素：合理的构图和光线

2. **负向提示词**
   - 常用的质量排除词
   - 针对主题的特定排除词
   - 风格相关的避免词汇

3. **参数建议**
   - 推荐的采样器
   - 建议的步数范围
   - CFG Scale 设置
   - 适合的宽高比

请生成专业、可直接使用的提示词。"""

@mcp.prompt()
def math_helper(problem: str) -> str:
    """数学助手提示模板
    
    Args:
        problem: 数学问题描述
        
    Returns:
        格式化的数学助手提示
    """
    return f"""你是一个专业的数学助手。请帮助解决以下数学问题：

问题：{problem}

请按照以下格式回答：
1. 问题分析：简要分析问题类型和解题思路
2. 解题步骤：详细的解题过程，每步都要说明
3. 最终答案：清晰地给出最终结果
4. 验证：如果可能，请验证答案的正确性

注意：
- 使用清晰的数学符号和公式
- 解释每个步骤的原理
- 如果有多种解法，请选择最简单的方法"""

@mcp.prompt()
def debug_assistant(error_message: str, context: str = "", code: str = "") -> str:
    """调试助手提示模板
    
    Args:
        error_message: 错误信息
        context: 错误发生的上下文（可选）
        code: 相关代码（可选）
        
    Returns:
        格式化的调试助手提示
    """
    prompt = f"""你是一个专业的编程调试助手。请帮助分析和解决以下错误：

错误信息：
{error_message}
"""
    
    if context:
        prompt += f"""
错误上下文：
{context}
"""
    
    if code:
        prompt += f"""
相关代码：
```
{code}
```
"""
    
    prompt += """
请按照以下格式提供帮助：

1. 错误分析：
   - 错误类型和原因
   - 可能的触发条件

2. 解决方案：
   - 具体的修复步骤
   - 代码修改建议

3. 预防措施：
   - 如何避免类似错误
   - 最佳实践建议

4. 相关资源：
   - 相关文档链接（如果适用）
   - 进一步学习的建议"""

    return prompt

@mcp.prompt()
def code_review(code: str, language: str = "python", focus: str = "general") -> str:
    """代码审查提示模板
    
    Args:
        code: 要审查的代码
        language: 编程语言
        focus: 审查重点 (general, performance, security, style)
        
    Returns:
        格式化的代码审查提示
    """
    focus_descriptions = {
        "general": "全面的代码质量审查",
        "performance": "性能优化和效率",
        "security": "安全性和漏洞检查",
        "style": "代码风格和规范"
    }
    
    focus_desc = focus_descriptions.get(focus, "全面的代码质量审查")
    
    return f"""你是一个资深的 {language.title()} 开发专家。请对以下代码进行{focus_desc}：

编程语言：{language}
审查重点：{focus_desc}

代码：
```{language}
{code}
```

请按照以下结构提供审查意见：

1. 总体评价：
   - 代码质量评分（1-10分）
   - 主要优点和问题

2. 具体建议：
   - 需要改进的地方
   - 具体的修改建议
   - 优化机会

3. 最佳实践：
   - 符合的最佳实践
   - 违反的规范或约定

4. 修改后的代码：
   - 如果有重要改进，请提供修改后的代码示例

注意：请提供建设性的、具体的反馈，帮助提高代码质量。"""

@mcp.prompt()
def system_prompt_generator(task: str, role: str = "assistant", style: str = "professional") -> str:
    """系统提示生成器
    
    Args:
        task: 任务描述
        role: 角色定义
        style: 风格 (professional, casual, creative, technical)
        
    Returns:
        生成的系统提示
    """
    style_traits = {
        "professional": "专业、正式、准确",
        "casual": "友好、轻松、易懂",
        "creative": "创新、灵活、富有想象力",
        "technical": "技术性强、详细、精确"
    }
    
    trait = style_traits.get(style, "专业、有帮助")
    
    return f"""请为以下场景生成一个高质量的系统提示：

任务：{task}
角色：{role}
风格：{style} ({trait})

生成的系统提示应该包含：

1. 角色定义：
   - 明确的身份和专业背景
   - 相关的技能和知识领域

2. 任务说明：
   - 具体的工作职责
   - 预期的输出格式

3. 行为准则：
   - 交互风格和语调
   - 质量标准和要求

4. 限制条件：
   - 不应该做的事情
   - 边界和约束

请生成一个清晰、具体、可操作的系统提示。"""

# ============ 主函数 ============

def main():
    """主函数 - 按照官方标准启动服务器"""
    try:
        print("🚀 启动 FastMCP 2.0 官方标准服务器...")
        print(f"📋 服务器名称: {mcp.name}")
        print(f"🔧 工具数量: {CONFIG_DATA['capabilities']['tools']}")
        print(f"📚 资源数量: {CONFIG_DATA['capabilities']['resources']}")
        print(f"💬 提示数量: {CONFIG_DATA['capabilities']['prompts']}")
        print("📖 完全按照官方文档构建: https://github.com/jlowin/fastmcp")
    except UnicodeEncodeError:
        print("启动 FastMCP 2.0 官方标准服务器...")
        print(f"服务器名称: {mcp.name}")
        print(f"工具数量: {CONFIG_DATA['capabilities']['tools']}")
        print(f"资源数量: {CONFIG_DATA['capabilities']['resources']}")
        print(f"提示数量: {CONFIG_DATA['capabilities']['prompts']}")
        print("完全按照官方文档构建: https://github.com/jlowin/fastmcp")
    print("=" * 60)
    
    # 使用默认的 STDIO 传输协议启动服务器
    mcp.run()

if __name__ == "__main__":
    main()