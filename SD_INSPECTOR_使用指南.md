# 🎨 SD Inspector + Cursor 使用指南

## 📋 配置更新完成

### 🆕 服务器名称已更新
- **原名称**: `fastmcp-demo`
- **新名称**: `fastmcp-sd-inspector` 
- **功能**: FastMCP + Stable Diffusion Inspector 混合服务器

### 🔧 MCP 配置确认
```json
"fastmcp-sd-inspector": {
  "command": "uv",
  "args": [
    "run",
    "--directory",
    "D:\\mcp2d",
    "run_server.py"
  ]
}
```

## 📸 图片分析工作流程

### 🎯 当您在 Cursor 中发送图片时

**AI 将自动使用以下工具：**

1. **📤 图片上传检测**
   - Cursor 检测到图片文件
   - 自动触发 SD 分析流程

2. **🔍 自动调用分析工具**
   ```bash
   # AI 会自动使用这些工具：
   analyze_sd_image("/path/to/your/image.png")
   # 或
   extract_sd_prompt("/path/to/your/image.png")
   ```

3. **📊 获取完整分析结果**
   - ✅ 图片基本信息（格式、尺寸、文件名）
   - ✅ SD 生成参数（提示词、负向提示词）
   - ✅ 技术参数（步数、CFG scale、采样器、种子）
   - ✅ 元数据信息（EXIF、PNG text chunks）

4. **🤖 AI 智能解读**
   - 使用 `analyze_sd_image_prompt` 生成专业分析报告
   - 提供参数优化建议
   - 解释生成技巧和设置

## 🛠️ 可用的 SD Inspector 工具

### 📋 分析工具 (3个)
| 工具名称 | 功能描述 | 适用场景 |
|---------|---------|---------|
| `analyze_sd_image` | 完整图片分析 | 详细分析单张图片 |
| `extract_sd_prompt` | 快速提示词提取 | 只需要提示词内容 |
| `batch_analyze_sd_images` | 批量目录分析 | 分析整个文件夹 |

### 📚 信息资源 (2个)
| 资源名称 | 功能描述 |
|---------|---------|
| `sd-inspector://info` | 功能信息和状态 |
| `sd-inspector://stats` | 分析统计数据 |

### 💬 AI 提示模板 (2个)
| 提示名称 | 功能描述 |
|---------|---------|
| `analyze_sd_image_prompt` | 生成分析报告 |
| `sd_prompt_generator` | 创建新提示词 |

## 🎯 使用场景示例

### 1. **📤 发送 SD 生成的图片**
```
用户: [上传一张 Stable Diffusion 生成的图片]
AI: 我来分析这张图片的生成参数...
    [自动调用 analyze_sd_image 工具]
    
结果: 
✅ 提示词: "a beautiful anime girl, masterpiece, best quality..."
✅ 负向提示词: "bad anatomy, blurry, low quality..."
✅ 采样器: Euler a
✅ 步数: 20
✅ CFG Scale: 7.0
✅ 种子: 1234567890
```

### 2. **🔍 批量分析文件夹**
```
用户: "分析 D:\AI_Images\ 文件夹中的所有图片"
AI: [调用 batch_analyze_sd_images 工具]

结果:
📊 总计 15 张图片
✅ 成功分析 12 张
🎨 包含 SD 数据 8 张
📈 分析成功率 80%
```

### 3. **📝 生成新提示词**
```
用户: "帮我生成一个科幻风格美少女的提示词"
AI: [使用 sd_prompt_generator 提示模板]

结果:
🎨 正向提示词: "sci-fi anime girl, cyberpunk style, neon lighting..."
❌ 负向提示词: "realistic, photography, 3d render..."
⚙️ 推荐参数: Sampler: DPM++ 2M Karras, Steps: 25-30, CFG: 7-8
```

## 🚀 启动步骤

### 1. **重启 Cursor IDE**
- 完全关闭 Cursor
- 等待 5 秒
- 重新启动

### 2. **验证连接**
在 Cursor 中发送消息：
```
"请检查 SD Inspector 功能是否可用"
```

AI 应该能够访问和使用 SD 分析工具。

### 3. **测试功能**
上传一张 SD 生成的图片，看 AI 是否会自动分析。

## 🔧 故障排除

### ❗ 如果 AI 无法使用 SD 工具

1. **检查服务器状态**
   ```bash
   cd D:\mcp2d
   python test_sd_inspector.py
   ```

2. **手动启动服务器**
   ```bash
   python run_server.py
   ```

3. **重新加载 MCP 配置**
   - 重启 Cursor
   - 检查 MCP 连接状态

## 🎉 功能确认

✅ **配置已更新**: 服务器名称改为 `fastmcp-sd-inspector`
✅ **工具已集成**: 3个分析工具 + 2个资源 + 2个提示模板
✅ **自动调用**: AI 收到图片时会自动使用相应工具
✅ **智能解读**: 提供专业的分析报告和建议

**🎊 现在您可以享受强大的 SD 图片分析功能了！** 