# Web Bridge - 轻量级监控界面

## 🎯 概述

`web_bridge.py` 是一个轻量级的 Flask Web 服务器，用于提供 Polymarket BTC 交易 Bot 的监控界面。它替代了之前复杂的 `status_server.py`，提供更简单、更可靠的 API 服务。

## 🚀 快速开始

### **安装依赖**
```bash
pip install -r requirements.txt
```

### **启动 Web Bridge**
```bash
# 直接启动
python3 web_bridge.py

# 或通过启动脚本（推荐）
./start_paper_sim.sh
```

### **访问监控界面**
打开浏览器访问：`http://localhost:8889`

## 📡 API 端点

### **主要端点**

| 端点 | 描述 | 返回数据 |
|------|------|----------|
| `/api/btc` | Bot 状态和 BTC 数据 | `bot_status.json` |
| `/api/control` | 交易控制状态 | `trading_control.json` |
| `/api/config` | 配置信息 | `trading_control.json` |
| `/api/ai-decisions` | AI 决策历史 | `decision_signal.json` |
| `/api/decision-signal` | 当前决策信号 | `decision_signal.json` |
| `/api/balance` | 模拟交易余额 | `paper_trade_state.json` |
| `/api/real-balance` | 真实余额（开发中） | 模拟数据 |
| `/api/trades` | 交易记录 | `paper_trade_state.json` |
| `/api/positions` | 持仓信息 | `paper_trade_state.json` |

### **兼容性端点**
| 端点 | 描述 |
|------|------|
| `/status-json` | 兼容旧路径，重定向到 `/api/btc` |
| `/` | 主页，提供 `public/status.html` |

## 🏗️ 架构设计

### **文件结构**
```
polymarket_web/
├── web_bridge.py          # Flask Web 服务器
├── public/               # 前端文件
│   ├── status.html      # 主页面
│   ├── status.css       # 样式表
│   └── status.js        # 前端逻辑
├── bot_status.json      # Bot 状态数据
├── trading_control.json # 交易控制数据
├── paper_trade_state.json # 模拟交易数据
└── decision_signal.json # AI 决策数据
```

### **数据流**
```
前端 (status.html/js)
    ↓ HTTP 请求
Web Bridge (web_bridge.py)
    ↓ 文件读取
JSON 数据文件
    ↓ 数据更新
Bot (bot.py)
```

## 🔧 配置

### **环境变量**
```bash
# 在 .env 文件中配置
PORT=8889  # Web 服务器端口
```

### **Flask 配置**
```python
# web_bridge.py 中的配置
app = Flask(__name__, static_folder='public', static_url_path='')
CORS(app)  # 启用跨域支持
```

## 🛠️ 开发指南

### **添加新 API 端点**
1. 在 `file_map` 字典中添加映射：
```python
file_map = {
    'new-endpoint': 'data_file.json',
    # ...
}
```

2. 如果需要特殊处理，在 `api_handler` 函数中添加逻辑：
```python
elif endpoint == 'new-endpoint':
    # 特殊处理逻辑
    return jsonify(processed_data)
```

### **测试 API**
```bash
# 使用测试脚本
python3 test_web_bridge.py

# 手动测试
curl http://localhost:8889/api/btc
```

### **调试**
```python
# 启用调试模式
if __name__ == '__main__':
    app.run(port=8889, debug=True)
```

## 📊 监控和日志

### **访问日志**
Web Bridge 会输出访问日志到控制台：
```
127.0.0.1 - - [27/Mar/2026 09:35:09] "GET /api/btc HTTP/1.1" 200 -
```

### **错误处理**
- 文件不存在：返回 404 错误
- JSON 解析错误：返回 500 错误
- 其他异常：返回 500 错误并包含错误信息

### **性能监控**
```bash
# 检查服务器状态
ps aux | grep web_bridge.py

# 查看日志
tail -f .runtime/status_server.log
```

## 🔄 与旧版本对比

### **优势**
| 特性 | web_bridge.py | status_server.py |
|------|---------------|------------------|
| 代码复杂度 | 简单 (~50 行) | 复杂 (~700 行) |
| 依赖 | Flask + Flask-CORS | 标准库 HTTP 服务器 |
| 维护性 | 高 | 低 |
| 扩展性 | 高 | 低 |
| CORS 支持 | 内置 | 需要手动实现 |
| 错误处理 | 统一处理 | 分散处理 |

### **迁移指南**
1. 停止旧服务器：`./stop_paper_sim.sh`
2. 安装新依赖：`pip install Flask Flask-CORS`
3. 更新启动脚本：已自动更新
4. 启动新服务器：`./start_paper_sim.sh`

## 🚨 故障排除

### **常见问题**

#### **1. 端口被占用**
```
OSError: [Errno 98] Address already in use
```
**解决方案**：
```bash
# 停止占用端口的进程
sudo lsof -ti:8889 | xargs kill -9
# 或修改端口
PORT=8890 python3 web_bridge.py
```

#### **2. 模块未找到**
```
ModuleNotFoundError: No module named 'flask'
```
**解决方案**：
```bash
pip install Flask Flask-CORS
```

#### **3. 文件不存在**
```
{"error": "File bot_status.json not found"}
```
**解决方案**：
- 确保 Bot 正在运行并生成数据文件
- 检查文件权限

#### **4. CORS 错误**
```
Access-Control-Allow-Origin error
```
**解决方案**：
- `web_bridge.py` 已内置 CORS 支持
- 确保前端正确配置

## 🔮 未来改进

### **计划功能**
1. **WebSocket 支持**：实时数据推送
2. **身份验证**：API 密钥保护
3. **数据缓存**：减少文件读取
4. **性能监控**：请求统计和性能指标
5. **管理界面**：Bot 控制面板

### **优化方向**
- 添加 API 版本控制
- 实现数据验证
- 添加请求限流
- 支持 HTTPS

## 📞 支持

### **文档**
- [README.md](README.md) - 项目总览
- [UPDATE_NOTES.md](UPDATE_NOTES.md) - 更新说明
- [DEPLOY.md](DEPLOY.md) - 部署指南

### **问题反馈**
1. 检查日志文件：`.runtime/status_server.log`
2. 测试 API：`python3 test_web_bridge.py`
3. 提交 GitHub Issue

---

**Web Bridge 已就绪！** 🎉 现在您可以享受更简单、更可靠的监控界面了。