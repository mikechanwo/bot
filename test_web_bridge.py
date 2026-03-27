#!/usr/bin/env python3
import subprocess
import time
import requests
import json

# 启动 web_bridge
print("启动 web_bridge.py...")
proc = subprocess.Popen(["python3", "web_bridge.py"], 
                       stdout=subprocess.PIPE, 
                       stderr=subprocess.PIPE)

# 等待服务器启动
time.sleep(3)

# 测试所有端点
endpoints = ['btc', 'control', 'config', 'ai-decisions', 'decision-signal', 'balance', 'real-balance']

for endpoint in endpoints:
    try:
        url = f"http://localhost:8889/api/{endpoint}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ /api/{endpoint}: 成功 (数据长度: {len(str(data))})")
        else:
            print(f"❌ /api/{endpoint}: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ /api/{endpoint}: {e}")

# 测试旧路径兼容性
try:
    response = requests.get("http://localhost:8889/status-json", timeout=5)
    if response.status_code == 200:
        print("✅ /status-json: 成功 (兼容旧路径)")
    else:
        print(f"❌ /status-json: HTTP {response.status_code}")
except Exception as e:
    print(f"❌ /status-json: {e}")

# 测试主页
try:
    response = requests.get("http://localhost:8889/", timeout=5)
    if response.status_code == 200:
        print("✅ /: 主页成功")
    else:
        print(f"❌ /: HTTP {response.status_code}")
except Exception as e:
    print(f"❌ /: {e}")

# 停止服务器
proc.terminate()
proc.wait()
print("\n测试完成。")