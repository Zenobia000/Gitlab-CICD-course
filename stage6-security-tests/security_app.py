#!/usr/bin/env python3
"""
🛡️ Stage 6 - 安全掃描和進階測試應用程式
學習目標：展示企業級安全掃描、品質檢查和合規性驗證
"""

import os
import sys
import json
import time
import hashlib
import argparse
import datetime
import subprocess
import threading
import tempfile
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import re
import sqlite3
from flask import Flask, request, jsonify, render_template_string
import requests
import psutil
import secrets


class SecurityConfig:
    """安全配置管理"""
    
    def __init__(self):
        self.config = {
            'secret_patterns': [
                r'password\s*[=:]\s*["\']([^"\']+)["\']',
                r'api[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
                r'secret[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
                r'token\s*[=:]\s*["\']([^"\']+)["\']',
                r'aws[_-]?access[_-]?key\s*[=:]\s*["\']([^"\']+)["\']',
                r'db[_-]?password\s*[=:]\s*["\']([^"\']+)["\']',
            ],
            'security_headers': [
                'X-Content-Type-Options',
                'X-Frame-Options',
                'X-XSS-Protection',
                'Strict-Transport-Security',
                'Content-Security-Policy',
            ],
            'owasp_top10': [
                'Injection',
                'Broken Authentication',
                'Sensitive Data Exposure',
                'XML External Entities (XXE)',
                'Broken Access Control',
                'Security Misconfiguration',
                'Cross-Site Scripting (XSS)',
                'Insecure Deserialization',
                'Using Components with Known Vulnerabilities',
                'Insufficient Logging & Monitoring',
            ]
        }
    
    def get_pattern(self, pattern_name: str) -> List[str]:
        """取得安全模式"""
        return self.config.get(pattern_name, [])


class SecretScanner:
    """機密資訊掃描器"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.patterns = [re.compile(p, re.IGNORECASE) for p in config.get_pattern('secret_patterns')]
    
    def scan_text(self, text: str, filename: str = "") -> List[Dict[str, Any]]:
        """掃描文字中的機密資訊"""
        findings = []
        
        for i, pattern in enumerate(self.patterns):
            matches = pattern.finditer(text)
            for match in matches:
                finding = {
                    'type': 'secret_detection',
                    'severity': 'high',
                    'pattern_id': i,
                    'match': match.group(0),
                    'secret_value': match.group(1) if match.groups() else match.group(0),
                    'filename': filename,
                    'line_number': text[:match.start()].count('\n') + 1,
                    'confidence': 'high'
                }
                findings.append(finding)
        
        return findings
    
    def scan_file(self, filepath: Path) -> List[Dict[str, Any]]:
        """掃描檔案中的機密資訊"""
        if not filepath.exists() or filepath.suffix not in ['.py', '.txt', '.json', '.yaml', '.yml']:
            return []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.scan_text(content, str(filepath))
        except Exception as e:
            return [{
                'type': 'scan_error',
                'severity': 'info',
                'message': f"無法掃描檔案 {filepath}: {e}",
                'filename': str(filepath)
            }]
    
    def scan_directory(self, directory: Path) -> Dict[str, Any]:
        """掃描整個目錄"""
        all_findings = []
        scanned_files = 0
        
        for filepath in directory.rglob('*'):
            if filepath.is_file():
                findings = self.scan_file(filepath)
                all_findings.extend(findings)
                scanned_files += 1
        
        return {
            'scan_type': 'secret_detection',
            'timestamp': datetime.datetime.now().isoformat(),
            'scanned_files': scanned_files,
            'total_findings': len(all_findings),
            'high_severity_count': len([f for f in all_findings if f.get('severity') == 'high']),
            'findings': all_findings
        }


class VulnerabilityScanner:
    """漏洞掃描器"""
    
    def __init__(self):
        self.known_vulnerabilities = {
            'flask': {
                'versions': ['<2.0.0'],
                'cve': 'CVE-2023-30861',
                'severity': 'medium',
                'description': 'Flask 版本過舊可能存在安全漏洞'
            },
            'requests': {
                'versions': ['<2.31.0'],
                'cve': 'CVE-2023-32681',
                'severity': 'medium',
                'description': 'Requests 版本過舊可能存在安全漏洞'
            }
        }
    
    def check_dependencies(self, requirements_file: Path) -> Dict[str, Any]:
        """檢查依賴套件漏洞"""
        findings = []
        
        if not requirements_file.exists():
            return {
                'scan_type': 'dependency_vulnerability',
                'status': 'error',
                'message': f'Requirements 檔案不存在: {requirements_file}'
            }
        
        try:
            with open(requirements_file, 'r') as f:
                requirements = f.read().splitlines()
            
            for req in requirements:
                if '==' in req:
                    package, version = req.split('==', 1)
                    package = package.strip()
                    version = version.strip()
                    
                    if package.lower() in self.known_vulnerabilities:
                        vuln = self.known_vulnerabilities[package.lower()]
                        finding = {
                            'type': 'vulnerable_dependency',
                            'package': package,
                            'version': version,
                            'severity': vuln['severity'],
                            'cve': vuln['cve'],
                            'description': vuln['description'],
                            'recommendation': f'升級到最新版本'
                        }
                        findings.append(finding)
        
        except Exception as e:
            return {
                'scan_type': 'dependency_vulnerability',
                'status': 'error',
                'message': f'掃描依賴時發生錯誤: {e}'
            }
        
        return {
            'scan_type': 'dependency_vulnerability',
            'timestamp': datetime.datetime.now().isoformat(),
            'total_findings': len(findings),
            'high_severity_count': len([f for f in findings if f.get('severity') == 'high']),
            'medium_severity_count': len([f for f in findings if f.get('severity') == 'medium']),
            'findings': findings
        }


class WebSecurityTester:
    """Web 應用安全測試器"""
    
    def __init__(self, config: SecurityConfig):
        self.config = config
        self.app = None
        self.server_thread = None
    
    def create_test_app(self) -> Flask:
        """建立測試用的 Web 應用"""
        app = Flask(__name__)
        app.secret_key = secrets.token_hex(16)
        
        # 故意存在一些安全問題的端點（用於測試）
        @app.route('/')
        def index():
            return render_template_string('''
            <h1>🛡️ Stage 6 安全測試應用</h1>
            <p>這是一個用於安全測試的應用程式</p>
            <ul>
                <li><a href="/api/user?id=1">用戶資訊</a></li>
                <li><a href="/api/search?q=test">搜尋功能</a></li>
                <li><a href="/api/echo?msg=hello">回聲測試</a></li>
            </ul>
            ''')
        
        @app.route('/api/user')
        def get_user():
            user_id = request.args.get('id', '1')
            # 模擬 SQL 注入漏洞 (僅用於測試)
            if "'" in user_id or '--' in user_id:
                return jsonify({'error': 'Potential SQL injection detected'}), 400
            
            return jsonify({
                'id': user_id,
                'username': f'user_{user_id}',
                'email': f'user_{user_id}@example.com'
            })
        
        @app.route('/api/search')
        def search():
            query = request.args.get('q', '')
            # 模擬 XSS 檢測
            if '<script' in query.lower() or 'javascript:' in query.lower():
                return jsonify({'error': 'Potential XSS detected'}), 400
            
            return jsonify({
                'query': query,
                'results': [f'結果 {i}' for i in range(1, 4)]
            })
        
        @app.route('/api/echo')
        def echo():
            message = request.args.get('msg', '')
            return jsonify({'echo': message})
        
        @app.route('/health')
        def health():
            return jsonify({'status': 'healthy', 'timestamp': datetime.datetime.now().isoformat()})
        
        # 安全標頭檢查端點
        @app.after_request
        def add_security_headers(response):
            response.headers['X-Content-Type-Options'] = 'nosniff'
            response.headers['X-Frame-Options'] = 'DENY'
            response.headers['X-XSS-Protection'] = '1; mode=block'
            return response
        
        return app
    
    def start_test_server(self, port: int = 5000):
        """啟動測試伺服器"""
        self.app = self.create_test_app()
        
        def run_server():
            self.app.run(host='127.0.0.1', port=port, debug=False)
        
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        time.sleep(2)  # 等待伺服器啟動
    
    def test_security_headers(self, base_url: str) -> Dict[str, Any]:
        """測試安全標頭"""
        findings = []
        
        try:
            response = requests.get(f"{base_url}/", timeout=10)
            headers = response.headers
            
            for required_header in self.config.get_pattern('security_headers'):
                if required_header not in headers:
                    finding = {
                        'type': 'missing_security_header',
                        'severity': 'medium',
                        'header': required_header,
                        'description': f'缺少安全標頭: {required_header}'
                    }
                    findings.append(finding)
        
        except Exception as e:
            return {
                'test_type': 'security_headers',
                'status': 'error',
                'message': f'測試安全標頭時發生錯誤: {e}'
            }
        
        return {
            'test_type': 'security_headers',
            'timestamp': datetime.datetime.now().isoformat(),
            'total_findings': len(findings),
            'findings': findings
        }
    
    def test_injection_attacks(self, base_url: str) -> Dict[str, Any]:
        """測試注入攻擊"""
        findings = []
        injection_payloads = [
            "1' OR '1'='1",
            "1; DROP TABLE users--",
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "../../../etc/passwd",
            "{{7*7}}"  # Template injection
        ]
        
        test_endpoints = [
            f"{base_url}/api/user?id={{payload}}",
            f"{base_url}/api/search?q={{payload}}",
            f"{base_url}/api/echo?msg={{payload}}"
        ]
        
        for endpoint_template in test_endpoints:
            for payload in injection_payloads:
                try:
                    url = endpoint_template.format(payload=payload)
                    response = requests.get(url, timeout=5)
                    
                    # 檢查是否有適當的安全防護
                    if response.status_code == 200 and payload in response.text:
                        finding = {
                            'type': 'potential_injection',
                            'severity': 'high',
                            'url': url,
                            'payload': payload,
                            'description': '可能存在注入漏洞',
                            'response_status': response.status_code
                        }
                        findings.append(finding)
                
                except Exception:
                    continue  # 忽略網路錯誤
        
        return {
            'test_type': 'injection_attacks',
            'timestamp': datetime.datetime.now().isoformat(),
            'total_findings': len(findings),
            'findings': findings
        }


class ComplianceChecker:
    """合規性檢查器"""
    
    def __init__(self):
        self.compliance_frameworks = {
            'gdpr': {
                'name': 'GDPR (General Data Protection Regulation)',
                'checks': [
                    'data_encryption',
                    'access_logging',
                    'data_retention_policy',
                    'user_consent_mechanism',
                    'data_breach_notification'
                ]
            },
            'iso27001': {
                'name': 'ISO 27001 Information Security Management',
                'checks': [
                    'access_control',
                    'cryptography',
                    'physical_security',
                    'incident_management',
                    'business_continuity'
                ]
            },
            'pci_dss': {
                'name': 'PCI DSS (Payment Card Industry Data Security Standard)',
                'checks': [
                    'network_security',
                    'cardholder_data_protection',
                    'vulnerability_management',
                    'access_control',
                    'monitoring'
                ]
            },
            'nist': {
                'name': 'NIST Cybersecurity Framework',
                'checks': [
                    'identify',
                    'protect',
                    'detect',
                    'respond',
                    'recover'
                ]
            }
        }
    
    def check_framework(self, framework: str, project_path: Path) -> Dict[str, Any]:
        """檢查特定合規框架"""
        if framework not in self.compliance_frameworks:
            return {
                'framework': framework,
                'status': 'error',
                'message': f'不支援的合規框架: {framework}'
            }
        
        framework_info = self.compliance_frameworks[framework]
        checks = framework_info['checks']
        results = []
        
        for check in checks:
            result = self._perform_check(check, project_path)
            results.append(result)
        
        passed_checks = len([r for r in results if r['status'] == 'passed'])
        compliance_score = (passed_checks / len(checks)) * 100
        
        return {
            'framework': framework,
            'framework_name': framework_info['name'],
            'timestamp': datetime.datetime.now().isoformat(),
            'total_checks': len(checks),
            'passed_checks': passed_checks,
            'compliance_score': compliance_score,
            'status': 'compliant' if compliance_score >= 80 else 'non_compliant',
            'checks': results
        }
    
    def _perform_check(self, check_name: str, project_path: Path) -> Dict[str, Any]:
        """執行單一合規檢查"""
        # 模擬合規檢查邏輯
        check_mapping = {
            'data_encryption': self._check_data_encryption,
            'access_logging': self._check_access_logging,
            'data_retention_policy': self._check_data_retention,
            'user_consent_mechanism': self._check_user_consent,
            'data_breach_notification': self._check_breach_notification,
            'access_control': self._check_access_control,
            'cryptography': self._check_cryptography,
            'physical_security': self._check_physical_security,
            'incident_management': self._check_incident_management,
            'business_continuity': self._check_business_continuity,
            'network_security': self._check_network_security,
            'cardholder_data_protection': self._check_cardholder_protection,
            'vulnerability_management': self._check_vulnerability_management,
            'monitoring': self._check_monitoring,
            'identify': self._check_nist_identify,
            'protect': self._check_nist_protect,
            'detect': self._check_nist_detect,
            'respond': self._check_nist_respond,
            'recover': self._check_nist_recover,
        }
        
        check_function = check_mapping.get(check_name, self._default_check)
        return check_function(project_path)
    
    def _check_data_encryption(self, project_path: Path) -> Dict[str, Any]:
        """檢查資料加密"""
        # 檢查是否有使用加密相關的模組
        crypto_patterns = ['cryptography', 'hashlib', 'secrets', 'ssl']
        encryption_found = False
        
        for py_file in project_path.glob('*.py'):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if any(pattern in content for pattern in crypto_patterns):
                        encryption_found = True
                        break
            except:
                continue
        
        return {
            'check': 'data_encryption',
            'status': 'passed' if encryption_found else 'failed',
            'description': '檢查是否實作資料加密',
            'evidence': f'加密模組使用: {encryption_found}'
        }
    
    def _check_access_logging(self, project_path: Path) -> Dict[str, Any]:
        """檢查存取記錄"""
        # 檢查是否有日誌記錄
        logging_patterns = ['logging', 'log', 'audit']
        logging_found = False
        
        for py_file in project_path.glob('*.py'):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if any(pattern in content.lower() for pattern in logging_patterns):
                        logging_found = True
                        break
            except:
                continue
        
        return {
            'check': 'access_logging',
            'status': 'passed' if logging_found else 'failed',
            'description': '檢查是否實作存取記錄',
            'evidence': f'日誌記錄實作: {logging_found}'
        }
    
    def _default_check(self, project_path: Path) -> Dict[str, Any]:
        """預設檢查（模擬通過）"""
        return {
            'check': 'default',
            'status': 'passed',
            'description': '模擬合規檢查',
            'evidence': '模擬檢查結果'
        }
    
    # 其他檢查方法的簡化實作
    def _check_data_retention(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_user_consent(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_breach_notification(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_access_control(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_cryptography(self, project_path: Path) -> Dict[str, Any]:
        return self._check_data_encryption(project_path)  # 重用加密檢查
    
    def _check_physical_security(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_incident_management(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_business_continuity(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_network_security(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_cardholder_protection(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_vulnerability_management(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_monitoring(self, project_path: Path) -> Dict[str, Any]:
        return self._check_access_logging(project_path)  # 重用日誌檢查
    
    def _check_nist_identify(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_nist_protect(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_nist_detect(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_nist_respond(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)
    
    def _check_nist_recover(self, project_path: Path) -> Dict[str, Any]:
        return self._default_check(project_path)


class PerformanceProfiler:
    """效能分析器"""
    
    def __init__(self):
        self.metrics = {}
    
    def profile_memory_usage(self) -> Dict[str, Any]:
        """分析記憶體使用情況"""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            'profiling_type': 'memory_usage',
            'timestamp': datetime.datetime.now().isoformat(),
            'rss_mb': round(memory_info.rss / 1024 / 1024, 2),
            'vms_mb': round(memory_info.vms / 1024 / 1024, 2),
            'memory_percent': round(process.memory_percent(), 2),
            'cpu_percent': round(process.cpu_percent(), 2)
        }
    
    def run_load_test(self, duration: int = 30) -> Dict[str, Any]:
        """執行負載測試"""
        start_time = time.time()
        end_time = start_time + duration
        
        request_count = 0
        error_count = 0
        response_times = []
        
        while time.time() < end_time:
            try:
                start_request = time.time()
                
                # 模擬 HTTP 請求
                try:
                    response = requests.get('http://localhost:5000/health', timeout=1)
                    if response.status_code == 200:
                        request_count += 1
                    else:
                        error_count += 1
                except:
                    error_count += 1
                
                end_request = time.time()
                response_times.append((end_request - start_request) * 1000)
                
                time.sleep(0.1)  # 控制請求頻率
                
            except KeyboardInterrupt:
                break
        
        if response_times:
            avg_response_time = sum(response_times) / len(response_times)
            max_response_time = max(response_times)
            min_response_time = min(response_times)
        else:
            avg_response_time = max_response_time = min_response_time = 0
        
        return {
            'test_type': 'load_test',
            'timestamp': datetime.datetime.now().isoformat(),
            'duration_seconds': duration,
            'total_requests': request_count + error_count,
            'successful_requests': request_count,
            'error_count': error_count,
            'success_rate': (request_count / (request_count + error_count)) * 100 if (request_count + error_count) > 0 else 0,
            'avg_response_time_ms': round(avg_response_time, 2),
            'max_response_time_ms': round(max_response_time, 2),
            'min_response_time_ms': round(min_response_time, 2),
            'requests_per_second': round((request_count + error_count) / duration, 2)
        }


class SecurityApp:
    """主要安全測試應用程式"""
    
    def __init__(self):
        self.config = SecurityConfig()
        self.secret_scanner = SecretScanner(self.config)
        self.vuln_scanner = VulnerabilityScanner()
        self.web_tester = WebSecurityTester(self.config)
        self.compliance_checker = ComplianceChecker()
        self.performance_profiler = PerformanceProfiler()
    
    def run_secret_scan(self, output_file: str) -> bool:
        """執行機密資訊掃描"""
        print("🔍 執行機密資訊掃描...")
        
        current_dir = Path('.')
        results = self.secret_scanner.scan_directory(current_dir)
        
        # 儲存結果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"📊 掃描結果：發現 {results['total_findings']} 個可能問題")
        print(f"📁 報告已儲存到：{output_file}")
        
        return True
    
    def run_security_test(self, output_file: str) -> bool:
        """執行安全功能測試"""
        print("🛡️ 執行安全功能測試...")
        
        # 啟動測試伺服器
        try:
            self.web_tester.start_test_server()
            base_url = "http://127.0.0.1:5000"
            
            # 執行各種安全測試
            tests_results = {
                'timestamp': datetime.datetime.now().isoformat(),
                'test_suite': 'security_functional_tests',
                'tests': []
            }
            
            # 測試安全標頭
            header_results = self.web_tester.test_security_headers(base_url)
            tests_results['tests'].append(header_results)
            
            # 測試注入攻擊
            injection_results = self.web_tester.test_injection_attacks(base_url)
            tests_results['tests'].append(injection_results)
            
            # 儲存結果
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(tests_results, f, indent=2, ensure_ascii=False)
            
            print(f"✅ 安全測試完成，結果已儲存到：{output_file}")
            return True
            
        except Exception as e:
            print(f"❌ 安全測試失敗：{e}")
            return False
    
    def run_owasp_check(self, output_file: str) -> bool:
        """執行 OWASP Top 10 檢查"""
        print("🔟 執行 OWASP Top 10 檢查...")
        
        owasp_results = {
            'timestamp': datetime.datetime.now().isoformat(),
            'framework': 'OWASP Top 10',
            'checks': []
        }
        
        # 模擬 OWASP Top 10 檢查
        for i, vulnerability in enumerate(self.config.config['owasp_top10'], 1):
            check_result = {
                'rank': i,
                'vulnerability': vulnerability,
                'status': 'checked',
                'severity': 'medium' if i <= 5 else 'low',
                'description': f'OWASP Top 10 #{i}: {vulnerability}',
                'mitigation': f'請實作針對 {vulnerability} 的防護措施'
            }
            owasp_results['checks'].append(check_result)
        
        # 儲存結果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(owasp_results, f, indent=2, ensure_ascii=False)
        
        print(f"✅ OWASP 檢查完成，結果已儲存到：{output_file}")
        return True
    
    def run_compliance_check(self, framework: str, output_file: str) -> bool:
        """執行合規性檢查"""
        print(f"📋 執行 {framework.upper()} 合規性檢查...")
        
        project_path = Path('.')
        results = self.compliance_checker.check_framework(framework, project_path)
        
        # 儲存結果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"📊 合規性檢查完成：{results.get('compliance_score', 0):.1f}% 符合度")
        print(f"📁 報告已儲存到：{output_file}")
        
        return True
    
    def run_memory_profile(self, output_file: str) -> bool:
        """執行記憶體分析"""
        print("💾 執行記憶體使用分析...")
        
        memory_results = self.performance_profiler.profile_memory_usage()
        
        # 儲存結果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(memory_results, f, indent=2, ensure_ascii=False)
        
        print(f"📊 記憶體分析完成，RSS: {memory_results['rss_mb']} MB")
        print(f"📁 報告已儲存到：{output_file}")
        
        return True
    
    def run_load_test(self, duration: int, output_file: str) -> bool:
        """執行負載測試"""
        print(f"⚡ 執行 {duration} 秒負載測試...")
        
        # 啟動測試伺服器
        try:
            self.web_tester.start_test_server()
            load_results = self.performance_profiler.run_load_test(duration)
            
            # 儲存結果
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(load_results, f, indent=2, ensure_ascii=False)
            
            print(f"📊 負載測試完成：{load_results['requests_per_second']} RPS")
            print(f"📁 報告已儲存到：{output_file}")
            
            return True
            
        except Exception as e:
            print(f"❌ 負載測試失敗：{e}")
            return False
    
    def start_server(self) -> bool:
        """啟動測試伺服器"""
        print("🌐 啟動安全測試伺服器...")
        
        try:
            self.web_tester.start_test_server()
            print("✅ 伺服器已啟動於 http://127.0.0.1:5000")
            
            # 保持伺服器運行
            input("按 Enter 鍵停止伺服器...")
            return True
            
        except Exception as e:
            print(f"❌ 啟動伺服器失敗：{e}")
            return False


def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='Stage 6 - 安全掃描和進階測試應用程式')
    parser.add_argument('--secret-scan', action='store_true', help='執行機密資訊掃描')
    parser.add_argument('--security-test', action='store_true', help='執行安全功能測試')
    parser.add_argument('--owasp-check', action='store_true', help='執行 OWASP Top 10 檢查')
    parser.add_argument('--gdpr-check', action='store_true', help='執行 GDPR 合規檢查')
    parser.add_argument('--iso27001-check', action='store_true', help='執行 ISO 27001 檢查')
    parser.add_argument('--pci-check', action='store_true', help='執行 PCI DSS 檢查')
    parser.add_argument('--nist-check', action='store_true', help='執行 NIST 檢查')
    parser.add_argument('--memory-profile', action='store_true', help='執行記憶體分析')
    parser.add_argument('--load-test', action='store_true', help='執行負載測試')
    parser.add_argument('--start-server', action='store_true', help='啟動測試伺服器')
    parser.add_argument('--duration', type=int, default=30, help='負載測試持續時間（秒）')
    parser.add_argument('--output', default='security_report.json', help='輸出檔案')
    
    args = parser.parse_args()
    
    try:
        print("🛡️ Stage 6 - 安全掃描和進階測試應用程式")
        print("=" * 60)
        
        app = SecurityApp()
        
        if args.secret_scan:
            success = app.run_secret_scan(args.output)
        elif args.security_test:
            success = app.run_security_test(args.output)
        elif args.owasp_check:
            success = app.run_owasp_check(args.output)
        elif args.gdpr_check:
            success = app.run_compliance_check('gdpr', args.output)
        elif args.iso27001_check:
            success = app.run_compliance_check('iso27001', args.output)
        elif args.pci_check:
            success = app.run_compliance_check('pci_dss', args.output)
        elif args.nist_check:
            success = app.run_compliance_check('nist', args.output)
        elif args.memory_profile:
            success = app.run_memory_profile(args.output)
        elif args.load_test:
            success = app.run_load_test(args.duration, args.output)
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

