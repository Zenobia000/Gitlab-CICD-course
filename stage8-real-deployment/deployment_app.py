#!/usr/bin/env python3
"""
🚀 Stage 8 - 真實部署應用程式
模擬企業級 Web 應用程式，包含健康檢查、版本資訊等
"""

import os
import time
import json
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string

# 建立 Flask 應用程式
app = Flask(__name__)

# 配置設定
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['ENVIRONMENT'] = os.environ.get('ENVIRONMENT', 'development')
app.config['DATABASE_URL'] = os.environ.get('DATABASE_URL', 'sqlite:///app.db')

# 應用程式啟動時間
START_TIME = datetime.now()

# 🏠 首頁
@app.route('/')
def home():
    """首頁 - 顯示應用程式資訊"""
    
    template = """
<!DOCTYPE html>
<html>
<head>
    <title>🚀 CI/CD Learning App</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #333; }
        .info-card { background: #f8f9fa; padding: 20px; margin: 20px 0; border-radius: 8px; border-left: 4px solid #007bff; }
        .status { display: inline-block; padding: 5px 15px; border-radius: 20px; color: white; }
        .prod { background: #28a745; }
        .staging { background: #ffc107; color: #212529; }
        .dev { background: #17a2b8; }
        .metric { display: inline-block; margin: 10px 20px 10px 0; }
        .version { font-family: monospace; background: #e9ecef; padding: 5px 10px; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 CI/CD Learning Application</h1>
            <p>企業級部署流程展示</p>
        </div>
        
        <div class="info-card">
            <h3>📋 應用程式資訊</h3>
            <div class="metric">
                <strong>環境：</strong>
                <span class="status {{ env_class }}">{{ environment.upper() }}</span>
            </div>
            <div class="metric">
                <strong>版本：</strong>
                <span class="version">{{ version }}</span>
            </div>
            <div class="metric">
                <strong>啟動時間：</strong>
                {{ start_time }}
            </div>
            <div class="metric">
                <strong>運行時間：</strong>
                {{ uptime }}
            </div>
        </div>
        
        <div class="info-card">
            <h3>🔗 API 端點</h3>
            <ul>
                <li><a href="/health">🏥 健康檢查</a> - <code>/health</code></li>
                <li><a href="/api/status">📊 系統狀態</a> - <code>/api/status</code></li>
                <li><a href="/api/version">🏷️ 版本資訊</a> - <code>/api/version</code></li>
                <li><a href="/api/metrics">📈 應用程式指標</a> - <code>/api/metrics</code></li>
            </ul>
        </div>
        
        <div class="info-card">
            <h3>🌍 部署資訊</h3>
            <p><strong>資料庫：</strong> {{ database_url }}</p>
            <p><strong>主機名稱：</strong> {{ hostname }}</p>
            <p><strong>Python 版本：</strong> {{ python_version }}</p>
        </div>
    </div>
</body>
</html>
    """
    
    # 計算運行時間
    uptime = datetime.now() - START_TIME
    uptime_str = f"{uptime.days} 天 {uptime.seconds // 3600} 小時 {(uptime.seconds % 3600) // 60} 分鐘"
    
    # 環境樣式
    env_class_map = {
        'production': 'prod',
        'staging': 'staging', 
        'development': 'dev'
    }
    
    return render_template_string(template,
        environment=app.config['ENVIRONMENT'],
        env_class=env_class_map.get(app.config['ENVIRONMENT'], 'dev'),
        version=os.environ.get('CI_COMMIT_SHA', 'dev-local')[:8],
        start_time=START_TIME.strftime('%Y-%m-%d %H:%M:%S'),
        uptime=uptime_str,
        database_url=app.config['DATABASE_URL'].replace(os.environ.get('DB_PASSWORD', ''), '***') if 'DB_PASSWORD' in os.environ else app.config['DATABASE_URL'],
        hostname=os.environ.get('HOSTNAME', 'localhost'),
        python_version=os.environ.get('PYTHON_VERSION', 'Unknown')
    )

# 🏥 健康檢查端點
@app.route('/health')
def health_check():
    """健康檢查 - 用於 Docker 健康檢查和負載均衡器"""
    
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'environment': app.config['ENVIRONMENT'],
        'version': os.environ.get('CI_COMMIT_SHA', 'dev-local')[:8],
        'uptime_seconds': (datetime.now() - START_TIME).total_seconds(),
        'checks': {
            'database': 'ok',  # 在真實應用中會檢查資料庫連線
            'memory': 'ok',    # 記憶體使用狀況
            'disk': 'ok'       # 磁碟空間
        }
    }
    
    return jsonify(health_status), 200

# 📊 系統狀態
@app.route('/api/status')
def system_status():
    """系統狀態 - 詳細的系統資訊"""
    
    status_info = {
        'application': {
            'name': 'ci-cd-learning-app',
            'version': os.environ.get('CI_COMMIT_SHA', 'dev-local')[:8],
            'environment': app.config['ENVIRONMENT'],
            'start_time': START_TIME.isoformat(),
            'uptime_seconds': (datetime.now() - START_TIME).total_seconds()
        },
        'system': {
            'hostname': os.environ.get('HOSTNAME', 'localhost'),
            'python_version': os.environ.get('PYTHON_VERSION', 'Unknown'),
            'platform': os.name
        },
        'configuration': {
            'database_url': app.config['DATABASE_URL'].split('@')[-1] if '@' in app.config['DATABASE_URL'] else app.config['DATABASE_URL'],
            'debug_mode': app.debug
        },
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify(status_info)

# 🏷️ 版本資訊
@app.route('/api/version')
def version_info():
    """版本資訊 - Git 和建置資訊"""
    
    version_data = {
        'version': os.environ.get('CI_COMMIT_SHA', 'dev-local'),
        'short_version': os.environ.get('CI_COMMIT_SHA', 'dev-local')[:8],
        'branch': os.environ.get('CI_COMMIT_REF_NAME', 'unknown'),
        'commit_message': os.environ.get('CI_COMMIT_MESSAGE', 'Local development'),
        'build_time': os.environ.get('CI_PIPELINE_CREATED_AT', START_TIME.isoformat()),
        'pipeline_id': os.environ.get('CI_PIPELINE_ID', 'local'),
        'job_id': os.environ.get('CI_JOB_ID', 'local'),
        'environment': app.config['ENVIRONMENT']
    }
    
    return jsonify(version_data)

# 📈 應用程式指標
@app.route('/api/metrics')
def app_metrics():
    """應用程式指標 - 用於監控和告警"""
    
    metrics = {
        'uptime_seconds': (datetime.now() - START_TIME).total_seconds(),
        'memory_usage_mb': 128,  # 模擬記憶體使用
        'cpu_usage_percent': 15.5,  # 模擬 CPU 使用率
        'request_count': 1234,  # 模擬請求數量
        'error_count': 5,  # 模擬錯誤數量
        'response_time_ms': {
            'avg': 45.2,
            'p95': 89.1,
            'p99': 156.7
        },
        'database_connections': {
            'active': 8,
            'idle': 12,
            'max': 20
        },
        'environment': app.config['ENVIRONMENT'],
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify(metrics)

# 🧪 測試端點 (僅開發/測試環境)
@app.route('/api/test')
def test_endpoint():
    """測試端點 - 僅在非生產環境可用"""
    
    if app.config['ENVIRONMENT'] == 'production':
        return jsonify({'error': 'Test endpoint not available in production'}), 403
    
    return jsonify({
        'message': 'Test endpoint is working!',
        'environment': app.config['ENVIRONMENT'],
        'timestamp': datetime.now().isoformat(),
        'test_data': {
            'database_test': 'pass',
            'cache_test': 'pass',
            'api_test': 'pass'
        }
    })

# 🚫 錯誤處理
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found', 'status': 404}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error', 'status': 500}), 500

if __name__ == '__main__':
    # 設定 host 和 port
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = app.config['ENVIRONMENT'] != 'production'
    
    print(f"🚀 啟動 CI/CD Learning App")
    print(f"   環境: {app.config['ENVIRONMENT']}")
    print(f"   地址: http://{host}:{port}")
    print(f"   除錯模式: {debug}")
    print(f"   啟動時間: {START_TIME}")
    
    app.run(host=host, port=port, debug=debug)
