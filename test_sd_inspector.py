#!/usr/bin/env python3
"""
SD Inspector 功能测试脚本
测试集成到 FastMCP 中的 SD 分析功能
"""

import sys
import json
from pathlib import Path

def test_sd_analyzer_import():
    """测试 SD 分析器导入"""
    print("🔍 测试 SD 分析器导入...")
    try:
        from fastmcp_minimal.sd_analyzer import sd_analyzer
        print("✅ SD 分析器导入成功")
        return True
    except ImportError as e:
        print(f"❌ SD 分析器导入失败: {e}")
        return False

def test_pillow_installation():
    """测试 Pillow 库安装"""
    print("🔍 测试 Pillow 库...")
    try:
        from PIL import Image
        print("✅ Pillow 库可用")
        return True
    except ImportError:
        print("❌ Pillow 库未安装，请运行: pip install Pillow")
        return False

def test_server_import():
    """测试服务器模块导入"""
    print("🔍 测试服务器模块导入...")
    try:
        from fastmcp_minimal import server
        print("✅ 服务器模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ 服务器模块导入失败: {e}")
        return False

def test_fastmcp_import():
    """测试 FastMCP 库"""
    print("🔍 测试 FastMCP 库...")
    try:
        import fastmcp
        print("✅ FastMCP 库导入成功")
        return True
    except ImportError as e:
        print(f"❌ FastMCP 库导入失败: {e}")
        return False

def create_test_image():
    """创建一个测试图片"""
    print("🔍 创建测试图片...")
    try:
        from PIL import Image, PngImagePlugin
        
        # 创建一个简单的测试图片
        img = Image.new('RGB', (512, 512), color='red')
        
        # 添加一些模拟的 SD 参数
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("parameters", 
            "a beautiful landscape, highly detailed, photorealistic\n"
            "Negative prompt: blurry, low quality, bad anatomy\n"
            "Steps: 20, Sampler: Euler a, CFG scale: 7, Seed: 123456789, "
            "Size: 512x512, Model: stable-diffusion-v1-5")
        
        # 保存测试图片
        test_path = Path("test_sd_image.png")
        img.save(test_path, pnginfo=metadata)
        print(f"✅ 测试图片已创建: {test_path}")
        return str(test_path)
        
    except Exception as e:
        print(f"❌ 创建测试图片失败: {e}")
        return None

def test_sd_analysis(image_path):
    """测试 SD 分析功能"""
    print(f"🔍 测试 SD 分析功能: {image_path}")
    try:
        from fastmcp_minimal.sd_analyzer import sd_analyzer
        
        # 测试图片分析
        result = sd_analyzer.analyze_image_file(image_path)
        
        if result.get("success"):
            print("✅ SD 分析成功")
            print(f"   📄 文件名: {result.get('filename')}")
            print(f"   📐 格式: {result.get('format')}")
            print(f"   📏 尺寸: {result.get('size')}")
            
            # 检查 SD 参数
            sd_params = result.get("sd_parameters", {})
            if sd_params.get("parsed"):
                print("✅ SD 参数解析成功")
                print(f"   🎨 提示词: {sd_params.get('prompt', '')[:50]}...")
                print(f"   ❌ 负向提示词: {sd_params.get('negative_prompt', '')[:30]}...")
                print(f"   🎲 步数: {sd_params.get('steps')}")
                print(f"   ⚙️ CFG: {sd_params.get('cfg_scale')}")
            else:
                print("⚠️ 未找到 SD 参数")
            
            return True
        else:
            print(f"❌ SD 分析失败: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ SD 分析异常: {e}")
        return False

def cleanup_test_files():
    """清理测试文件"""
    print("🧹 清理测试文件...")
    test_files = ["test_sd_image.png"]
    for file in test_files:
        path = Path(file)
        if path.exists():
            path.unlink()
            print(f"✅ 已删除: {file}")

def main():
    """主测试函数"""
    print("=" * 60)
    print("🧪 SD Inspector 集成测试")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 5
    
    # 基础导入测试
    if test_fastmcp_import():
        tests_passed += 1
    
    if test_pillow_installation():
        tests_passed += 1
    
    if test_sd_analyzer_import():
        tests_passed += 1
    
    if test_server_import():
        tests_passed += 1
    
    # 功能测试
    test_image = create_test_image()
    if test_image and test_sd_analysis(test_image):
        tests_passed += 1
    
    # 清理
    cleanup_test_files()
    
    # 总结
    print("=" * 60)
    print(f"📊 测试结果: {tests_passed}/{total_tests} 通过")
    
    if tests_passed == total_tests:
        print("🎉 所有测试通过！SD Inspector 集成正常")
        return True
    else:
        print("⚠️ 部分测试失败，请检查错误信息")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 