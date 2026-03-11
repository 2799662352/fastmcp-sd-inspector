"""
Stable Diffusion 图片分析模块
基于 SD Inspector 的核心功能，使用 Python 实现
"""

import json
import base64
import re
from typing import Dict, Any, Optional, Union
from pathlib import Path
import io

try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    from PIL.PngImagePlugin import PngInfo
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class SDImageAnalyzer:
    """Stable Diffusion 图片分析器"""
    
    def __init__(self):
        self.supported_formats = ['PNG', 'JPEG', 'JPG', 'WEBP', 'BMP']
        
    def analyze_image_file(self, image_path: str) -> Dict[str, Any]:
        """分析图片文件"""
        if not PIL_AVAILABLE:
            return {
                "success": False,
                "error": "需要安装 Pillow 库: pip install Pillow"
            }
        
        try:
            path = Path(image_path)
            if not path.exists():
                return {
                    "success": False,
                    "error": f"文件不存在: {image_path}"
                }
            
            with Image.open(path) as img:
                return self._analyze_image(img, path.name)
                
        except Exception as e:
            return {
                "success": False,
                "error": f"图片分析失败: {str(e)}"
            }
    
    def analyze_image_data(self, image_data: bytes, filename: str = "image") -> Dict[str, Any]:
        """分析图片数据"""
        if not PIL_AVAILABLE:
            return {
                "success": False,
                "error": "需要安装 Pillow 库: pip install Pillow"
            }
        
        try:
            with Image.open(io.BytesIO(image_data)) as img:
                return self._analyze_image(img, filename)
                
        except Exception as e:
            return {
                "success": False,
                "error": f"图片数据分析失败: {str(e)}"
            }
    
    def _analyze_image(self, img: Image.Image, filename: str) -> Dict[str, Any]:
        """内部图片分析方法"""
        result = {
            "success": True,
            "filename": filename,
            "format": img.format,
            "size": img.size,
            "mode": img.mode,
            "metadata": {},
            "sd_parameters": {},
            "raw_text": ""
        }
        
        # 提取基本 EXIF 信息
        if hasattr(img, '_getexif') and img._getexif():
            exif_data = img._getexif()
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                result["metadata"][tag] = str(value)
        
        # PNG 特殊处理
        if img.format == 'PNG':
            result.update(self._analyze_png(img))
        
        # JPEG 特殊处理  
        elif img.format in ['JPEG', 'JPG']:
            result.update(self._analyze_jpeg(img))
            
        return result
    
    def _analyze_png(self, img: Image.Image) -> Dict[str, Any]:
        """分析 PNG 格式图片"""
        png_info = {
            "png_text": {},
            "sd_parameters": {},
            "raw_text": ""
        }
        
        # 提取 PNG text chunks
        if hasattr(img, 'text'):
            for key, value in img.text.items():
                png_info["png_text"][key] = value
                
                # 检查是否是 SD 参数
                if key.lower() in ['parameters', 'prompt', 'negative_prompt']:
                    png_info["raw_text"] = value
                    png_info["sd_parameters"] = self._parse_sd_parameters(value)
        
        return png_info
    
    def _analyze_jpeg(self, img: Image.Image) -> Dict[str, Any]:
        """分析 JPEG 格式图片"""
        jpeg_info = {
            "exif_data": {},
            "sd_parameters": {},
            "raw_text": ""
        }
        
        # 查找可能的 SD 参数在 EXIF 中
        if hasattr(img, 'getexif'):
            exif = img.getexif()
            for tag_id, value in exif.items():
                tag_name = TAGS.get(tag_id, f"Tag_{tag_id}")
                if isinstance(value, str) and any(keyword in value.lower() 
                    for keyword in ['steps:', 'cfg scale:', 'sampler:', 'model:']):
                    jpeg_info["raw_text"] = value
                    jpeg_info["sd_parameters"] = self._parse_sd_parameters(value)
                    break
                    
        return jpeg_info
    
    def _parse_sd_parameters(self, param_text: str) -> Dict[str, Any]:
        """解析 SD 生成参数"""
        if not param_text:
            return {}
            
        params = {
            "prompt": "",
            "negative_prompt": "",
            "steps": None,
            "cfg_scale": None,
            "sampler": "",
            "seed": None,
            "size": "",
            "model": "",
            "parsed": False
        }
        
        try:
            # 分割正向和负向提示词
            parts = param_text.split("Negative prompt:")
            if len(parts) >= 2:
                params["prompt"] = parts[0].strip()
                remaining = parts[1]
            else:
                # 查找其他分隔符
                if "Steps:" in param_text:
                    prompt_part = param_text.split("Steps:")[0].strip()
                    params["prompt"] = prompt_part
                    remaining = param_text[len(prompt_part):]
                else:
                    params["prompt"] = param_text.strip()
                    remaining = ""
            
            if remaining:
                # 提取负向提示词
                if remaining.startswith("Negative prompt:"):
                    remaining = remaining[16:].strip()
                
                neg_end = -1
                for keyword in ["Steps:", "Sampler:", "CFG scale:", "Seed:"]:
                    pos = remaining.find(keyword)
                    if pos != -1:
                        if neg_end == -1 or pos < neg_end:
                            neg_end = pos
                
                if neg_end != -1:
                    params["negative_prompt"] = remaining[:neg_end].strip()
                    remaining = remaining[neg_end:]
                else:
                    params["negative_prompt"] = remaining.strip()
                    remaining = ""
            
            # 解析数值参数
            if remaining:
                params.update(self._extract_numeric_params(remaining))
            
            params["parsed"] = True
            
        except Exception as e:
            params["parse_error"] = str(e)
            
        return params
    
    def _extract_numeric_params(self, text: str) -> Dict[str, Any]:
        """提取数值参数"""
        params = {}
        
        patterns = {
            "steps": r"Steps:\s*(\d+)",
            "cfg_scale": r"CFG scale:\s*([\d.]+)",
            "seed": r"Seed:\s*(\d+)",
            "sampler": r"Sampler:\s*([^,\n]+)",
            "model": r"Model:\s*([^,\n]+)",
            "size": r"Size:\s*(\d+x\d+)"
        }
        
        for param_name, pattern in patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).strip()
                if param_name in ["steps", "seed"]:
                    try:
                        params[param_name] = int(value)
                    except ValueError:
                        params[param_name] = value
                elif param_name == "cfg_scale":
                    try:
                        params[param_name] = float(value)
                    except ValueError:
                        params[param_name] = value
                else:
                    params[param_name] = value
        
        return params

# 全局分析器实例
sd_analyzer = SDImageAnalyzer()