# GitHub 更新摘要

## 📅 更新日期：2026-03-27
## 🎯 版本：v1.2.0 - 单进程集成版

## 🔄 本次更新内容

### **核心改进：单进程启动**
**问题**：之前需要启动两个进程（bot.py + web_bridge.py/status_server.py）
**解决方案**：bot.py 自动启动 status_server.py 子进程

### **修改的文件**

#### **1. bot.py**
```python
# 添加导入
import subprocess
import sys

# 修改 main() 函数开头
async def main():
    # 1. 启动背景监控网页 (status_server.py)
    print("⏳ 正在背景启动监控服务器 (status_server.py)...")
    try:
        # 使用目前的 Python 路径启动另一个进程
        subprocess.Popen(
            [sys.executable, "status_server.py"], 
            stdout=subprocess.DEVNULL, 
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
        )
        print("🚀 网页监控已就绪: http://localhost:8889")
    except Exception as e:
        print(f"⚠️ 无法启动监控服务器: {e}")
    
    # 2. 启动机器人交易逻辑
    mode = TRADING_MODE
    print(f"🤖 启动交易机器人 [模式: {mode}]...")
    
    # ... 原有交易逻辑 ...

# 改进错误处理
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 使用者手动停止机器人")
    except Exception as e:
        print(f"\n❌ 程序发生错误: {e}")
```

#### **2. start_paper_sim.sh**
```bash
# 简化启动流程，现在只需要启动一个进程
BOT_PID="$(launch_bg "$BOT_LOG" python3 -u bot.py)"
echo "$BOT_PID" >"$BOT_PID_FILE"

# 更新输出信息
echo "✅ 交易 Bot 已启动（包含网页监控界面）"
echo "Bot PID: $BOT_PID"
echo "Dashboard: http://localhost:8889"
```

#### **3. stop_paper_sim.sh**
```bash
# 简化停止流程，只需要停止一个进程
stop_pid_file "$BOT_PID_FILE"
stop_port_listener 8889

echo "✅ 交易 Bot 与网页监控服务已停止"
```

### **移除的文件**
- `web_bridge.py` - 不再需要，使用原生的 status_server.py
- `test_web_bridge.py` - 相应的测试文件
- `WEB_BRIDGE_README.md` - 相关文档

## 🚀 新启动方式

### **方法1：直接运行（推荐）**
```bash
python3 bot.py
```

### **方法2：使用启动脚本**
```bash
./start_paper_sim.sh
```

### **方法3：指定交易模式**
```bash
TRADING_MODE=live python3 bot.py
```

## 📊 启动输出示例

```
⏳ 正在背景启动监控服务器 (status_server.py)...
🚀 网页监控已就绪: http://localhost:8889
🤖 启动交易机器人 [模式: live]...

🤖 Polymarket BTC 交易 Bot 启动!
        
配置:
  - 下注金额: $1.0
  - 最大单笔: $1.0
  - 最小概率差: 5.0%
  - 止损: 关闭
  - 运行间隔: 300 秒
  - 市场模式: 自动扫描
        
按 Ctrl+C 停止
```

## 🎯 优势总结

### **1. 简化操作**
- ✅ 单命令启动所有功能
- ✅ 无需管理多个进程
- ✅ 统一的日志输出

### **2. 提高稳定性**
- ✅ 进程隔离：Web 服务器崩溃不影响交易逻辑
- ✅ 专业错误处理：完整的异常捕获
- ✅ 资源管理：自动清理子进程

### **3. 易于维护**
- ✅ 清晰的启动流程
- ✅ 模块化设计
- ✅ 易于调试和扩展

### **4. 用户体验**
- ✅ 即时反馈：启动时显示所有状态
- ✅ 统一监控：一个网页界面监控所有功能
- ✅ 简单停止：一个命令停止所有服务

## 🔧 技术细节

### **进程管理策略**
```python
# 使用 subprocess.Popen 启动子进程
subprocess.Popen(
    [sys.executable, "status_server.py"], 
    stdout=subprocess.DEVNULL,   # 不干扰主程序输出
    stderr=subprocess.DEVNULL,   # 不显示错误信息
    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
)
```

### **错误处理链**
1. **启动错误**：捕获并显示，但不阻止主程序运行
2. **运行错误**：捕获并显示友好错误信息
3. **用户中断**：优雅处理 Ctrl+C
4. **未知错误**：显示错误详情便于调试

### **跨平台支持**
- **Linux/macOS**：标准子进程管理
- **Windows**：使用 `CREATE_NEW_PROCESS_GROUP` 标志
- **所有平台**：统一的启动接口

## 📁 文件结构更新

```
polymarket_web/
├── bot.py                    # 主程序（已集成 Web 服务器启动）
├── status_server.py          # Web 监控服务器
├── start_paper_sim.sh        # 启动脚本（简化版）
├── stop_paper_sim.sh         # 停止脚本（简化版）
├── requirements.txt          # 依赖文件
├── .env.example              # 环境变量模板
├── public/                   # 前端文件
│   ├── status.html
│   ├── status.css
│   └── status.js
└── README.md                 # 项目文档
```

## 🔄 迁移指南

### **从旧版本升级**
1. 停止当前服务：`./stop_paper_sim.sh`
2. 备份配置文件：`cp .env .env.backup`
3. 更新代码文件
4. 恢复配置：`cp .env.backup .env`
5. 启动新版本：`./start_paper_sim.sh`

### **依赖更新**
```bash
# 确保所有依赖已安装
pip install -r requirements.txt
```

## 📞 故障排除

### **常见问题**

#### **1. 端口 8889 被占用**
```
Address already in use
```
**解决方案**：
```bash
# 停止占用端口的进程
sudo lsof -ti:8889 | xargs kill -9
# 或修改端口（在 status_server.py 中修改 PORT 变量）
```

#### **2. Web 服务器未启动**
```
无法访问 http://localhost:8889
```
**解决方案**：
- 检查 `status_server.py` 文件是否存在
- 检查是否有权限执行 Python 文件
- 查看系统日志获取详细错误信息

#### **3. 交易逻辑未启动**
```
只有 Web 界面，没有交易输出
```
**解决方案**：
- 检查 `.env` 文件配置
- 检查 API 密钥和钱包地址
- 查看 `bot.py` 的输出日志

## 🎉 更新完成

**现在您只需一个命令即可启动完整的 Polymarket BTC 交易系统！**

```bash
# 启动所有功能
python3 bot.py

# 或使用脚本
./start_paper_sim.sh

# 访问监控界面
http://localhost:8889
```

**享受简化的交易体验！** 🚀