#!/usr/bin/env python3
"""
🧪 Stage 4 - 功能分支應用程式測試
學習目標：測試不同分支和條件下的應用程式行為
"""

import os
import pytest
import json
from unittest.mock import patch, MagicMock
from feature_app import FeatureApp, AppMode, FeatureFlag, BranchStrategy


class TestBasicFeatures:
    """基本功能測試 - 所有分支都會執行"""

    def test_app_mode_enum(self):
        """測試應用程式模式列舉"""
        assert AppMode.DEVELOPMENT.value == "development"
        assert AppMode.FEATURE.value == "feature"
        assert AppMode.STAGING.value == "staging"
        assert AppMode.PRODUCTION.value == "production"
        assert AppMode.HOTFIX.value == "hotfix"

    def test_feature_flag_basic(self):
        """測試基本功能開關"""
        flag = FeatureFlag(AppMode.DEVELOPMENT)
        
        # 開發模式應該啟用除錯
        assert flag.is_enabled('enable_debug') is True
        assert flag.is_enabled('enable_experimental') is True
        
        # 基本功能應該都啟用
        assert flag.is_enabled('enable_logging') is True
        assert flag.is_enabled('enable_cache') is True

    def test_feature_flag_production(self):
        """測試生產模式功能開關"""
        flag = FeatureFlag(AppMode.PRODUCTION)
        
        # 生產模式不應該啟用除錯
        assert flag.is_enabled('enable_debug') is False
        assert flag.is_enabled('enable_experimental') is False
        
        # 但應該啟用快取和驗證
        assert flag.is_enabled('enable_cache') is True
        assert flag.is_enabled('enable_auth') is True

    def test_branch_strategy_basic(self):
        """測試基本分支策略"""
        with patch.dict(os.environ, {'CI_COMMIT_BRANCH': 'main'}):
            strategy = BranchStrategy()
            assert strategy.get_branch_type() == 'main'
            assert strategy.branch_name == 'main'

    def test_app_initialization(self):
        """測試應用程式初始化"""
        app = FeatureApp(AppMode.DEVELOPMENT)
        assert app.mode == AppMode.DEVELOPMENT
        assert app.feature_flags is not None
        assert app.branch_strategy is not None

    def test_validation_success(self):
        """測試配置驗證成功"""
        app = FeatureApp(AppMode.DEVELOPMENT)
        assert app.validate_configuration() is True

    def test_report_generation(self):
        """測試報告生成"""
        app = FeatureApp(AppMode.DEVELOPMENT, "test-feature")
        report = app.generate_report()
        
        assert 'timestamp' in report
        assert 'mode' in report
        assert 'feature_name' in report
        assert 'branch_info' in report
        assert 'feature_flags' in report
        assert report['mode'] == 'development'
        assert report['feature_name'] == 'test-feature'


class TestFeatureBranch:
    """功能分支測試 - 功能分支和開發分支執行"""

    def test_feature_branch_detection(self):
        """測試功能分支識別"""
        with patch.dict(os.environ, {'CI_COMMIT_BRANCH': 'feature/user-login'}):
            strategy = BranchStrategy()
            assert strategy.get_branch_type() == 'feature'

    def test_feature_branch_deployment_strategy(self):
        """測試功能分支部署策略"""
        with patch.dict(os.environ, {'CI_COMMIT_BRANCH': 'feature/new-ui'}):
            strategy = BranchStrategy()
            deploy_strategy = strategy.get_deployment_strategy()
            
            assert 'review' in deploy_strategy['environments']
            assert 'review' in deploy_strategy['auto_deploy']
            assert deploy_strategy['requires_approval'] is False

    def test_feature_branch_testing_strategy(self):
        """測試功能分支測試策略"""
        with patch.dict(os.environ, {'CI_COMMIT_BRANCH': 'feature/api-update'}):
            strategy = BranchStrategy()
            test_strategy = strategy.get_testing_strategy()
            
            assert test_strategy['run_unit_tests'] is True
            assert test_strategy['run_integration_tests'] is False
            assert test_strategy['coverage_threshold'] == 60

    def test_feature_app_with_feature_name(self):
        """測試帶有功能名稱的功能應用"""
        app = FeatureApp(AppMode.FEATURE, "user-authentication")
        assert app.feature_name == "user-authentication"
        assert app.mode == AppMode.FEATURE

    def test_development_mode_flags(self):
        """測試開發模式功能開關"""
        flag = FeatureFlag(AppMode.DEVELOPMENT)
        flags = flag.get_all_flags()
        
        assert flags['enable_debug'] is True
        assert flags['enable_experimental'] is True
        assert flags['enable_metrics'] is True

    def test_environment_variable_override(self):
        """測試環境變數覆蓋功能開關"""
        with patch.dict(os.environ, {'ENABLE_EXPERIMENTAL_FEATURES': 'true'}):
            flag = FeatureFlag(AppMode.PRODUCTION)  # 生產模式通常不啟用實驗功能
            assert flag.is_enabled('enable_experimental') is True

    def test_feature_processing_simulation(self):
        """測試功能處理模擬"""
        app = FeatureApp(AppMode.FEATURE, "payment-gateway")
        
        # 這應該不會拋出異常
        try:
            app.simulate_feature_processing()
        except Exception as e:
            pytest.fail(f"功能處理模擬失敗: {e}")


class TestIntegration:
    """整合測試 - 主分支和開發分支執行"""

    def test_main_branch_full_workflow(self):
        """測試主分支完整工作流程"""
        env_vars = {
            'CI_COMMIT_BRANCH': 'main',
            'CI_COMMIT_SHA': 'abc123def456',
            'CI_PIPELINE_SOURCE': 'push'
        }
        
        with patch.dict(os.environ, env_vars):
            app = FeatureApp(AppMode.PRODUCTION)
            
            # 驗證配置
            assert app.validate_configuration() is True
            
            # 檢查分支策略
            strategy = app.branch_strategy.get_deployment_strategy()
            assert 'production' in strategy['environments']
            assert strategy['requires_approval'] is True

    def test_develop_branch_workflow(self):
        """測試開發分支工作流程"""
        env_vars = {
            'CI_COMMIT_BRANCH': 'develop',
            'CI_COMMIT_SHA': 'def456abc123',
        }
        
        with patch.dict(os.environ, env_vars):
            app = FeatureApp(AppMode.DEVELOPMENT)
            
            # 驗證配置
            assert app.validate_configuration() is True
            
            # 檢查測試策略
            test_strategy = app.branch_strategy.get_testing_strategy()
            assert test_strategy['run_unit_tests'] is True
            assert test_strategy['run_integration_tests'] is True

    def test_hotfix_branch_workflow(self):
        """測試修復分支工作流程"""
        env_vars = {
            'CI_COMMIT_BRANCH': 'hotfix/critical-security-fix',
            'CI_COMMIT_SHA': 'fix123abc456',
        }
        
        with patch.dict(os.environ, env_vars):
            app = FeatureApp(AppMode.HOTFIX)
            strategy = app.branch_strategy
            
            assert strategy.get_branch_type() == 'hotfix'
            
            # 修復分支應該支援快速部署到生產
            deploy_strategy = strategy.get_deployment_strategy()
            assert 'production' in deploy_strategy['environments']

    def test_merge_request_context(self):
        """測試合併請求上下文"""
        env_vars = {
            'CI_MERGE_REQUEST_ID': '123',
            'CI_MERGE_REQUEST_SOURCE_BRANCH_NAME': 'feature/new-feature',
            'CI_MERGE_REQUEST_TARGET_BRANCH_NAME': 'develop',
            'CI_PIPELINE_SOURCE': 'merge_request_event'
        }
        
        with patch.dict(os.environ, env_vars):
            strategy = BranchStrategy()
            assert strategy.merge_request_id == '123'
            assert strategy.pipeline_source == 'merge_request_event'

    def test_app_run_full_cycle(self):
        """測試應用程式完整執行週期"""
        app = FeatureApp(AppMode.DEVELOPMENT, "integration-test")
        
        # 測試不同動作
        assert app.run("validate") is True
        
        # 檢查是否生成報告檔案
        import os
        assert os.path.exists('app_report.json')
        
        # 檢查報告內容
        with open('app_report.json', 'r', encoding='utf-8') as f:
            report = json.load(f)
            assert report['mode'] == 'development'
            assert report['feature_name'] == 'integration-test'

    def test_different_app_modes(self):
        """測試不同應用程式模式"""
        modes = [AppMode.DEVELOPMENT, AppMode.FEATURE, AppMode.STAGING, 
                AppMode.PRODUCTION, AppMode.HOTFIX]
        
        for mode in modes:
            app = FeatureApp(mode)
            assert app.validate_configuration() is True
            
            # 每個模式都應該有相應的功能開關配置
            flags = app.feature_flags.get_all_flags()
            assert isinstance(flags, dict)
            assert len(flags) > 0


class TestPerformance:
    """效能測試 - 僅主分支執行"""

    def test_app_initialization_performance(self):
        """測試應用程式初始化效能"""
        import time
        
        start_time = time.time()
        app = FeatureApp(AppMode.PRODUCTION)
        end_time = time.time()
        
        initialization_time = end_time - start_time
        assert initialization_time < 1.0, f"初始化時間過長: {initialization_time:.3f}s"

    def test_feature_flag_evaluation_performance(self):
        """測試功能開關評估效能"""
        import time
        
        flag = FeatureFlag(AppMode.DEVELOPMENT)
        
        start_time = time.time()
        for _ in range(1000):
            flag.is_enabled('enable_debug')
        end_time = time.time()
        
        evaluation_time = end_time - start_time
        assert evaluation_time < 0.1, f"功能開關評估時間過長: {evaluation_time:.3f}s"

    def test_branch_strategy_performance(self):
        """測試分支策略效能"""
        import time
        
        env_vars = {
            'CI_COMMIT_BRANCH': 'feature/performance-test',
            'CI_COMMIT_SHA': 'perf123abc456',
        }
        
        with patch.dict(os.environ, env_vars):
            start_time = time.time()
            strategy = BranchStrategy()
            strategy.get_deployment_strategy()
            strategy.get_testing_strategy()
            end_time = time.time()
            
            strategy_time = end_time - start_time
            assert strategy_time < 0.1, f"分支策略評估時間過長: {strategy_time:.3f}s"

    def test_report_generation_performance(self):
        """測試報告生成效能"""
        import time
        
        app = FeatureApp(AppMode.PRODUCTION)
        
        start_time = time.time()
        report = app.generate_report()
        end_time = time.time()
        
        report_time = end_time - start_time
        assert report_time < 0.5, f"報告生成時間過長: {report_time:.3f}s"
        assert isinstance(report, dict)
        assert len(report) > 0

    def test_memory_usage(self):
        """測試記憶體使用"""
        import sys
        
        # 建立多個應用程式實例
        apps = []
        for i in range(100):
            app = FeatureApp(AppMode.DEVELOPMENT, f"test-feature-{i}")
            apps.append(app)
        
        # 檢查物件大小（粗略估計）
        total_size = sum(sys.getsizeof(app) for app in apps)
        average_size = total_size / len(apps)
        
        # 每個應用程式實例不應該太大
        assert average_size < 10000, f"應用程式實例過大: {average_size} bytes"


if __name__ == "__main__":
    # 執行所有測試
    pytest.main([__file__, '-v', '--tb=short'])

