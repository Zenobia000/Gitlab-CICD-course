"""
🐍 簡單的 Python Web 應用程式
用於 CI/CD 學習演示
"""

from flask import Flask, jsonify
import os
import datetime

app = Flask(__name__)


@app.route('/')
def hello_world():
    """主頁面 - 返回歡迎訊息"""
    return jsonify({
        'message': '🚀 歡迎來到 CI/CD 學習專案!',
        'timestamp': datetime.datetime.now().isoformat(),
        'environment': os.getenv('ENVIRONMENT', 'development'),
        'version': '1.0.0'
    })


@app.route('/api/info')
def app_info():
    """應用程式資訊"""
    return jsonify({
        'app_name': 'CICD Learning App',
        'version': '1.0.0',
        'python_version': '3.x',
        'description': '用於學習 GitLab CI/CD 的範例應用程式'
    })


@app.route('/health')
def health_check():
    """健康檢查端點"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.datetime.now().isoformat()
    })


def add_numbers(a, b):
    """簡單的加法函數 - 用於單元測試演示"""
    return a + b


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)