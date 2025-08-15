#!/usr/bin/env python3
"""
🐍 Stage 3 - 配置驅動的 Python 應用程式
學習目標：環境變數管理、多環境配置、配置驗證
"""

import os
import json
import datetime
from typing import Dict, Any, Optional


class ConfigManager:
    """配置管理器 - 處理不同環境的配置"""
    
    def __init__(self):
        self.environment = os.getenv('ENVIRONMENT', 'development')
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """載入環境特定的配置"""
        
        base_config = {
            'app_name': os.getenv('APP_NAME', 'config-app'),
            'app_version': os.getenv('APP_VERSION', '1.0.0'),
            'debug': os.getenv('DEBUG', 'false').lower() == 'true',
            'environment': self.environment,
            'python_version': os.getenv('PYTHON_VERSION', '3.x'),
        }
        
        # 環境特定配置
        env_configs = {
            'development': {
                'database_url': os.getenv('DATABASE_URL', 'sqlite:///dev.db'),
                'redis_url': os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
                'log_level': 'DEBUG',
                'cache_timeout': 300,
            },
            'staging': {
                'database_url': os.getenv('DATABASE_URL', 'postgresql://staging'),
                'redis_url': os.getenv('REDIS_URL', 'redis://staging:6379/0'),
                'log_level': 'INFO',
                'cache_timeout': 600,
                'api_key': os.getenv('API_KEY'),
            },
            'production': {
                'database_url': os.getenv('DATABASE_URL', 'postgresql://production'),
                'redis_url': os.getenv('REDIS_URL', 'redis://production:6379/0'),
                'log_level': 'WARNING',
                'cache_timeout': 3600,
                'api_key': os.getenv('API_KEY'),
            }
        }
        
        # 合併基本配置和環境配置
        env_config = env_configs.get(self.environment, {})
        base_config.update(env_config)
        
        return base_config
    
    def get(self, key: str, default: Any = None) -> Any:
        """取得配置值"""
        return self.config.get(key, default)
    
    def get_all(self) -> Dict[str, Any]:
        """取得所有配置"""
        return self.config.copy()
    
    def validate_config(self) -> Dict[str, Any]:
        """驗證配置完整性"""
        required_keys = ['app_name', 'app_version', 'environment']
        missing_keys = []
        
        for key in required_keys:
            if not self.config.get(key):
                missing_keys.append(key)
        
        validation_result = {
            'valid': len(missing_keys) == 0,
            'missing_keys': missing_keys,
            'total_configs': len(self.config),
            'environment': self.environment,
        }
        
        return validation_result


def get_system_info() -> Dict[str, Any]:
    """取得系統和環境資訊"""
    
    ci_info = {
        'ci_project_name': os.getenv('CI_PROJECT_NAME'),
        'ci_commit_branch': os.getenv('CI_COMMIT_BRANCH'),
        'ci_commit_sha': os.getenv('CI_COMMIT_SHA'),
        'ci_pipeline_id': os.getenv('CI_PIPELINE_ID'),
        'ci_job_name': os.getenv('CI_JOB_NAME'),
        'ci_runner_description': os.getenv('CI_RUNNER_DESCRIPTION'),
    }
    
    # 過濾掉空值
    ci_info = {k: v for k, v in ci_info.items() if v is not None}
    
    system_info = {
        'timestamp': datetime.datetime.now().isoformat(),
        'python_executable': os.sys.executable,
        'working_directory': os.getcwd(),
        'environment_variables_count': len(os.environ),
        'ci_environment': len(ci_info) > 0,
        'ci_info': ci_info,
    }
    
    return system_info


def test_configuration():
    """測試配置系統"""
    print("🔧 配置系統測試")
    print("=" * 50)
    
    # 建立配置管理器
    config_manager = ConfigManager()
    
    # 顯示當前配置
    print(f"📋 當前環境: {config_manager.environment}")
    print(f"📋 應用名稱: {config_manager.get('app_name')}")
    print(f"📋 應用版本: {config_manager.get('app_version')}")
    print(f"📋 除錯模式: {config_manager.get('debug')}")
    print()
    
    # 驗證配置
    validation = config_manager.validate_config()
    print("🔍 配置驗證結果:")
    print(f"  有效: {'✅' if validation['valid'] else '❌'}")
    print(f"  總配置數: {validation['total_configs']}")
    if validation['missing_keys']:
        print(f"  缺少的配置: {', '.join(validation['missing_keys'])}")
    print()
    
    # 顯示所有配置
    print("⚙️ 所有配置:")
    all_config = config_manager.get_all()
    for key, value in all_config.items():
        # 隱藏敏感資訊
        if 'key' in key.lower() or 'password' in key.lower():
            display_value = f"{str(value)[:8]}..." if value else "未設定"
        else:
            display_value = value
        print(f"  {key}: {display_value}")
    print()
    
    # 顯示系統資訊
    print("🖥️ 系統資訊:")
    system_info = get_system_info()
    for key, value in system_info.items():
        if key == 'ci_info' and isinstance(value, dict):
            print(f"  {key}:")
            for ci_key, ci_value in value.items():
                print(f"    {ci_key}: {ci_value}")
        else:
            print(f"  {key}: {value}")
    
    return validation['valid']


def test_staging_config():
    """測試環境專用的配置測試"""
    print("🧪 測試環境配置檢查")
    
    config_manager = ConfigManager()
    
    # 檢查必要的測試環境配置
    required_staging_configs = ['api_key', 'database_url', 'redis_url']
    missing_configs = []
    
    for config_key in required_staging_configs:
        if not config_manager.get(config_key):
            missing_configs.append(config_key)
    
    if missing_configs:
        print(f"❌ 缺少測試環境配置: {', '.join(missing_configs)}")
        print("請確認以下 GitLab CI Variables 已正確設定：")
        print("- STAGING_DATABASE_URL")
        print("- STAGING_API_KEY") 
        print("- STAGING_REDIS_URL")
        return False
    else:
        print("✅ 測試環境配置檢查通過")
        print(f"✅ API Key: {config_manager.get('api_key')[:8]}...")
        print(f"✅ Database: {config_manager.get('database_url')}")
        print(f"✅ Redis: {config_manager.get('redis_url')}")
        return True


def create_config_report() -> str:
    """建立配置報告"""
    config_manager = ConfigManager()
    system_info = get_system_info()
    validation = config_manager.validate_config()
    
    report = {
        'report_timestamp': datetime.datetime.now().isoformat(),
        'environment': config_manager.environment,
        'validation': validation,
        'system_info': system_info,
        'configuration_summary': {
            'total_configs': len(config_manager.get_all()),
            'debug_mode': config_manager.get('debug'),
            'app_info': {
                'name': config_manager.get('app_name'),
                'version': config_manager.get('app_version'),
            }
        }
    }
    
    return json.dumps(report, indent=2, ensure_ascii=False)


def main():
    """主程式"""
    print("🚀 Stage 3 - 配置管理應用程式")
    print("=" * 60)
    
    # 執行配置測試
    is_valid = test_configuration()
    
    if is_valid:
        print("\n✅ 配置系統運作正常")
        
        # 建立配置報告
        print("\n📊 建立配置報告...")
        report = create_config_report()
        
        # 儲存報告
        with open('config_report.json', 'w', encoding='utf-8') as f:
            f.write(report)
        
        print("✅ 配置報告已儲存到 config_report.json")
        
    else:
        print("\n❌ 配置系統存在問題")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())


