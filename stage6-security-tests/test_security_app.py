#!/usr/bin/env python3
"""
🧪 Stage 6 - 安全掃描和進階測試應用程式測試
學習目標：測試安全掃描、合規性檢查和效能分析功能
"""

import os
import json
import time
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open
import requests

from security_app import (
    SecurityConfig, SecretScanner, VulnerabilityScanner,
    WebSecurityTester, ComplianceChecker, PerformanceProfiler, SecurityApp
)


class TestSecurityConfig:
    """安全配置測試"""

    def test_config_initialization(self):
        """測試配置初始化"""
        config = SecurityConfig()
        
        assert 'secret_patterns' in config.config
        assert 'security_headers' in config.config
        assert 'owasp_top10' in config.config
        
        # 檢查 OWASP Top 10 是否有10項
        assert len(config.config['owasp_top10']) == 10

    def test_get_pattern(self):
        """測試取得模式"""
        config = SecurityConfig()
        
        patterns = config.get_pattern('secret_patterns')
        assert isinstance(patterns, list)
        assert len(patterns) > 0
        
        # 測試不存在的模式
        empty_patterns = config.get_pattern('non_existent')
        assert empty_patterns == []


class TestSecretScanner:
    """機密掃描器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.config = SecurityConfig()
        self.scanner = SecretScanner(self.config)

    def test_scan_text_with_secrets(self):
        """測試掃描包含機密的文字"""
        test_text = '''
        password = "super_secret_password"
        api_key = "sk-1234567890abcdef"
        secret_key = "my-secret-key-123"
        normal_text = "this is fine"
        '''
        
        findings = self.scanner.scan_text(test_text, "test.py")
        
        # 應該找到3個機密
        assert len(findings) >= 3
        
        # 檢查找到的機密類型
        secret_values = [f['secret_value'] for f in findings]
        assert "super_secret_password" in secret_values
        assert "sk-1234567890abcdef" in secret_values
        assert "my-secret-key-123" in secret_values

    def test_scan_text_without_secrets(self):
        """測試掃描不包含機密的文字"""
        test_text = '''
        def hello_world():
            print("Hello, World!")
            return "This is a normal function"
        '''
        
        findings = self.scanner.scan_text(test_text, "test.py")
        
        # 不應該找到任何機密
        assert len(findings) == 0

    def test_scan_file_not_exists(self):
        """測試掃描不存在的檔案"""
        non_existent_file = Path("non_existent_file.py")
        findings = self.scanner.scan_file(non_existent_file)
        
        # 應該回傳空列表
        assert findings == []

    def test_scan_file_with_secrets(self):
        """測試掃描包含機密的檔案"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write('password = "secret123"\napi_key = "test-api-key"')
            temp_file = Path(f.name)
        
        try:
            findings = self.scanner.scan_file(temp_file)
            assert len(findings) >= 2
        finally:
            temp_file.unlink()  # 清理檔案

    def test_scan_directory(self):
        """測試掃描目錄"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 建立測試檔案
            test_file = temp_path / "test.py"
            test_file.write_text('password = "secret123"')
            
            results = self.scanner.scan_directory(temp_path)
            
            assert 'scan_type' in results
            assert results['scan_type'] == 'secret_detection'
            assert 'scanned_files' in results
            assert 'total_findings' in results
            assert results['scanned_files'] >= 1


class TestVulnerabilityScanner:
    """漏洞掃描器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.scanner = VulnerabilityScanner()

    def test_check_dependencies_file_not_exists(self):
        """測試檢查不存在的依賴檔案"""
        non_existent_file = Path("non_existent_requirements.txt")
        result = self.scanner.check_dependencies(non_existent_file)
        
        assert result['scan_type'] == 'dependency_vulnerability'
        assert result['status'] == 'error'

    def test_check_dependencies_with_vulnerabilities(self):
        """測試檢查包含漏洞的依賴"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write('flask==1.0.0\nrequests==2.20.0\nsafe_package==1.0.0')
            temp_file = Path(f.name)
        
        try:
            result = self.scanner.check_dependencies(temp_file)
            
            assert result['scan_type'] == 'dependency_vulnerability'
            assert 'findings' in result
            
            # 檢查是否找到已知漏洞
            vulnerable_packages = [f['package'] for f in result['findings']]
            assert 'flask' in vulnerable_packages or 'requests' in vulnerable_packages
        
        finally:
            temp_file.unlink()

    def test_check_dependencies_safe(self):
        """測試檢查安全的依賴"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write('safe_package==1.0.0\nanother_safe==2.0.0')
            temp_file = Path(f.name)
        
        try:
            result = self.scanner.check_dependencies(temp_file)
            
            assert result['scan_type'] == 'dependency_vulnerability'
            assert len(result['findings']) == 0
        
        finally:
            temp_file.unlink()


class TestWebSecurityTester:
    """Web 安全測試器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.config = SecurityConfig()
        self.web_tester = WebSecurityTester(self.config)

    def test_create_test_app(self):
        """測試建立測試應用"""
        app = self.web_tester.create_test_app()
        
        assert app is not None
        assert app.secret_key is not None

    @patch('requests.get')
    def test_security_headers_missing(self, mock_get):
        """測試缺少安全標頭的情況"""
        # 模擬沒有安全標頭的回應
        mock_response = MagicMock()
        mock_response.headers = {}
        mock_get.return_value = mock_response
        
        result = self.web_tester.test_security_headers("http://test.com")
        
        assert result['test_type'] == 'security_headers'
        assert len(result['findings']) > 0

    @patch('requests.get')
    def test_security_headers_present(self, mock_get):
        """測試存在安全標頭的情況"""
        # 模擬有安全標頭的回應
        mock_response = MagicMock()
        mock_response.headers = {
            'X-Content-Type-Options': 'nosniff',
            'X-Frame-Options': 'DENY',
            'X-XSS-Protection': '1; mode=block',
            'Strict-Transport-Security': 'max-age=31536000',
            'Content-Security-Policy': "default-src 'self'"
        }
        mock_get.return_value = mock_response
        
        result = self.web_tester.test_security_headers("http://test.com")
        
        assert result['test_type'] == 'security_headers'
        assert len(result['findings']) == 0

    @patch('requests.get')
    def test_injection_attacks(self, mock_get):
        """測試注入攻擊檢測"""
        # 模擬有漏洞的回應（返回攻擊載荷）
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "1' OR '1'='1"
        mock_get.return_value = mock_response
        
        result = self.web_tester.test_injection_attacks("http://test.com")
        
        assert result['test_type'] == 'injection_attacks'
        # 應該檢測到潛在的注入漏洞
        assert len(result['findings']) > 0


class TestComplianceChecker:
    """合規性檢查器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.checker = ComplianceChecker()

    def test_check_framework_supported(self):
        """測試支援的合規框架"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            result = self.checker.check_framework('gdpr', project_path)
            
            assert result['framework'] == 'gdpr'
            assert 'framework_name' in result
            assert 'compliance_score' in result
            assert 'checks' in result

    def test_check_framework_unsupported(self):
        """測試不支援的合規框架"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            result = self.checker.check_framework('unsupported', project_path)
            
            assert result['framework'] == 'unsupported'
            assert result['status'] == 'error'

    def test_check_data_encryption(self):
        """測試資料加密檢查"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            # 建立包含加密模組的檔案
            test_file = project_path / "test.py"
            test_file.write_text("import hashlib\nimport secrets")
            
            result = self.checker._check_data_encryption(project_path)
            
            assert result['check'] == 'data_encryption'
            assert result['status'] == 'passed'

    def test_check_access_logging(self):
        """測試存取記錄檢查"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            # 建立包含日誌模組的檔案
            test_file = project_path / "test.py"
            test_file.write_text("import logging\nlogger = logging.getLogger()")
            
            result = self.checker._check_access_logging(project_path)
            
            assert result['check'] == 'access_logging'
            assert result['status'] == 'passed'


class TestPerformanceProfiler:
    """效能分析器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.profiler = PerformanceProfiler()

    def test_profile_memory_usage(self):
        """測試記憶體使用分析"""
        result = self.profiler.profile_memory_usage()
        
        assert result['profiling_type'] == 'memory_usage'
        assert 'rss_mb' in result
        assert 'vms_mb' in result
        assert 'memory_percent' in result
        assert 'cpu_percent' in result
        assert result['rss_mb'] > 0

    @patch('requests.get')
    def test_load_test(self, mock_get):
        """測試負載測試"""
        # 模擬成功的 HTTP 回應
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        # 執行短時間的負載測試
        result = self.profiler.run_load_test(duration=1)
        
        assert result['test_type'] == 'load_test'
        assert 'total_requests' in result
        assert 'successful_requests' in result
        assert 'success_rate' in result
        assert 'avg_response_time_ms' in result


class TestSecurityFeatures:
    """安全功能測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.app = SecurityApp()

    def test_secret_scan(self):
        """測試機密掃描功能"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            # 在當前目錄建立包含機密的臨時檔案
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as test_file:
                test_file.write('password = "secret123"')
                temp_py_file = test_file.name
            
            try:
                result = self.app.run_secret_scan(output_file)
                assert result is True
                
                # 檢查輸出檔案是否存在
                assert Path(output_file).exists()
                
                # 檢查輸出內容
                with open(output_file, 'r') as f:
                    data = json.load(f)
                    assert data['scan_type'] == 'secret_detection'
            
            finally:
                Path(temp_py_file).unlink()
        
        finally:
            Path(output_file).unlink()

    def test_owasp_check(self):
        """測試 OWASP 檢查功能"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            result = self.app.run_owasp_check(output_file)
            assert result is True
            
            # 檢查輸出檔案
            with open(output_file, 'r') as f:
                data = json.load(f)
                assert data['framework'] == 'OWASP Top 10'
                assert len(data['checks']) == 10
        
        finally:
            Path(output_file).unlink()

    def test_compliance_check(self):
        """測試合規性檢查功能"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            result = self.app.run_compliance_check('gdpr', output_file)
            assert result is True
            
            # 檢查輸出檔案
            with open(output_file, 'r') as f:
                data = json.load(f)
                assert data['framework'] == 'gdpr'
                assert 'compliance_score' in data
        
        finally:
            Path(output_file).unlink()

    def test_memory_profile(self):
        """測試記憶體分析功能"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            result = self.app.run_memory_profile(output_file)
            assert result is True
            
            # 檢查輸出檔案
            with open(output_file, 'r') as f:
                data = json.load(f)
                assert data['profiling_type'] == 'memory_usage'
                assert data['rss_mb'] > 0
        
        finally:
            Path(output_file).unlink()


class TestPerformance:
    """效能測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.app = SecurityApp()

    def test_secret_scanner_performance(self):
        """測試機密掃描器效能"""
        # 建立大量測試資料
        large_text = "password = 'secret'\n" * 1000
        
        start_time = time.time()
        findings = self.app.secret_scanner.scan_text(large_text)
        end_time = time.time()
        
        scan_time = end_time - start_time
        
        # 掃描時間應該在合理範圍內（<1秒）
        assert scan_time < 1.0
        assert len(findings) == 1000  # 應該找到1000個機密

    def test_compliance_checker_performance(self):
        """測試合規檢查器效能"""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            # 建立多個測試檔案
            for i in range(10):
                test_file = project_path / f"test_{i}.py"
                test_file.write_text(f"import hashlib\ndata = 'test_{i}'")
            
            start_time = time.time()
            result = self.app.compliance_checker.check_framework('gdpr', project_path)
            end_time = time.time()
            
            check_time = end_time - start_time
            
            # 檢查時間應該在合理範圍內
            assert check_time < 5.0
            assert result['framework'] == 'gdpr'

    @pytest.mark.benchmark
    def test_benchmark_secret_scanning(self, benchmark):
        """基準測試：機密掃描"""
        test_text = '''
        password = "secret123"
        api_key = "sk-1234567890abcdef"
        secret_key = "my-secret-key-123"
        ''' * 100  # 重複100次
        
        result = benchmark(self.app.secret_scanner.scan_text, test_text)
        
        # 應該找到300個機密（3種 × 100次）
        assert len(result) == 300

    @pytest.mark.benchmark
    def test_benchmark_vulnerability_scanning(self, benchmark):
        """基準測試：漏洞掃描"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            # 建立包含已知漏洞的 requirements
            f.write('flask==1.0.0\nrequests==2.20.0\n' * 50)
            temp_file = Path(f.name)
        
        try:
            result = benchmark(self.app.vuln_scanner.check_dependencies, temp_file)
            assert result['scan_type'] == 'dependency_vulnerability'
        finally:
            temp_file.unlink()


class TestIntegration:
    """整合測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.app = SecurityApp()

    def test_full_security_workflow(self):
        """測試完整安全工作流程"""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 1. 建立測試專案檔案
            test_py = temp_path / "app.py"
            test_py.write_text('''
import hashlib
import logging

password = "secret123"  # 這是一個機密
api_key = "sk-test-key"  # 這也是機密

def secure_function():
    logger = logging.getLogger()
    hasher = hashlib.sha256()
    return "secure"
            ''')
            
            requirements = temp_path / "requirements.txt"
            requirements.write_text("flask==1.0.0\nrequests==2.30.0")
            
            # 2. 執行機密掃描
            secret_output = temp_path / "secrets.json"
            with patch.object(self.app.secret_scanner, 'scan_directory') as mock_scan:
                mock_scan.return_value = {
                    'scan_type': 'secret_detection',
                    'total_findings': 2,
                    'findings': []
                }
                
                result = self.app.run_secret_scan(str(secret_output))
                assert result is True
            
            # 3. 執行漏洞掃描
            vuln_result = self.app.vuln_scanner.check_dependencies(requirements)
            assert vuln_result['scan_type'] == 'dependency_vulnerability'
            
            # 4. 執行合規檢查
            compliance_output = temp_path / "compliance.json"
            result = self.app.run_compliance_check('gdpr', str(compliance_output))
            assert result is True

    @patch('requests.get')
    def test_web_security_integration(self, mock_get):
        """測試 Web 安全整合測試"""
        # 模擬 Web 伺服器回應
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {'X-Content-Type-Options': 'nosniff'}
        mock_response.text = "Normal response"
        mock_get.return_value = mock_response
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            # 執行 Web 安全測試（不啟動實際伺服器）
            web_tester = self.app.web_tester
            
            # 測試安全標頭
            header_result = web_tester.test_security_headers("http://test.com")
            assert header_result['test_type'] == 'security_headers'
            
            # 測試注入攻擊
            injection_result = web_tester.test_injection_attacks("http://test.com")
            assert injection_result['test_type'] == 'injection_attacks'
        
        finally:
            Path(output_file).unlink()

    def test_error_handling(self):
        """測試錯誤處理"""
        # 測試無效的合規框架
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            output_file = f.name
        
        try:
            result = self.app.run_compliance_check('invalid_framework', output_file)
            
            # 檢查是否正確處理錯誤
            with open(output_file, 'r') as f:
                data = json.load(f)
                assert data['status'] == 'error'
        
        finally:
            Path(output_file).unlink()


if __name__ == "__main__":
    # 執行所有測試
    pytest.main([__file__, '-v', '--tb=short', '--cov=security_app'])

