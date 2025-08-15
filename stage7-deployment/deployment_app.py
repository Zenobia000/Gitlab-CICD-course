#!/usr/bin/env python3
"""
🚀 Stage 7 - 部署策略和容器化應用程式
學習目標：展示現代化部署技術、容器編排和企業級 DevOps 實踐
"""

import os
import sys
import json
import time
import argparse
import datetime
import subprocess
import threading
import requests
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
import logging
from dataclasses import dataclass
from enum import Enum
import yaml


class DeploymentStrategy(Enum):
    """部署策略列舉"""
    ROLLING = "rolling"
    BLUE_GREEN = "blue_green"
    CANARY = "canary"
    RECREATE = "recreate"


class EnvironmentType(Enum):
    """環境類型列舉"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    CANARY = "canary"


@dataclass
class DeploymentConfig:
    """部署配置"""
    app_name: str
    version: str
    environment: EnvironmentType
    strategy: DeploymentStrategy
    replicas: int
    image_tag: str
    namespace: str = "default"
    ingress_host: str = ""
    resources: Dict[str, Any] = None


class KubernetesManager:
    """Kubernetes 管理器"""
    
    def __init__(self, namespace: str = "default"):
        self.namespace = namespace
        self.logger = logging.getLogger(__name__)
    
    def run_kubectl(self, command: List[str], capture_output: bool = True) -> Tuple[bool, str]:
        """執行 kubectl 命令"""
        full_command = ["kubectl"] + command
        try:
            if capture_output:
                result = subprocess.run(
                    full_command, 
                    capture_output=True, 
                    text=True, 
                    timeout=300
                )
                return result.returncode == 0, result.stdout.strip()
            else:
                result = subprocess.run(full_command, timeout=300)
                return result.returncode == 0, ""
        except subprocess.TimeoutExpired:
            self.logger.error(f"Kubectl command timed out: {' '.join(full_command)}")
            return False, "Command timed out"
        except Exception as e:
            self.logger.error(f"Error running kubectl: {e}")
            return False, str(e)
    
    def get_pods(self, label_selector: str = "") -> List[Dict[str, Any]]:
        """取得 Pod 清單"""
        command = ["get", "pods", "-n", self.namespace, "-o", "json"]
        if label_selector:
            command.extend(["-l", label_selector])
        
        success, output = self.run_kubectl(command)
        if not success:
            return []
        
        try:
            pod_list = json.loads(output)
            return pod_list.get("items", [])
        except json.JSONDecodeError:
            return []
    
    def get_deployments(self) -> List[Dict[str, Any]]:
        """取得 Deployment 清單"""
        command = ["get", "deployments", "-n", self.namespace, "-o", "json"]
        success, output = self.run_kubectl(command)
        if not success:
            return []
        
        try:
            deployment_list = json.loads(output)
            return deployment_list.get("items", [])
        except json.JSONDecodeError:
            return []
    
    def get_services(self) -> List[Dict[str, Any]]:
        """取得 Service 清單"""
        command = ["get", "services", "-n", self.namespace, "-o", "json"]
        success, output = self.run_kubectl(command)
        if not success:
            return []
        
        try:
            service_list = json.loads(output)
            return service_list.get("items", [])
        except json.JSONDecodeError:
            return []
    
    def apply_manifest(self, manifest_path: str) -> bool:
        """套用 Kubernetes Manifest"""
        command = ["apply", "-f", manifest_path, "-n", self.namespace]
        success, _ = self.run_kubectl(command, capture_output=False)
        return success
    
    def delete_resource(self, resource_type: str, resource_name: str) -> bool:
        """刪除 Kubernetes 資源"""
        command = ["delete", resource_type, resource_name, "-n", self.namespace]
        success, _ = self.run_kubectl(command, capture_output=False)
        return success
    
    def rollout_status(self, deployment_name: str, timeout: int = 300) -> bool:
        """等待 Deployment 滾動更新完成"""
        command = ["rollout", "status", f"deployment/{deployment_name}", 
                  "-n", self.namespace, f"--timeout={timeout}s"]
        success, _ = self.run_kubectl(command, capture_output=False)
        return success
    
    def scale_deployment(self, deployment_name: str, replicas: int) -> bool:
        """調整 Deployment 副本數"""
        command = ["scale", f"deployment/{deployment_name}", 
                  f"--replicas={replicas}", "-n", self.namespace]
        success, _ = self.run_kubectl(command, capture_output=False)
        return success


class HelmManager:
    """Helm 管理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def run_helm(self, command: List[str]) -> Tuple[bool, str]:
        """執行 Helm 命令"""
        full_command = ["helm"] + command
        try:
            result = subprocess.run(
                full_command, 
                capture_output=True, 
                text=True, 
                timeout=600
            )
            return result.returncode == 0, result.stdout.strip()
        except subprocess.TimeoutExpired:
            self.logger.error(f"Helm command timed out: {' '.join(full_command)}")
            return False, "Command timed out"
        except Exception as e:
            self.logger.error(f"Error running helm: {e}")
            return False, str(e)
    
    def install_or_upgrade(self, release_name: str, chart_path: str, 
                          namespace: str, values: Dict[str, Any] = None) -> bool:
        """安裝或升級 Helm Release"""
        command = [
            "upgrade", "--install", release_name, chart_path,
            "--namespace", namespace, "--create-namespace",
            "--wait", "--timeout", "10m"
        ]
        
        if values:
            for key, value in values.items():
                command.extend(["--set", f"{key}={value}"])
        
        success, output = self.run_helm(command)
        if not success:
            self.logger.error(f"Helm install/upgrade failed: {output}")
        return success
    
    def uninstall(self, release_name: str, namespace: str) -> bool:
        """卸載 Helm Release"""
        command = ["uninstall", release_name, "--namespace", namespace]
        success, _ = self.run_helm(command)
        return success
    
    def get_history(self, release_name: str, namespace: str) -> List[Dict[str, Any]]:
        """取得 Helm Release 歷史"""
        command = ["history", release_name, "--namespace", namespace, "-o", "json"]
        success, output = self.run_helm(command)
        if not success:
            return []
        
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return []
    
    def rollback(self, release_name: str, revision: str, namespace: str) -> bool:
        """回滾 Helm Release"""
        command = ["rollback", release_name, revision, "--namespace", namespace]
        success, _ = self.run_helm(command)
        return success


class RollingDeployment:
    """滾動部署策略"""
    
    def __init__(self, k8s_manager: KubernetesManager, config: DeploymentConfig):
        self.k8s = k8s_manager
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def deploy(self) -> bool:
        """執行滾動部署"""
        self.logger.info(f"開始滾動部署: {self.config.app_name}")
        
        # 生成 Deployment 配置
        deployment_manifest = self._generate_deployment_manifest()
        
        # 寫入臨時檔案
        manifest_path = f"/tmp/{self.config.app_name}-deployment.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(deployment_manifest, f)
        
        # 套用 Deployment
        if not self.k8s.apply_manifest(manifest_path):
            self.logger.error("套用 Deployment 失敗")
            return False
        
        # 等待滾動更新完成
        if not self.k8s.rollout_status(self.config.app_name, timeout=600):
            self.logger.error("滾動更新超時")
            return False
        
        self.logger.info("滾動部署完成")
        return True
    
    def _generate_deployment_manifest(self) -> Dict[str, Any]:
        """生成 Deployment Manifest"""
        return {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": self.config.app_name,
                "namespace": self.config.namespace,
                "labels": {
                    "app": self.config.app_name,
                    "version": self.config.version
                }
            },
            "spec": {
                "replicas": self.config.replicas,
                "strategy": {
                    "type": "RollingUpdate",
                    "rollingUpdate": {
                        "maxUnavailable": "25%",
                        "maxSurge": "25%"
                    }
                },
                "selector": {
                    "matchLabels": {
                        "app": self.config.app_name
                    }
                },
                "template": {
                    "metadata": {
                        "labels": {
                            "app": self.config.app_name,
                            "version": self.config.version
                        }
                    },
                    "spec": {
                        "containers": [{
                            "name": self.config.app_name,
                            "image": f"registry.gitlab.com/project/{self.config.app_name}:{self.config.image_tag}",
                            "ports": [{
                                "containerPort": 5000,
                                "protocol": "TCP"
                            }],
                            "resources": self.config.resources or {
                                "requests": {"memory": "128Mi", "cpu": "100m"},
                                "limits": {"memory": "256Mi", "cpu": "200m"}
                            },
                            "livenessProbe": {
                                "httpGet": {
                                    "path": "/health",
                                    "port": 5000
                                },
                                "initialDelaySeconds": 30,
                                "periodSeconds": 10
                            },
                            "readinessProbe": {
                                "httpGet": {
                                    "path": "/ready",
                                    "port": 5000
                                },
                                "initialDelaySeconds": 5,
                                "periodSeconds": 5
                            }
                        }]
                    }
                }
            }
        }


class BlueGreenDeployment:
    """藍綠部署策略"""
    
    def __init__(self, k8s_manager: KubernetesManager, config: DeploymentConfig):
        self.k8s = k8s_manager
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def deploy(self) -> bool:
        """執行藍綠部署"""
        self.logger.info(f"開始藍綠部署: {self.config.app_name}")
        
        # 確定當前和新的顏色
        current_color = self._get_current_color()
        new_color = "green" if current_color == "blue" else "blue"
        
        self.logger.info(f"當前版本: {current_color}, 新版本: {new_color}")
        
        # 部署新版本
        if not self._deploy_color_version(new_color):
            return False
        
        # 健康檢查
        if not self._health_check_color(new_color):
            self.logger.error(f"{new_color} 版本健康檢查失敗")
            return False
        
        self.logger.info(f"藍綠部署 ({new_color}) 準備完成，等待流量切換")
        return True
    
    def switch_traffic(self) -> bool:
        """切換藍綠部署流量"""
        current_color = self._get_current_color()
        new_color = "green" if current_color == "blue" else "blue"
        
        # 更新 Service 選擇器
        service_patch = {
            "spec": {
                "selector": {
                    "app": self.config.app_name,
                    "color": new_color
                }
            }
        }
        
        # 這裡應該使用 kubectl patch，簡化示例
        self.logger.info(f"切換流量從 {current_color} 到 {new_color}")
        return True
    
    def _get_current_color(self) -> str:
        """取得當前部署顏色"""
        services = self.k8s.get_services()
        for service in services:
            if service["metadata"]["name"] == f"{self.config.app_name}-live":
                selector = service.get("spec", {}).get("selector", {})
                return selector.get("color", "blue")
        return "blue"
    
    def _deploy_color_version(self, color: str) -> bool:
        """部署指定顏色版本"""
        deployment_name = f"{self.config.app_name}-{color}"
        
        # 生成顏色特定的 Deployment
        deployment_manifest = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": deployment_name,
                "namespace": self.config.namespace,
                "labels": {
                    "app": self.config.app_name,
                    "color": color,
                    "version": self.config.version
                }
            },
            "spec": {
                "replicas": self.config.replicas,
                "selector": {
                    "matchLabels": {
                        "app": self.config.app_name,
                        "color": color
                    }
                },
                "template": {
                    "metadata": {
                        "labels": {
                            "app": self.config.app_name,
                            "color": color,
                            "version": self.config.version
                        }
                    },
                    "spec": {
                        "containers": [{
                            "name": self.config.app_name,
                            "image": f"registry.gitlab.com/project/{self.config.app_name}:{self.config.image_tag}",
                            "ports": [{"containerPort": 5000}],
                            "env": [
                                {"name": "DEPLOYMENT_COLOR", "value": color},
                                {"name": "APP_VERSION", "value": self.config.version}
                            ]
                        }]
                    }
                }
            }
        }
        
        # 寫入並套用 Manifest
        manifest_path = f"/tmp/{deployment_name}.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(deployment_manifest, f)
        
        if not self.k8s.apply_manifest(manifest_path):
            return False
        
        return self.k8s.rollout_status(deployment_name)
    
    def _health_check_color(self, color: str) -> bool:
        """檢查指定顏色版本的健康狀態"""
        deployment_name = f"{self.config.app_name}-{color}"
        
        # 取得 Pod 列表
        pods = self.k8s.get_pods(f"app={self.config.app_name},color={color}")
        
        if not pods:
            return False
        
        # 檢查所有 Pod 是否就緒
        for pod in pods:
            status = pod.get("status", {})
            if status.get("phase") != "Running":
                return False
            
            # 檢查就緒狀態
            conditions = status.get("conditions", [])
            ready = any(c.get("type") == "Ready" and c.get("status") == "True" 
                       for c in conditions)
            if not ready:
                return False
        
        return True


class CanaryDeployment:
    """金絲雀部署策略"""
    
    def __init__(self, k8s_manager: KubernetesManager, config: DeploymentConfig):
        self.k8s = k8s_manager
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def deploy(self, canary_percentage: int = 20) -> bool:
        """執行金絲雀部署"""
        self.logger.info(f"開始金絲雀部署: {self.config.app_name} ({canary_percentage}%)")
        
        # 計算金絲雀副本數
        canary_replicas = max(1, int(self.config.replicas * canary_percentage / 100))
        stable_replicas = self.config.replicas - canary_replicas
        
        # 部署金絲雀版本
        if not self._deploy_canary_version(canary_replicas):
            return False
        
        # 部署穩定版本（如果不存在）
        if not self._deploy_stable_version(stable_replicas):
            return False
        
        self.logger.info(f"金絲雀部署完成: {canary_replicas} 金絲雀, {stable_replicas} 穩定")
        return True
    
    def promote_canary(self) -> bool:
        """提升金絲雀版本為主版本"""
        self.logger.info("提升金絲雀版本為主版本")
        
        # 擴展金絲雀版本到全部副本
        if not self.k8s.scale_deployment(f"{self.config.app_name}-canary", self.config.replicas):
            return False
        
        # 等待擴展完成
        if not self.k8s.rollout_status(f"{self.config.app_name}-canary"):
            return False
        
        # 刪除舊的穩定版本
        self.k8s.delete_resource("deployment", f"{self.config.app_name}-stable")
        
        # 重命名金絲雀為主版本
        # 這裡簡化處理，實際應該更新標籤和選擇器
        
        return True
    
    def rollback_canary(self) -> bool:
        """回滾金絲雀部署"""
        self.logger.info("回滾金絲雀部署")
        
        # 刪除金絲雀版本
        if not self.k8s.delete_resource("deployment", f"{self.config.app_name}-canary"):
            return False
        
        # 擴展穩定版本到全部副本
        if not self.k8s.scale_deployment(f"{self.config.app_name}-stable", self.config.replicas):
            return False
        
        return True
    
    def _deploy_canary_version(self, replicas: int) -> bool:
        """部署金絲雀版本"""
        deployment_name = f"{self.config.app_name}-canary"
        
        deployment_manifest = {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": deployment_name,
                "namespace": self.config.namespace,
                "labels": {
                    "app": self.config.app_name,
                    "type": "canary",
                    "version": self.config.version
                }
            },
            "spec": {
                "replicas": replicas,
                "selector": {
                    "matchLabels": {
                        "app": self.config.app_name,
                        "type": "canary"
                    }
                },
                "template": {
                    "metadata": {
                        "labels": {
                            "app": self.config.app_name,
                            "type": "canary",
                            "version": self.config.version
                        }
                    },
                    "spec": {
                        "containers": [{
                            "name": self.config.app_name,
                            "image": f"registry.gitlab.com/project/{self.config.app_name}:{self.config.image_tag}",
                            "ports": [{"containerPort": 5000}],
                            "env": [
                                {"name": "DEPLOYMENT_TYPE", "value": "canary"},
                                {"name": "APP_VERSION", "value": self.config.version}
                            ]
                        }]
                    }
                }
            }
        }
        
        manifest_path = f"/tmp/{deployment_name}.yaml"
        with open(manifest_path, 'w') as f:
            yaml.dump(deployment_manifest, f)
        
        if not self.k8s.apply_manifest(manifest_path):
            return False
        
        return self.k8s.rollout_status(deployment_name)
    
    def _deploy_stable_version(self, replicas: int) -> bool:
        """部署穩定版本"""
        # 類似於 _deploy_canary_version，但使用 stable 標籤
        # 這裡簡化實作
        return True


class HealthChecker:
    """健康檢查器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def check_url_health(self, url: str, timeout: int = 30) -> Dict[str, Any]:
        """檢查 URL 健康狀態"""
        try:
            start_time = time.time()
            response = requests.get(f"{url}/health", timeout=timeout)
            end_time = time.time()
            
            return {
                "url": url,
                "status_code": response.status_code,
                "response_time": round((end_time - start_time) * 1000, 2),
                "healthy": response.status_code == 200,
                "timestamp": datetime.datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "url": url,
                "error": str(e),
                "healthy": False,
                "timestamp": datetime.datetime.now().isoformat()
            }
    
    def comprehensive_health_check(self, endpoints: List[str]) -> Dict[str, Any]:
        """執行全面健康檢查"""
        results = []
        
        for endpoint in endpoints:
            health_result = self.check_url_health(endpoint)
            results.append(health_result)
            
            # 額外檢查
            health_result.update(self._check_endpoint_details(endpoint))
        
        overall_healthy = all(r.get("healthy", False) for r in results)
        
        return {
            "timestamp": datetime.datetime.now().isoformat(),
            "overall_healthy": overall_healthy,
            "endpoints_checked": len(endpoints),
            "healthy_endpoints": sum(1 for r in results if r.get("healthy", False)),
            "results": results
        }
    
    def _check_endpoint_details(self, endpoint: str) -> Dict[str, Any]:
        """檢查端點詳細資訊"""
        details = {}
        
        try:
            # 檢查就緒狀態
            ready_response = requests.get(f"{endpoint}/ready", timeout=10)
            details["ready"] = ready_response.status_code == 200
        except:
            details["ready"] = False
        
        try:
            # 檢查版本資訊
            version_response = requests.get(f"{endpoint}/version", timeout=10)
            if version_response.status_code == 200:
                details["version_info"] = version_response.json()
        except:
            details["version_info"] = None
        
        return details


class DeploymentApp:
    """主要部署應用程式"""
    
    def __init__(self):
        self.k8s = KubernetesManager()
        self.helm = HelmManager()
        self.health_checker = HealthChecker()
        self.logger = self._setup_logging()
    
    def _setup_logging(self) -> logging.Logger:
        """設定日誌"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(__name__)
    
    def create_test_app(self) -> Flask:
        """建立測試用 Flask 應用"""
        app = Flask(__name__)
        
        @app.route('/')
        def index():
            return render_template_string('''
            <h1>🚀 Stage 7 - 部署策略應用</h1>
            <p>部署時間: {{ deployment_time }}</p>
            <p>版本: {{ version }}</p>
            <p>環境: {{ environment }}</p>
            <ul>
                <li><a href="/health">健康檢查</a></li>
                <li><a href="/ready">就緒檢查</a></li>
                <li><a href="/version">版本資訊</a></li>
                <li><a href="/metrics">指標</a></li>
            </ul>
            ''', 
            deployment_time=datetime.datetime.now().isoformat(),
            version=os.getenv('APP_VERSION', '7.0.0'),
            environment=os.getenv('ENVIRONMENT', 'development')
            )
        
        @app.route('/health')
        def health():
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.datetime.now().isoformat(),
                'version': os.getenv('APP_VERSION', '7.0.0'),
                'environment': os.getenv('ENVIRONMENT', 'development')
            })
        
        @app.route('/ready')
        def ready():
            return jsonify({
                'ready': True,
                'timestamp': datetime.datetime.now().isoformat()
            })
        
        @app.route('/version')
        def version():
            return jsonify({
                'version': os.getenv('APP_VERSION', '7.0.0'),
                'build_date': os.getenv('BUILD_DATE', ''),
                'git_commit': os.getenv('VCS_REF', ''),
                'deployment_color': os.getenv('DEPLOYMENT_COLOR', ''),
                'deployment_type': os.getenv('DEPLOYMENT_TYPE', '')
            })
        
        @app.route('/metrics')
        def metrics():
            return jsonify({
                'requests_total': 1000,
                'requests_per_second': 50,
                'error_rate': 0.01,
                'response_time_avg': 120
            })
        
        return app
    
    def deploy_with_strategy(self, config: DeploymentConfig) -> bool:
        """根據策略執行部署"""
        self.logger.info(f"使用 {config.strategy.value} 策略部署 {config.app_name}")
        
        if config.strategy == DeploymentStrategy.ROLLING:
            deployer = RollingDeployment(self.k8s, config)
            return deployer.deploy()
        
        elif config.strategy == DeploymentStrategy.BLUE_GREEN:
            deployer = BlueGreenDeployment(self.k8s, config)
            return deployer.deploy()
        
        elif config.strategy == DeploymentStrategy.CANARY:
            deployer = CanaryDeployment(self.k8s, config)
            return deployer.deploy()
        
        else:
            self.logger.error(f"不支援的部署策略: {config.strategy}")
            return False
    
    def smoke_test(self, environment: str) -> bool:
        """執行煙霧測試"""
        self.logger.info(f"執行 {environment} 環境煙霧測試")
        
        # 根據環境決定測試 URL
        test_urls = {
            "development": ["http://dev.deployment-app.example.com"],
            "staging": ["http://staging.deployment-app.example.com"],
            "production": ["http://deployment-app.example.com"]
        }
        
        urls = test_urls.get(environment, [])
        if not urls:
            self.logger.error(f"未知環境: {environment}")
            return False
        
        # 執行健康檢查
        results = self.health_checker.comprehensive_health_check(urls)
        
        if results["overall_healthy"]:
            self.logger.info("煙霧測試通過")
            return True
        else:
            self.logger.error("煙霧測試失敗")
            return False
    
    def canary_test(self, canary_url: str, production_url: str, percentage: int) -> bool:
        """執行金絲雀測試"""
        self.logger.info(f"執行金絲雀測試: {percentage}% 流量")
        
        # 測試金絲雀版本
        canary_result = self.health_checker.check_url_health(canary_url)
        
        # 測試生產版本
        production_result = self.health_checker.check_url_health(production_url)
        
        # 比較效能
        if (canary_result["healthy"] and production_result["healthy"]):
            canary_time = canary_result.get("response_time", 0)
            production_time = production_result.get("response_time", 0)
            
            # 金絲雀版本不應該比生產版本慢太多
            if canary_time <= production_time * 1.5:
                self.logger.info("金絲雀測試通過")
                return True
        
        self.logger.error("金絲雀測試失敗")
        return False
    
    def start_server(self) -> bool:
        """啟動測試伺服器"""
        self.logger.info("啟動部署策略測試伺服器")
        
        try:
            app = self.create_test_app()
            app.run(host='0.0.0.0', port=5000, debug=False)
            return True
        except Exception as e:
            self.logger.error(f"啟動伺服器失敗: {e}")
            return False


def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='Stage 7 - 部署策略應用程式')
    parser.add_argument('--deploy', action='store_true', help='執行部署')
    parser.add_argument('--strategy', choices=['rolling', 'blue-green', 'canary'], 
                       default='rolling', help='部署策略')
    parser.add_argument('--environment', choices=['development', 'staging', 'production'], 
                       default='development', help='部署環境')
    parser.add_argument('--smoke-test', action='store_true', help='執行煙霧測試')
    parser.add_argument('--canary-test', action='store_true', help='執行金絲雀測試')
    parser.add_argument('--canary-url', help='金絲雀版本 URL')
    parser.add_argument('--production-url', help='生產版本 URL')
    parser.add_argument('--percentage', type=int, default=20, help='金絲雀流量百分比')
    parser.add_argument('--health-check', action='store_true', help='執行健康檢查')
    parser.add_argument('--comprehensive-health-check', action='store_true', help='執行全面健康檢查')
    parser.add_argument('--endpoints', nargs='+', help='要檢查的端點清單')
    parser.add_argument('--start-server', action='store_true', help='啟動測試伺服器')
    parser.add_argument('--app-name', default='deployment-app', help='應用程式名稱')
    parser.add_argument('--version', default='7.0.0', help='應用程式版本')
    parser.add_argument('--replicas', type=int, default=3, help='副本數量')
    parser.add_argument('--image-tag', default='latest', help='容器映像標籤')
    parser.add_argument('--namespace', default='default', help='Kubernetes 命名空間')
    
    args = parser.parse_args()
    
    try:
        print("🚀 Stage 7 - 部署策略和容器化應用程式")
        print("=" * 60)
        
        app = DeploymentApp()
        
        if args.deploy:
            # 建立部署配置
            config = DeploymentConfig(
                app_name=args.app_name,
                version=args.version,
                environment=EnvironmentType(args.environment),
                strategy=DeploymentStrategy(args.strategy.replace('-', '_')),
                replicas=args.replicas,
                image_tag=args.image_tag,
                namespace=args.namespace
            )
            
            success = app.deploy_with_strategy(config)
            
        elif args.smoke_test:
            success = app.smoke_test(args.environment)
            
        elif args.canary_test:
            if not args.canary_url or not args.production_url:
                print("❌ 金絲雀測試需要 --canary-url 和 --production-url 參數")
                sys.exit(1)
            success = app.canary_test(args.canary_url, args.production_url, args.percentage)
            
        elif args.comprehensive_health_check:
            if not args.endpoints:
                print("❌ 全面健康檢查需要 --endpoints 參數")
                sys.exit(1)
            results = app.health_checker.comprehensive_health_check(args.endpoints)
            print(json.dumps(results, indent=2, ensure_ascii=False))
            success = results["overall_healthy"]
            
        elif args.start_server:
            success = app.start_server()
            
        else:
            print("請指定要執行的操作。使用 --help 查看可用選項。")
            sys.exit(1)
        
        if success:
            print(f"\n🎉 操作完成！")
            sys.exit(0)
        else:
            print(f"\n❌ 操作失敗！")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ 執行錯誤：{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

