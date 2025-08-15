#!/usr/bin/env python3
"""
🌟 Stage 4 - 功能分支和條件執行應用程式
學習目標：展示不同分支和條件下的應用程式行為
"""

import os
import sys
import json
import argparse
import datetime
from typing import Dict, Any, List, Optional
from enum import Enum


class AppMode(Enum):
    """應用程式執行模式"""
    DEVELOPMENT = "development"
    FEATURE = "feature"
    STAGING = "staging"
    PRODUCTION = "production"
    HOTFIX = "hotfix"


class FeatureFlag:
    """功能開關管理"""
    
    def __init__(self, mode: AppMode):
        self.mode = mode
        self.flags = self._load_feature_flags()
    
    def _load_feature_flags(self) -> Dict[str, bool]:
        """根據模式載入功能開關"""
        base_flags = {
            'enable_logging': True,
            'enable_metrics': False,
            'enable_debug': False,
            'enable_experimental': False,
            'enable_cache': True,
            'enable_auth': True,
        }
        
        # 根據不同模式調整功能開關
        mode_flags = {
            AppMode.DEVELOPMENT: {
                'enable_debug': True,
                'enable_experimental': True,
                'enable_metrics': True,
            },
            AppMode.FEATURE: {
                'enable_debug': True,
                'enable_experimental': True,
            },
            AppMode.STAGING: {
                'enable_metrics': True,
            },
            AppMode.PRODUCTION: {
                'enable_cache': True,
                'enable_auth': True,
            },
            AppMode.HOTFIX: {
                'enable_debug': False,
                'enable_experimental': False,
            }
        }
        
        # 合併設定
        if self.mode in mode_flags:
            base_flags.update(mode_flags[self.mode])
        
        # 環境變數覆蓋
        env_experimental = os.getenv('ENABLE_EXPERIMENTAL_FEATURES', '').lower()
        if env_experimental in ['true', '1', 'yes']:
            base_flags['enable_experimental'] = True
        elif env_experimental in ['false', '0', 'no']:
            base_flags['enable_experimental'] = False
            
        return base_flags
    
    def is_enabled(self, flag_name: str) -> bool:
        """檢查功能開關是否啟用"""
        return self.flags.get(flag_name, False)
    
    def get_all_flags(self) -> Dict[str, bool]:
        """取得所有功能開關狀態"""
        return self.flags.copy()


class BranchStrategy:
    """分支策略管理"""
    
    def __init__(self):
        self.branch_name = os.getenv('CI_COMMIT_BRANCH', 'local')
        self.commit_sha = os.getenv('CI_COMMIT_SHA', 'local-commit')[:8]
        self.merge_request_id = os.getenv('CI_MERGE_REQUEST_ID')
        self.pipeline_source = os.getenv('CI_PIPELINE_SOURCE', 'push')
    
    def get_branch_type(self) -> str:
        """識別分支類型"""
        if self.branch_name == 'main':
            return 'main'
        elif self.branch_name == 'develop':
            return 'develop'
        elif self.branch_name.startswith('feature/'):
            return 'feature'
        elif self.branch_name.startswith('hotfix/'):
            return 'hotfix'
        elif self.branch_name.startswith('release/'):
            return 'release'
        else:
            return 'other'
    
    def get_deployment_strategy(self) -> Dict[str, Any]:
        """取得部署策略"""
        branch_type = self.get_branch_type()
        
        strategies = {
            'main': {
                'environments': ['staging', 'production'],
                'auto_deploy': ['staging'],
                'manual_deploy': ['production'],
                'requires_approval': True,
            },
            'develop': {
                'environments': ['development', 'staging'],
                'auto_deploy': ['development'],
                'manual_deploy': ['staging'],
                'requires_approval': False,
            },
            'feature': {
                'environments': ['review'],
                'auto_deploy': ['review'],
                'manual_deploy': [],
                'requires_approval': False,
            },
            'hotfix': {
                'environments': ['staging', 'production'],
                'auto_deploy': ['staging'],
                'manual_deploy': ['production'],
                'requires_approval': True,
            },
            'other': {
                'environments': [],
                'auto_deploy': [],
                'manual_deploy': [],
                'requires_approval': False,
            }
        }
        
        return strategies.get(branch_type, strategies['other'])
    
    def get_testing_strategy(self) -> Dict[str, Any]:
        """取得測試策略"""
        branch_type = self.get_branch_type()
        
        strategies = {
            'main': {
                'run_unit_tests': True,
                'run_integration_tests': True,
                'run_performance_tests': True,
                'run_security_tests': True,
                'coverage_threshold': 80,
            },
            'develop': {
                'run_unit_tests': True,
                'run_integration_tests': True,
                'run_performance_tests': False,
                'run_security_tests': True,
                'coverage_threshold': 70,
            },
            'feature': {
                'run_unit_tests': True,
                'run_integration_tests': False,
                'run_performance_tests': False,
                'run_security_tests': False,
                'coverage_threshold': 60,
            },
            'hotfix': {
                'run_unit_tests': True,
                'run_integration_tests': True,
                'run_performance_tests': False,
                'run_security_tests': True,
                'coverage_threshold': 75,
            }
        }
        
        return strategies.get(branch_type, strategies['feature'])


class FeatureApp:
    """主要應用程式類別"""
    
    def __init__(self, mode: AppMode, feature_name: Optional[str] = None):
        self.mode = mode
        self.feature_name = feature_name
        self.feature_flags = FeatureFlag(mode)
        self.branch_strategy = BranchStrategy()
        self.start_time = datetime.datetime.now()
    
    def validate_configuration(self) -> bool:
        """驗證應用程式配置"""
        print("🔍 驗證應用程式配置...")
        
        validation_results = []
        
        # 驗證模式
        if self.mode in AppMode:
            validation_results.append(("✅", f"應用模式：{self.mode.value}"))
        else:
            validation_results.append(("❌", f"無效的應用模式：{self.mode}"))
        
        # 驗證功能開關
        flags = self.feature_flags.get_all_flags()
        validation_results.append(("ℹ️", f"功能開關數量：{len(flags)}"))
        
        # 驗證分支策略
        branch_type = self.branch_strategy.get_branch_type()
        validation_results.append(("ℹ️", f"分支類型：{branch_type}"))
        
        # 輸出驗證結果
        for icon, message in validation_results:
            print(f"  {icon} {message}")
        
        # 檢查是否有錯誤
        has_errors = any("❌" in result[0] for result in validation_results)
        
        if has_errors:
            print("❌ 配置驗證失敗")
            return False
        else:
            print("✅ 配置驗證成功")
            return True
    
    def show_feature_flags(self):
        """顯示功能開關狀態"""
        print("\n🎛️ 功能開關狀態:")
        flags = self.feature_flags.get_all_flags()
        
        for flag_name, enabled in flags.items():
            status = "🟢 啟用" if enabled else "🔴 停用"
            print(f"  {flag_name}: {status}")
    
    def show_branch_info(self):
        """顯示分支資訊"""
        print(f"\n🌿 分支資訊:")
        print(f"  分支名稱：{self.branch_strategy.branch_name}")
        print(f"  分支類型：{self.branch_strategy.get_branch_type()}")
        print(f"  提交 SHA：{self.branch_strategy.commit_sha}")
        print(f"  Pipeline 來源：{self.branch_strategy.pipeline_source}")
        
        if self.branch_strategy.merge_request_id:
            print(f"  合併請求 ID：{self.branch_strategy.merge_request_id}")
    
    def show_deployment_strategy(self):
        """顯示部署策略"""
        print(f"\n🚀 部署策略:")
        strategy = self.branch_strategy.get_deployment_strategy()
        
        print(f"  支援環境：{', '.join(strategy['environments'])}")
        print(f"  自動部署：{', '.join(strategy['auto_deploy'])}")
        print(f"  手動部署：{', '.join(strategy['manual_deploy'])}")
        print(f"  需要審核：{'是' if strategy['requires_approval'] else '否'}")
    
    def show_testing_strategy(self):
        """顯示測試策略"""
        print(f"\n🧪 測試策略:")
        strategy = self.branch_strategy.get_testing_strategy()
        
        test_types = []
        if strategy['run_unit_tests']:
            test_types.append("單元測試")
        if strategy['run_integration_tests']:
            test_types.append("整合測試")
        if strategy['run_performance_tests']:
            test_types.append("效能測試")
        if strategy['run_security_tests']:
            test_types.append("安全測試")
        
        print(f"  執行測試：{', '.join(test_types)}")
        print(f"  覆蓋率要求：{strategy['coverage_threshold']}%")
    
    def simulate_feature_processing(self):
        """模擬功能處理"""
        print(f"\n⚡ 功能處理模擬 ({self.mode.value} 模式):")
        
        if self.feature_flags.is_enabled('enable_debug'):
            print("  🐛 除錯模式已啟用")
        
        if self.feature_flags.is_enabled('enable_experimental'):
            print("  🧪 實驗功能已啟用")
        
        if self.feature_name:
            print(f"  🌟 處理功能：{self.feature_name}")
        
        if self.mode == AppMode.FEATURE:
            print("  📝 執行功能分支特定處理")
        elif self.mode == AppMode.HOTFIX:
            print("  🚨 執行緊急修復處理")
        elif self.mode == AppMode.PRODUCTION:
            print("  🏭 執行生產環境處理")
        
        print("  ✅ 功能處理完成")
    
    def simulate_deployment(self):
        """模擬部署過程"""
        print(f"\n🚀 模擬部署到 {self.mode.value} 環境:")
        
        strategy = self.branch_strategy.get_deployment_strategy()
        
        if self.mode.value in strategy['environments']:
            print(f"  ✅ {self.mode.value} 環境部署支援")
            print(f"  📦 準備部署套件...")
            print(f"  🔄 執行部署腳本...")
            
            if self.feature_flags.is_enabled('enable_cache'):
                print(f"  🗂️ 啟用快取機制")
            
            if self.feature_flags.is_enabled('enable_auth'):
                print(f"  🔐 啟用身份驗證")
            
            print(f"  ✅ 部署到 {self.mode.value} 環境完成")
        else:
            print(f"  ❌ {self.mode.value} 環境不支援此分支類型的部署")
    
    def generate_report(self) -> Dict[str, Any]:
        """生成應用程式報告"""
        end_time = datetime.datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        report = {
            'timestamp': end_time.isoformat(),
            'duration_seconds': round(duration, 2),
            'mode': self.mode.value,
            'feature_name': self.feature_name,
            'branch_info': {
                'name': self.branch_strategy.branch_name,
                'type': self.branch_strategy.get_branch_type(),
                'commit_sha': self.branch_strategy.commit_sha,
            },
            'feature_flags': self.feature_flags.get_all_flags(),
            'deployment_strategy': self.branch_strategy.get_deployment_strategy(),
            'testing_strategy': self.branch_strategy.get_testing_strategy(),
        }
        
        return report
    
    def run(self, action: str = "validate"):
        """執行應用程式"""
        print(f"🚀 Stage 4 - 功能分支應用程式")
        print(f"模式：{self.mode.value}")
        print(f"動作：{action}")
        print("=" * 60)
        
        # 驗證配置
        if not self.validate_configuration():
            return False
        
        # 顯示資訊
        self.show_branch_info()
        self.show_feature_flags()
        self.show_deployment_strategy()
        self.show_testing_strategy()
        
        # 執行動作
        if action == "validate":
            print("\n✅ 驗證完成")
        elif action == "process":
            self.simulate_feature_processing()
        elif action == "deploy":
            self.simulate_deployment()
        elif action == "full":
            self.simulate_feature_processing()
            self.simulate_deployment()
        
        # 生成報告
        report = self.generate_report()
        with open('app_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"\n📊 報告已儲存到 app_report.json")
        print("✅ 應用程式執行完成")
        
        return True


def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='Stage 4 - 功能分支應用程式')
    parser.add_argument('--mode', choices=[mode.value for mode in AppMode], 
                       default='development', help='應用程式執行模式')
    parser.add_argument('--feature-name', help='功能名稱（用於功能分支）')
    parser.add_argument('--action', choices=['validate', 'process', 'deploy', 'full'],
                       default='validate', help='執行動作')
    parser.add_argument('--validate', action='store_const', const='validate', 
                       dest='action', help='僅驗證配置')
    parser.add_argument('--deploy', action='store_const', const='deploy', 
                       dest='action', help='執行部署')
    
    args = parser.parse_args()
    
    try:
        mode = AppMode(args.mode)
        app = FeatureApp(mode, args.feature_name)
        success = app.run(args.action)
        
        if success:
            print(f"\n🎉 應用程式執行成功！")
            sys.exit(0)
        else:
            print(f"\n❌ 應用程式執行失敗！")
            sys.exit(1)
            
    except ValueError as e:
        print(f"❌ 參數錯誤：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 執行錯誤：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

