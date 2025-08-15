#!/usr/bin/env python3
"""
🧪 Stage 3 - 配置應用程式測試
學習目標：環境變數測試、配置驗證、多環境測試策略
"""

import os
import pytest
import json
from unittest.mock import patch
from config_app import ConfigManager, get_system_info, test_configuration


class TestConfigManager:
    """配置管理器測試"""

    def test_default_config(self):
        """測試預設配置"""
        with patch.dict(os.environ, {}, clear=True):
            config_manager = ConfigManager()
            
            assert config_manager.environment == 'development'
            assert config_manager.get('app_name') == 'config-app'
            assert config_manager.get('app_version') == '1.0.0'
            assert config_manager.get('debug') is False

    def test_environment_specific_config(self):
        """測試環境特定配置"""
        test_env_vars = {
            'ENVIRONMENT': 'staging',
            'APP_NAME': 'test-app',
            'APP_VERSION': '2.0.0',
            'DEBUG': 'true',
            'API_KEY': 'test-api-key-123'
        }
        
        with patch.dict(os.environ, test_env_vars, clear=True):
            config_manager = ConfigManager()
            
            assert config_manager.environment == 'staging'
            assert config_manager.get('app_name') == 'test-app'
            assert config_manager.get('app_version') == '2.0.0'
            assert config_manager.get('debug') is True
            assert config_manager.get('api_key') == 'test-api-key-123'

    def test_development_environment(self):
        """測試開發環境配置"""
        with patch.dict(os.environ, {'ENVIRONMENT': 'development'}, clear=True):
            config_manager = ConfigManager()
            
            assert config_manager.get('log_level') == 'DEBUG'
            assert config_manager.get('cache_timeout') == 300
            assert 'sqlite' in config_manager.get('database_url')

    def test_staging_environment(self):
        """測試測試環境配置"""
        env_vars = {
            'ENVIRONMENT': 'staging',
            'API_KEY': 'staging-key-123'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config_manager = ConfigManager()
            
            assert config_manager.get('log_level') == 'INFO'
            assert config_manager.get('cache_timeout') == 600
            assert config_manager.get('api_key') == 'staging-key-123'

    def test_production_environment(self):
        """測試生產環境配置"""
        env_vars = {
            'ENVIRONMENT': 'production',
            'API_KEY': 'prod-key-456'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config_manager = ConfigManager()
            
            assert config_manager.get('log_level') == 'WARNING'
            assert config_manager.get('cache_timeout') == 3600
            assert config_manager.get('api_key') == 'prod-key-456'

    def test_config_validation_success(self):
        """測試配置驗證成功案例"""
        env_vars = {
            'APP_NAME': 'valid-app',
            'APP_VERSION': '1.0.0',
            'ENVIRONMENT': 'development'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            config_manager = ConfigManager()
            validation = config_manager.validate_config()
            
            assert validation['valid'] is True
            assert len(validation['missing_keys']) == 0
            assert validation['environment'] == 'development'

    def test_config_validation_failure(self):
        """測試配置驗證失敗案例"""
        with patch.dict(os.environ, {}, clear=True):
            config_manager = ConfigManager()
            
            # 移除必要配置
            config_manager.config['app_name'] = None
            config_manager.config['app_version'] = None
            
            validation = config_manager.validate_config()
            
            assert validation['valid'] is False
            assert 'app_name' in validation['missing_keys']
            assert 'app_version' in validation['missing_keys']

    def test_get_method(self):
        """測試 get 方法"""
        config_manager = ConfigManager()
        
        # 測試存在的配置
        app_name = config_manager.get('app_name')
        assert app_name is not None
        
        # 測試不存在的配置
        non_existent = config_manager.get('non_existent_key', 'default_value')
        assert non_existent == 'default_value'

    def test_get_all_method(self):
        """測試 get_all 方法"""
        config_manager = ConfigManager()
        all_config = config_manager.get_all()
        
        assert isinstance(all_config, dict)
        assert 'app_name' in all_config
        assert 'app_version' in all_config
        assert 'environment' in all_config


class TestSystemInfo:
    """系統資訊測試"""

    def test_get_system_info_basic(self):
        """測試基本系統資訊"""
        system_info = get_system_info()
        
        assert 'timestamp' in system_info
        assert 'python_executable' in system_info
        assert 'working_directory' in system_info
        assert 'environment_variables_count' in system_info
        assert 'ci_environment' in system_info

    def test_get_system_info_with_ci(self):
        """測試包含 CI 資訊的系統資訊"""
        ci_env_vars = {
            'CI_PROJECT_NAME': 'test-project',
            'CI_COMMIT_BRANCH': 'main',
            'CI_COMMIT_SHA': 'abc123def456',
            'CI_PIPELINE_ID': '12345',
            'CI_JOB_NAME': 'test_job'
        }
        
        with patch.dict(os.environ, ci_env_vars, clear=True):
            system_info = get_system_info()
            
            assert system_info['ci_environment'] is True
            assert 'ci_info' in system_info
            assert system_info['ci_info']['ci_project_name'] == 'test-project'
            assert system_info['ci_info']['ci_commit_branch'] == 'main'

    def test_get_system_info_without_ci(self):
        """測試沒有 CI 環境的系統資訊"""
        # 清除所有 CI 相關環境變數
        ci_vars_to_remove = [
            'CI_PROJECT_NAME', 'CI_COMMIT_BRANCH', 'CI_COMMIT_SHA',
            'CI_PIPELINE_ID', 'CI_JOB_NAME', 'CI_RUNNER_DESCRIPTION'
        ]
        
        current_env = os.environ.copy()
        for var in ci_vars_to_remove:
            current_env.pop(var, None)
        
        with patch.dict(os.environ, current_env, clear=True):
            system_info = get_system_info()
            
            assert system_info['ci_environment'] is False
            assert system_info['ci_info'] == {}


class TestConfigIntegration:
    """整合測試"""

    def test_full_configuration_flow(self):
        """測試完整的配置流程"""
        env_vars = {
            'ENVIRONMENT': 'staging',
            'APP_NAME': 'integration-test-app',
            'APP_VERSION': '3.0.0',
            'DEBUG': 'false',
            'API_KEY': 'integration-test-key',
            'DATABASE_URL': 'postgresql://test',
            'CI_PROJECT_NAME': 'test-integration',
            'CI_COMMIT_BRANCH': 'feature/integration'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            # 建立配置管理器
            config_manager = ConfigManager()
            
            # 驗證配置
            validation = config_manager.validate_config()
            assert validation['valid'] is True
            
            # 檢查環境特定配置
            assert config_manager.get('api_key') == 'integration-test-key'
            assert config_manager.get('log_level') == 'INFO'
            
            # 檢查系統資訊
            system_info = get_system_info()
            assert system_info['ci_environment'] is True
            assert system_info['ci_info']['ci_project_name'] == 'test-integration'

    def test_configuration_report_generation(self):
        """測試配置報告生成"""
        from config_app import create_config_report
        
        env_vars = {
            'APP_NAME': 'report-test-app',
            'APP_VERSION': '1.5.0',
            'ENVIRONMENT': 'development'
        }
        
        with patch.dict(os.environ, env_vars, clear=True):
            report_json = create_config_report()
            report = json.loads(report_json)
            
            assert 'report_timestamp' in report
            assert 'environment' in report
            assert 'validation' in report
            assert 'system_info' in report
            assert 'configuration_summary' in report
            
            # 檢查配置摘要
            summary = report['configuration_summary']
            assert summary['app_info']['name'] == 'report-test-app'
            assert summary['app_info']['version'] == '1.5.0'


def test_environment_variables_isolation():
    """測試環境變數隔離"""
    # 第一個環境
    env1 = {'ENVIRONMENT': 'development', 'DEBUG': 'true'}
    with patch.dict(os.environ, env1, clear=True):
        config1 = ConfigManager()
        assert config1.get('debug') is True
        assert config1.get('log_level') == 'DEBUG'
    
    # 第二個環境
    env2 = {'ENVIRONMENT': 'production', 'DEBUG': 'false'}
    with patch.dict(os.environ, env2, clear=True):
        config2 = ConfigManager()
        assert config2.get('debug') is False
        assert config2.get('log_level') == 'WARNING'


if __name__ == "__main__":
    # 執行所有測試
    pytest.main([__file__, '-v', '--tb=short'])


