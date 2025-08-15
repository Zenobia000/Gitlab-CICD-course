#!/usr/bin/env python3
"""
🧪 Stage 8 - 真實部署應用程式測試
測試所有 API 端點和部署相關功能
"""

import json
import pytest
from deployment_app import app

@pytest.fixture
def client():
    """建立測試客戶端"""
    app.config['TESTING'] = True
    app.config['ENVIRONMENT'] = 'testing'
    with app.test_client() as client:
        yield client

@pytest.fixture
def app_context():
    """應用程式上下文"""
    with app.app_context():
        yield app

class TestDeploymentApp:
    """部署應用程式測試類別"""

    def test_home_page(self, client):
        """測試首頁"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'CI/CD Learning Application' in response.data
        assert b'企業級部署流程展示' in response.data

    def test_health_check(self, client):
        """測試健康檢查端點"""
        response = client.get('/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'timestamp' in data
        assert 'environment' in data
        assert 'version' in data
        assert 'uptime_seconds' in data
        assert 'checks' in data
        
        # 檢查健康檢查項目
        checks = data['checks']
        assert checks['database'] == 'ok'
        assert checks['memory'] == 'ok'
        assert checks['disk'] == 'ok'

    def test_system_status(self, client):
        """測試系統狀態端點"""
        response = client.get('/api/status')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'application' in data
        assert 'system' in data
        assert 'configuration' in data
        assert 'timestamp' in data
        
        # 檢查應用程式資訊
        app_info = data['application']
        assert app_info['name'] == 'ci-cd-learning-app'
        assert 'version' in app_info
        assert app_info['environment'] == 'testing'

    def test_version_info(self, client):
        """測試版本資訊端點"""
        response = client.get('/api/version')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'version' in data
        assert 'short_version' in data
        assert 'branch' in data
        assert 'environment' in data
        assert data['environment'] == 'testing'

    def test_app_metrics(self, client):
        """測試應用程式指標端點"""
        response = client.get('/api/metrics')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'uptime_seconds' in data
        assert 'memory_usage_mb' in data
        assert 'cpu_usage_percent' in data
        assert 'request_count' in data
        assert 'error_count' in data
        assert 'response_time_ms' in data
        assert 'database_connections' in data
        assert data['environment'] == 'testing'
        
        # 檢查回應時間指標
        response_time = data['response_time_ms']
        assert 'avg' in response_time
        assert 'p95' in response_time
        assert 'p99' in response_time

    def test_test_endpoint_in_testing(self, client):
        """測試測試端點在測試環境中可用"""
        response = client.get('/api/test')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['message'] == 'Test endpoint is working!'
        assert data['environment'] == 'testing'
        assert 'test_data' in data
        
        test_data = data['test_data']
        assert test_data['database_test'] == 'pass'
        assert test_data['cache_test'] == 'pass'
        assert test_data['api_test'] == 'pass'

    def test_test_endpoint_in_production(self, client):
        """測試測試端點在生產環境中不可用"""
        # 暫時設定為生產環境
        original_env = app.config['ENVIRONMENT']
        app.config['ENVIRONMENT'] = 'production'
        
        try:
            response = client.get('/api/test')
            assert response.status_code == 403
            
            data = json.loads(response.data)
            assert data['error'] == 'Test endpoint not available in production'
        finally:
            # 恢復原始環境設定
            app.config['ENVIRONMENT'] = original_env

    def test_404_error_handler(self, client):
        """測試 404 錯誤處理"""
        response = client.get('/nonexistent-endpoint')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['error'] == 'Not found'
        assert data['status'] == 404

    def test_home_page_environment_display(self, client):
        """測試首頁環境顯示"""
        response = client.get('/')
        assert response.status_code == 200
        
        # 檢查測試環境是否正確顯示
        assert b'TESTING' in response.data.upper()

class TestDeploymentConfiguration:
    """部署配置測試"""

    def test_app_configuration(self, app_context):
        """測試應用程式配置"""
        assert app.config['TESTING'] == True
        assert app.config['ENVIRONMENT'] == 'testing'
        assert 'SECRET_KEY' in app.config
        assert 'DATABASE_URL' in app.config

    def test_environment_variables(self, app_context):
        """測試環境變數處理"""
        # 這些測試確保應用程式正確處理環境變數
        assert app.config['ENVIRONMENT'] is not None
        assert app.config['DATABASE_URL'] is not None

class TestAPIResponseFormat:
    """API 回應格式測試"""

    def test_json_response_headers(self, client):
        """測試 JSON 回應標頭"""
        endpoints = ['/health', '/api/status', '/api/version', '/api/metrics']
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            assert response.status_code == 200
            assert response.content_type == 'application/json'

    def test_all_endpoints_return_timestamp(self, client):
        """測試所有端點都回傳時間戳記"""
        endpoints = ['/health', '/api/status', '/api/version', '/api/metrics']
        
        for endpoint in endpoints:
            response = client.get(endpoint)
            data = json.loads(response.data)
            assert 'timestamp' in data

class TestHealthCheckDetails:
    """健康檢查詳細測試"""

    def test_health_check_response_structure(self, client):
        """測試健康檢查回應結構"""
        response = client.get('/health')
        data = json.loads(response.data)
        
        # 必要欄位檢查
        required_fields = ['status', 'timestamp', 'environment', 'version', 'uptime_seconds', 'checks']
        for field in required_fields:
            assert field in data, f"Missing required field: {field}"

    def test_health_check_uptime(self, client):
        """測試健康檢查運行時間"""
        response = client.get('/health')
        data = json.loads(response.data)
        
        assert isinstance(data['uptime_seconds'], (int, float))
        assert data['uptime_seconds'] >= 0

if __name__ == '__main__':
    # 執行測試
    pytest.main([__file__, '-v', '--cov=deployment_app'])


