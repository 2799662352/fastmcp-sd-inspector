# Cursor MCP 连接故障排除指南

## 🚨 立即解决方案

### 方案 1: 使用 UV（推荐）
将以下内容复制到您的 Cursor MCP 配置文件中：

```json
{
  "mcpServers": {
    "fastmcp-demo": {
      "command": "C:\\Users\\27996\\.local\\bin\\uv.exe",
      "args": [
        "run",
        "--directory",
        "D:\\mcp2d",
        "run_server.py"
      ]
    },
    "memory": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-memory"]
    },
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "D:\\mcp2d"]
    }
  }
}
```

### 方案 2: 使用虚拟环境 Python（备选）
如果 UV 不工作，尝试：

```json
{
  "mcpServers": {
    "fastmcp-demo": {
      "command": "D:\\mcp2d\\.venv\\Scripts\\python.exe",
      "args": [
        "D:\\mcp2d\\run_server.py"
      ],
      "cwd": "D:\\mcp2d",
      "env": {
        "PYTHONPATH": "D:\\mcp2d"
      }
    }
  }
}
```

### 方案 3: 使用系统 Python
```json
{
  "mcpServers": {
    "fastmcp-demo": {
      "command": "python",
      "args": [
        "D:\\mcp2d\\run_server.py"
      ],
      "cwd": "D:\\mcp2d",
      "env": {
        "PYTHONPATH": "D:\\mcp2d"
      }
    }
  }
}
```

## 🔧 解决步骤

### 步骤 1: 选择配置文件
我已经为您创建了多个配置文件：
- `mcp_config_clean.json` - 使用 UV（推荐）
- `mcp_config_venv.json` - 使用虚拟环境 Python
- `mcp_config_python.json` - 使用系统 Python

### 步骤 2: 更新 Cursor 配置
1. 打开 Cursor 设置 (Ctrl+,)
2. 搜索 "MCP"
3. 将配置文件路径指向 `mcp_config_clean.json`
4. 或者直接复制上面的 JSON 内容

### 步骤 3: 重启 Cursor
**这是最重要的步骤！**
1. 完全关闭 Cursor
2. 等待 3-5 秒
3. 重新启动 Cursor

## ✅ 验证服务器工作

在重启 Cursor 之前，确认服务器可以正常启动：

```bash
# 使用 UV（推荐）
C:\Users\27996\.local\bin\uv.exe run --directory D:\mcp2d run_server.py

# 或使用虚拟环境 Python
.venv\Scripts\python.exe run_server.py
```

应该看到：
```
🚀 启动 FastMCP 2.0 官方标准服务器...
📋 服务器名称: FastMCP Official Demo Server
🔧 工具数量: 8
📚 资源数量: 6
💬 提示数量: 4
INFO Starting MCP server with transport 'stdio'
```

## 🎯 成功指标

连接成功后，您应该看到：
- ✅ fastmcp-demo 显示绿色状态
- ✅ "No tools available" 消失
- ✅ 可以使用 FastMCP 的 8 个工具

## 🆘 如果仍然失败

1. 检查 UV 路径：`where.exe uv`
2. 检查 Python 版本：`python --version`（需要 3.10+）
3. 检查 FastMCP 安装：`pip list | findstr fastmcp`
4. 检查路径是否正确（注意双反斜杠）
5. 尝试不同的配置文件

---

**重要提醒**: 配置更改后必须重启 Cursor！ 