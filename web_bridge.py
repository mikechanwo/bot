from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import json
import os

app = Flask(__name__, static_folder='public', static_url_path='')
CORS(app)

@app.route('/')
def index():
    return send_from_directory('public', 'status.html')

# 統一處理 API 請求
@app.route('/api/<path:endpoint>')
def api_handler(endpoint):
    # 根據前端請求的端點名稱選擇正確的 JSON 檔案
    file_map = {
        'config': 'trading_control.json',
        'control': 'trading_control.json',
        'btc': 'bot_status.json',
        'balance': 'paper_trade_state.json',
        'trades': 'paper_trade_state.json',
        'positions': 'paper_trade_state.json',
        'ai-decisions': 'decision_signal.json',
        'decision-signal': 'decision_signal.json',
        'real-balance': 'paper_trade_state.json'  # 暫時使用 paper_trade_state.json
    }
    
    filename = file_map.get(endpoint, 'bot_status.json')
    
    try:
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 特殊處理不同端點的數據格式
            if endpoint in ['trades', 'positions'] and isinstance(data, dict):
                # 前端預期是 list
                return jsonify(data.get(endpoint, []))
            elif endpoint == 'control':
                # 控制端點返回 trading_enabled 狀態
                return jsonify({"trading_enabled": data.get("trading_enabled", True)})
            elif endpoint == 'config':
                # 配置端點返回完整的 trading_control.json
                return jsonify(data)
            elif endpoint == 'real-balance':
                # 真實餘額端點，從 paper_trade_state.json 中提取
                if isinstance(data, dict) and 'summary' in data:
                    return jsonify({
                        "balance": data['summary'].get('ending_balance', 0),
                        "cash": data['summary'].get('cash_balance', 0)
                    })
                else:
                    return jsonify({"balance": 0, "cash": 0})
            
            return jsonify(data)
        else:
            return jsonify({"error": f"File {filename} not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 兼容舊的 /status-json 路徑
@app.route('/status-json')
def status_json():
    return api_handler('btc')

if __name__ == '__main__':
    app.run(port=8889, debug=True)