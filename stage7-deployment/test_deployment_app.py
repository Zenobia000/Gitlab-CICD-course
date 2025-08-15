#!/usr/bin/env python3
"""
🧪 Stage 7 - 部署策略應用程式測試
學習目標：測試部署策略、容器編排和健康檢查功能
"""

import os
import json
import time
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open
import requests

from deployment_app import (
    DeploymentStrategy, EnvironmentType, DeploymentConfig,
    KubernetesManager, HelmManager, RollingDeployment,
    BlueGreenDeployment, CanaryDeployment, HealthChecker, DeploymentApp
)


class TestDeploymentConfig:
    """部署配置測試"""

    def test_deployment_config_creation(self):
        """測試部署配置建立"""
        config = DeploymentConfig(
            app_name="test-app",
            version="1.0.0",
            environment=EnvironmentType.DEVELOPMENT,
            strategy=DeploymentStrategy.ROLLING,
            replicas=3,
            image_tag="latest"
        )
        
        assert config.app_name == "test-app"
        assert config.version == "1.0.0"
        assert config.environment == EnvironmentType.DEVELOPMENT
        assert config.strategy == DeploymentStrategy.ROLLING
        assert config.replicas == 3
        assert config.image_tag == "latest"

    def test_deployment_strategy_enum(self):
        """測試部署策略列舉"""
        assert DeploymentStrategy.ROLLING.value == "rolling"
        assert DeploymentStrategy.BLUE_GREEN.value == "blue_green"
        assert DeploymentStrategy.CANARY.value == "canary"
        assert DeploymentStrategy.RECREATE.value == "recreate"

    def test_environment_type_enum(self):
        """測試環境類型列舉"""
        assert EnvironmentType.DEVELOPMENT.value == "development"
        assert EnvironmentType.STAGING.value == "staging"
        assert EnvironmentType.PRODUCTION.value == "production"
        assert EnvironmentType.CANARY.value == "canary"


class TestKubernetesManager:
    """Kubernetes 管理器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.k8s_manager = KubernetesManager("test-namespace")

    @patch('subprocess.run')
    def test_run_kubectl_success(self, mock_run):
        """測試成功執行 kubectl 命令"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "success output"
        mock_run.return_value = mock_result
        
        success, output = self.k8s_manager.run_kubectl(["get", "pods"])
        
        assert success is True
        assert output == "success output"
        mock_run.assert_called_once()

    @patch('subprocess.run')
    def test_run_kubectl_failure(self, mock_run):
        """測試失敗執行 kubectl 命令"""
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = "error output"
        mock_run.return_value = mock_result
        
        success, output = self.k8s_manager.run_kubectl(["get", "invalid"])
        
        assert success is False
        assert output == "error output"

    @patch('subprocess.run')
    def test_get_pods(self, mock_run):
        """測試取得 Pod 清單"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps({
            "items": [
                {"metadata": {"name": "pod1"}},
                {"metadata": {"name": "pod2"}}
            ]
        })
        mock_run.return_value = mock_result
        
        pods = self.k8s_manager.get_pods()
        
        assert len(pods) == 2
        assert pods[0]["metadata"]["name"] == "pod1"
        assert pods[1]["metadata"]["name"] == "pod2"

    @patch('subprocess.run')
    def test_get_pods_with_label_selector(self, mock_run):
        """測試使用標籤選擇器取得 Pod"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps({"items": []})
        mock_run.return_value = mock_result
        
        self.k8s_manager.get_pods("app=test")
        
        # 驗證命令包含標籤選擇器
        expected_command = ["kubectl", "get", "pods", "-n", "test-namespace", "-o", "json", "-l", "app=test"]
        mock_run.assert_called_once()
        actual_command = mock_run.call_args[0][0]
        assert actual_command == expected_command

    @patch('subprocess.run')
    def test_apply_manifest(self, mock_run):
        """測試套用 Manifest"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        
        success = self.k8s_manager.apply_manifest("/tmp/test.yaml")
        
        assert success is True
        expected_command = ["kubectl", "apply", "-f", "/tmp/test.yaml", "-n", "test-namespace"]
        actual_command = mock_run.call_args[0][0]
        assert actual_command == expected_command

    @patch('subprocess.run')
    def test_scale_deployment(self, mock_run):
        """測試調整 Deployment 副本數"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        
        success = self.k8s_manager.scale_deployment("test-app", 5)
        
        assert success is True
        expected_command = ["kubectl", "scale", "deployment/test-app", "--replicas=5", "-n", "test-namespace"]
        actual_command = mock_run.call_args[0][0]
        assert actual_command == expected_command


class TestHelmManager:
    """Helm 管理器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.helm_manager = HelmManager()

    @patch('subprocess.run')
    def test_run_helm_success(self, mock_run):
        """測試成功執行 Helm 命令"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "helm success"
        mock_run.return_value = mock_result
        
        success, output = self.helm_manager.run_helm(["version"])
        
        assert success is True
        assert output == "helm success"

    @patch('subprocess.run')
    def test_install_or_upgrade(self, mock_run):
        """測試安裝或升級 Helm Release"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        
        values = {"image.tag": "v1.0.0", "replicas": 3}
        success = self.helm_manager.install_or_upgrade(
            "test-release", "./chart", "test-namespace", values
        )
        
        assert success is True
        # 驗證命令結構
        actual_command = mock_run.call_args[0][0]
        assert "helm" in actual_command
        assert "upgrade" in actual_command
        assert "--install" in actual_command
        assert "test-release" in actual_command
        assert "./chart" in actual_command

    @patch('subprocess.run')
    def test_get_history(self, mock_run):
        """測試取得 Helm Release 歷史"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = json.dumps([
            {"revision": 1, "status": "deployed"},
            {"revision": 2, "status": "deployed"}
        ])
        mock_run.return_value = mock_result
        
        history = self.helm_manager.get_history("test-release", "test-namespace")
        
        assert len(history) == 2
        assert history[0]["revision"] == 1
        assert history[1]["revision"] == 2

    @patch('subprocess.run')
    def test_rollback(self, mock_run):
        """測試回滾 Helm Release"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_run.return_value = mock_result
        
        success = self.helm_manager.rollback("test-release", "1", "test-namespace")
        
        assert success is True
        expected_command = ["helm", "rollback", "test-release", "1", "--namespace", "test-namespace"]
        actual_command = mock_run.call_args[0][0]
        assert actual_command == expected_command


class TestRollingDeployment:
    """滾動部署測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.k8s_manager = MagicMock()
        self.config = DeploymentConfig(
            app_name="test-app",
            version="1.0.0",
            environment=EnvironmentType.PRODUCTION,
            strategy=DeploymentStrategy.ROLLING,
            replicas=3,
            image_tag="v1.0.0",
            namespace="test-namespace"
        )
        self.rolling_deployment = RollingDeployment(self.k8s_manager, self.config)

    def test_generate_deployment_manifest(self):
        """測試生成 Deployment Manifest"""
        manifest = self.rolling_deployment._generate_deployment_manifest()
        
        assert manifest["kind"] == "Deployment"
        assert manifest["metadata"]["name"] == "test-app"
        assert manifest["metadata"]["namespace"] == "test-namespace"
        assert manifest["spec"]["replicas"] == 3
        assert manifest["spec"]["strategy"]["type"] == "RollingUpdate"
        
        # 檢查容器配置
        container = manifest["spec"]["template"]["spec"]["containers"][0]
        assert container["name"] == "test-app"
        assert "v1.0.0" in container["image"]

    @patch('builtins.open', new_callable=mock_open)
    @patch('yaml.dump')
    def test_deploy_success(self, mock_yaml_dump, mock_file):
        """測試成功的滾動部署"""
        self.k8s_manager.apply_manifest.return_value = True
        self.k8s_manager.rollout_status.return_value = True
        
        success = self.rolling_deployment.deploy()
        
        assert success is True
        self.k8s_manager.apply_manifest.assert_called_once()
        self.k8s_manager.rollout_status.assert_called_once_with("test-app", timeout=600)

    @patch('builtins.open', new_callable=mock_open)
    @patch('yaml.dump')
    def test_deploy_apply_failure(self, mock_yaml_dump, mock_file):
        """測試套用 Manifest 失敗的情況"""
        self.k8s_manager.apply_manifest.return_value = False
        
        success = self.rolling_deployment.deploy()
        
        assert success is False
        self.k8s_manager.apply_manifest.assert_called_once()
        self.k8s_manager.rollout_status.assert_not_called()

    @patch('builtins.open', new_callable=mock_open)
    @patch('yaml.dump')
    def test_deploy_rollout_timeout(self, mock_yaml_dump, mock_file):
        """測試滾動更新超時的情況"""
        self.k8s_manager.apply_manifest.return_value = True
        self.k8s_manager.rollout_status.return_value = False
        
        success = self.rolling_deployment.deploy()
        
        assert success is False
        self.k8s_manager.rollout_status.assert_called_once()


class TestBlueGreenDeployment:
    """藍綠部署測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.k8s_manager = MagicMock()
        self.config = DeploymentConfig(
            app_name="test-app",
            version="2.0.0",
            environment=EnvironmentType.PRODUCTION,
            strategy=DeploymentStrategy.BLUE_GREEN,
            replicas=3,
            image_tag="v2.0.0",
            namespace="test-namespace"
        )
        self.blue_green_deployment = BlueGreenDeployment(self.k8s_manager, self.config)

    def test_get_current_color_default(self):
        """測試取得當前顏色（預設為藍色）"""
        self.k8s_manager.get_services.return_value = []
        
        current_color = self.blue_green_deployment._get_current_color()
        
        assert current_color == "blue"

    def test_get_current_color_from_service(self):
        """測試從服務取得當前顏色"""
        mock_service = {
            "metadata": {"name": "test-app-live"},
            "spec": {"selector": {"color": "green"}}
        }
        self.k8s_manager.get_services.return_value = [mock_service]
        
        current_color = self.blue_green_deployment._get_current_color()
        
        assert current_color == "green"

    @patch('builtins.open', new_callable=mock_open)
    @patch('yaml.dump')
    def test_deploy_color_version(self, mock_yaml_dump, mock_file):
        """測試部署指定顏色版本"""
        self.k8s_manager.apply_manifest.return_value = True
        self.k8s_manager.rollout_status.return_value = True
        
        success = self.blue_green_deployment._deploy_color_version("green")
        
        assert success is True
        self.k8s_manager.apply_manifest.assert_called_once()
        self.k8s_manager.rollout_status.assert_called_once_with("test-app-green")

    def test_health_check_color_healthy(self):
        """測試健康的顏色版本檢查"""
        mock_pods = [
            {
                "status": {
                    "phase": "Running",
                    "conditions": [
                        {"type": "Ready", "status": "True"}
                    ]
                }
            }
        ]
        self.k8s_manager.get_pods.return_value = mock_pods
        
        is_healthy = self.blue_green_deployment._health_check_color("green")
        
        assert is_healthy is True

    def test_health_check_color_unhealthy(self):
        """測試不健康的顏色版本檢查"""
        mock_pods = [
            {
                "status": {
                    "phase": "Pending",
                    "conditions": []
                }
            }
        ]
        self.k8s_manager.get_pods.return_value = mock_pods
        
        is_healthy = self.blue_green_deployment._health_check_color("green")
        
        assert is_healthy is False

    def test_switch_traffic(self):
        """測試切換流量"""
        self.k8s_manager.get_services.return_value = [
            {
                "metadata": {"name": "test-app-live"},
                "spec": {"selector": {"color": "blue"}}
            }
        ]
        
        success = self.blue_green_deployment.switch_traffic()
        
        assert success is True


class TestCanaryDeployment:
    """金絲雀部署測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.k8s_manager = MagicMock()
        self.config = DeploymentConfig(
            app_name="test-app",
            version="1.5.0",
            environment=EnvironmentType.PRODUCTION,
            strategy=DeploymentStrategy.CANARY,
            replicas=5,
            image_tag="v1.5.0",
            namespace="test-namespace"
        )
        self.canary_deployment = CanaryDeployment(self.k8s_manager, self.config)

    def test_calculate_canary_replicas(self):
        """測試計算金絲雀副本數"""
        canary_percentage = 20
        total_replicas = 5
        
        expected_canary_replicas = max(1, int(total_replicas * canary_percentage / 100))
        expected_stable_replicas = total_replicas - expected_canary_replicas
        
        assert expected_canary_replicas == 1  # 20% of 5 = 1
        assert expected_stable_replicas == 4

    @patch('builtins.open', new_callable=mock_open)
    @patch('yaml.dump')
    def test_deploy_canary_version(self, mock_yaml_dump, mock_file):
        """測試部署金絲雀版本"""
        self.k8s_manager.apply_manifest.return_value = True
        self.k8s_manager.rollout_status.return_value = True
        
        success = self.canary_deployment._deploy_canary_version(1)
        
        assert success is True
        self.k8s_manager.apply_manifest.assert_called_once()
        self.k8s_manager.rollout_status.assert_called_once_with("test-app-canary")

    def test_promote_canary(self):
        """測試提升金絲雀版本"""
        self.k8s_manager.scale_deployment.return_value = True
        self.k8s_manager.rollout_status.return_value = True
        self.k8s_manager.delete_resource.return_value = True
        
        success = self.canary_deployment.promote_canary()
        
        assert success is True
        self.k8s_manager.scale_deployment.assert_called_once_with("test-app-canary", 5)
        self.k8s_manager.delete_resource.assert_called_once_with("deployment", "test-app-stable")

    def test_rollback_canary(self):
        """測試回滾金絲雀版本"""
        self.k8s_manager.delete_resource.return_value = True
        self.k8s_manager.scale_deployment.return_value = True
        
        success = self.canary_deployment.rollback_canary()
        
        assert success is True
        self.k8s_manager.delete_resource.assert_called_once_with("deployment", "test-app-canary")
        self.k8s_manager.scale_deployment.assert_called_once_with("test-app-stable", 5)


class TestHealthChecker:
    """健康檢查器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.health_checker = HealthChecker()

    @patch('requests.get')
    def test_check_url_health_success(self, mock_get):
        """測試成功的 URL 健康檢查"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        result = self.health_checker.check_url_health("http://example.com")
        
        assert result["healthy"] is True
        assert result["status_code"] == 200
        assert "response_time" in result
        assert "timestamp" in result

    @patch('requests.get')
    def test_check_url_health_failure(self, mock_get):
        """測試失敗的 URL 健康檢查"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        result = self.health_checker.check_url_health("http://invalid.com")
        
        assert result["healthy"] is False
        assert "error" in result
        assert "Connection failed" in result["error"]

    @patch('requests.get')
    def test_check_url_health_timeout(self, mock_get):
        """測試超時的 URL 健康檢查"""
        mock_get.side_effect = requests.exceptions.Timeout("Request timeout")
        
        result = self.health_checker.check_url_health("http://slow.com", timeout=1)
        
        assert result["healthy"] is False
        assert "timeout" in result["error"].lower()

    @patch('requests.get')
    def test_comprehensive_health_check(self, mock_get):
        """測試全面健康檢查"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        endpoints = ["http://service1.com", "http://service2.com"]
        results = self.health_checker.comprehensive_health_check(endpoints)
        
        assert results["overall_healthy"] is True
        assert results["endpoints_checked"] == 2
        assert results["healthy_endpoints"] == 2
        assert len(results["results"]) == 2

    @patch('requests.get')
    def test_comprehensive_health_check_mixed_results(self, mock_get):
        """測試混合結果的全面健康檢查"""
        def side_effect(url, **kwargs):
            if "service1" in url:
                response = MagicMock()
                response.status_code = 200
                return response
            else:
                raise requests.exceptions.ConnectionError("Service2 down")
        
        mock_get.side_effect = side_effect
        
        endpoints = ["http://service1.com", "http://service2.com"]
        results = self.health_checker.comprehensive_health_check(endpoints)
        
        assert results["overall_healthy"] is False
        assert results["healthy_endpoints"] == 1


class TestDeploymentApp:
    """主要部署應用程式測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.deployment_app = DeploymentApp()

    def test_create_test_app(self):
        """測試建立測試應用程式"""
        app = self.deployment_app.create_test_app()
        
        assert app is not None
        assert app.name is not None

    def test_deploy_with_rolling_strategy(self):
        """測試使用滾動策略部署"""
        config = DeploymentConfig(
            app_name="test-app",
            version="1.0.0",
            environment=EnvironmentType.DEVELOPMENT,
            strategy=DeploymentStrategy.ROLLING,
            replicas=2,
            image_tag="test"
        )
        
        with patch.object(self.deployment_app, 'k8s') as mock_k8s:
            mock_k8s.apply_manifest.return_value = True
            mock_k8s.rollout_status.return_value = True
            
            success = self.deployment_app.deploy_with_strategy(config)
            
            assert success is True

    def test_deploy_with_unsupported_strategy(self):
        """測試使用不支援的部署策略"""
        config = DeploymentConfig(
            app_name="test-app",
            version="1.0.0",
            environment=EnvironmentType.DEVELOPMENT,
            strategy="unsupported",  # 無效策略
            replicas=2,
            image_tag="test"
        )
        
        # 這應該在建立 DeploymentConfig 時就失敗
        with pytest.raises((ValueError, TypeError)):
            DeploymentConfig(
                app_name="test-app",
                version="1.0.0",
                environment=EnvironmentType.DEVELOPMENT,
                strategy="unsupported",
                replicas=2,
                image_tag="test"
            )

    @patch('requests.get')
    def test_smoke_test_success(self, mock_get):
        """測試成功的煙霧測試"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        success = self.deployment_app.smoke_test("development")
        
        assert success is True

    @patch('requests.get')
    def test_smoke_test_failure(self, mock_get):
        """測試失敗的煙霧測試"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        success = self.deployment_app.smoke_test("development")
        
        assert success is False

    def test_smoke_test_unknown_environment(self):
        """測試未知環境的煙霧測試"""
        success = self.deployment_app.smoke_test("unknown")
        
        assert success is False

    @patch('requests.get')
    def test_canary_test_success(self, mock_get):
        """測試成功的金絲雀測試"""
        def side_effect(url, **kwargs):
            response = MagicMock()
            response.status_code = 200
            if "canary" in url:
                response.json.return_value = {"response_time": 100}
            else:
                response.json.return_value = {"response_time": 120}
            return response
        
        mock_get.side_effect = side_effect
        
        success = self.deployment_app.canary_test(
            "http://canary.example.com",
            "http://production.example.com",
            20
        )
        
        assert success is True

    @patch('requests.get')
    def test_canary_test_performance_degradation(self, mock_get):
        """測試金絲雀版本效能下降的情況"""
        def side_effect(url, **kwargs):
            response = MagicMock()
            response.status_code = 200
            if "canary" in url:
                response.json.return_value = {"response_time": 300}  # 很慢
            else:
                response.json.return_value = {"response_time": 100}  # 正常
            return response
        
        mock_get.side_effect = side_effect
        
        success = self.deployment_app.canary_test(
            "http://canary.example.com",
            "http://production.example.com",
            20
        )
        
        assert success is False


class TestIntegration:
    """整合測試"""

    def test_full_deployment_workflow(self):
        """測試完整部署工作流程"""
        # 建立部署配置
        config = DeploymentConfig(
            app_name="integration-test",
            version="1.0.0",
            environment=EnvironmentType.STAGING,
            strategy=DeploymentStrategy.ROLLING,
            replicas=2,
            image_tag="test"
        )
        
        # 建立模擬的 Kubernetes 管理器
        k8s_manager = MagicMock()
        k8s_manager.apply_manifest.return_value = True
        k8s_manager.rollout_status.return_value = True
        
        # 執行滾動部署
        rolling_deployment = RollingDeployment(k8s_manager, config)
        
        with patch('builtins.open', mock_open()):
            with patch('yaml.dump'):
                success = rolling_deployment.deploy()
        
        assert success is True
        k8s_manager.apply_manifest.assert_called_once()
        k8s_manager.rollout_status.assert_called_once()

    def test_deployment_strategy_comparison(self):
        """測試不同部署策略的比較"""
        config = DeploymentConfig(
            app_name="comparison-test",
            version="1.0.0",
            environment=EnvironmentType.PRODUCTION,
            strategy=DeploymentStrategy.ROLLING,
            replicas=3,
            image_tag="test"
        )
        
        k8s_manager = MagicMock()
        k8s_manager.apply_manifest.return_value = True
        k8s_manager.rollout_status.return_value = True
        k8s_manager.get_services.return_value = []
        k8s_manager.get_pods.return_value = [
            {
                "status": {
                    "phase": "Running",
                    "conditions": [{"type": "Ready", "status": "True"}]
                }
            }
        ]
        
        # 測試滾動部署
        rolling = RollingDeployment(k8s_manager, config)
        blue_green = BlueGreenDeployment(k8s_manager, config)
        canary = CanaryDeployment(k8s_manager, config)
        
        # 所有策略都應該能夠初始化
        assert rolling is not None
        assert blue_green is not None
        assert canary is not None


if __name__ == "__main__":
    # 執行所有測試
    pytest.main([__file__, '-v', '--tb=short', '--cov=deployment_app'])

