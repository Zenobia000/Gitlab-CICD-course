"""
🧪 單元測試檔案
演示如何在 CI pipeline 中執行測試
"""

import pytest
import json
from app import app, add_numbers


@pytest.fixture
def client():
    """測試客戶端"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


def test_hello_world(client):
    """測試主頁面"""
    response = client.get('/')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert '歡迎來到 CI/CD 學習專案' in data['message']
    assert 'timestamp' in data
    assert 'version' in data
    assert 'environment' in data


def test_health_check(client):
    """測試健康檢查"""
    response = client.get('/health')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert data['status'] == 'healthy'


def test_app_info(client):
    """測試應用程式資訊"""
    response = client.get('/api/info')
    assert response.status_code == 200

    data = json.loads(response.data)
    assert data['app_name'] == 'CICD Learning App'
    assert data['version'] == '1.0.0'


def test_add_numbers():
    """測試加法函數"""
    assert add_numbers(2, 3) == 5
    assert add_numbers(-1, 1) == 0
    assert add_numbers(0, 0) == 0


if __name__ == '__main__':
    pytest.main(['-v', '--cov=app', '--cov-report=html'])
