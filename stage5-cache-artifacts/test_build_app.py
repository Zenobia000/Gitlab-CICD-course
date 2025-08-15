#!/usr/bin/env python3
"""
🧪 Stage 5 - 大型建置應用程式測試
學習目標：測試快取策略、並行建置和 Artifacts 管理
"""

import os
import json
import time
import shutil
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock

from build_app import (
    CacheManager, BuildApp, CoreModule, ApiModule, 
    FrontendModule, DocsModule
)


class TestCacheManager:
    """快取管理器測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.temp_dir = tempfile.mkdtemp()
        self.cache_manager = CacheManager(self.temp_dir)

    def teardown_method(self):
        """每個測試後的清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_key_generation(self):
        """測試快取鍵值生成"""
        key1 = self.cache_manager.get_cache_key("module", "hash1", "version1")
        key2 = self.cache_manager.get_cache_key("module", "hash1", "version1")
        key3 = self.cache_manager.get_cache_key("module", "hash2", "version1")
        
        assert key1 == key2  # 相同輸入應該產生相同鍵值
        assert key1 != key3  # 不同輸入應該產生不同鍵值
        assert len(key1) == 32  # MD5 雜湊長度

    def test_cache_save_and_load(self):
        """測試快取儲存和載入"""
        test_data = {
            'module': 'test',
            'build_time': '2024-01-01T00:00:00',
            'files': ['file1.py', 'file2.py']
        }
        
        cache_key = "test_cache_key"
        
        # 儲存到快取
        assert self.cache_manager.save_to_cache(cache_key, test_data) is True
        
        # 檢查快取存在
        assert self.cache_manager.is_cached(cache_key) is True
        
        # 從快取載入
        loaded_data = self.cache_manager.load_from_cache(cache_key)
        assert loaded_data == test_data

    def test_cache_not_exists(self):
        """測試不存在的快取"""
        non_existent_key = "non_existent_cache_key"
        
        assert self.cache_manager.is_cached(non_existent_key) is False
        assert self.cache_manager.load_from_cache(non_existent_key) is None

    def test_cache_stats(self):
        """測試快取統計資訊"""
        # 建立一些快取檔案
        for i in range(3):
            self.cache_manager.save_to_cache(f"key_{i}", f"data_{i}")
        
        stats = self.cache_manager.get_cache_stats()
        
        assert stats['total_files'] == 3
        assert stats['total_size_mb'] >= 0
        assert stats['cache_dir'] == str(self.cache_manager.cache_dir)

    def test_string_cache(self):
        """測試字串快取"""
        test_string = "This is a test string"
        cache_key = "string_test"
        
        # 儲存字串
        assert self.cache_manager.save_to_cache(cache_key, test_string) is True
        
        # 載入字串 (as_json=False)
        loaded_string = self.cache_manager.load_from_cache(cache_key, as_json=False)
        assert loaded_string == test_string


class TestBuildModules:
    """建置模組測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.temp_dir = tempfile.mkdtemp()
        self.cache_manager = CacheManager(self.temp_dir)
        self.output_dir = Path(self.temp_dir) / "output"

    def teardown_method(self):
        """每個測試後的清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_core_module_build(self):
        """測試核心模組建置"""
        core_module = CoreModule("test-core", self.cache_manager)
        
        result = core_module.build(self.output_dir, use_cache=False)
        
        assert result['module'] == 'test-core'
        assert 'build_time' in result
        assert 'source_hash' in result
        assert len(result['output_files']) == 4
        assert result['cache_used'] is False
        
        # 檢查輸出檔案是否建立
        for filename in result['output_files']:
            assert (self.output_dir / filename).exists()

    def test_api_module_build(self):
        """測試 API 模組建置"""
        api_module = ApiModule("test-api", self.cache_manager)
        
        result = api_module.build(self.output_dir, use_cache=False)
        
        assert result['module'] == 'test-api'
        assert len(result['output_files']) == 4
        
        # 檢查 API 檔案內容
        for filename in result['output_files']:
            file_path = self.output_dir / filename
            assert file_path.exists()
            
            content = file_path.read_text()
            assert 'Flask' in content
            assert 'api' in content.lower()

    def test_frontend_module_build(self):
        """測試前端模組建置"""
        frontend_module = FrontendModule("test-frontend", self.cache_manager)
        
        result = frontend_module.build(self.output_dir, use_cache=False)
        
        assert result['module'] == 'test-frontend'
        assert len(result['output_files']) == 4
        
        # 檢查特定檔案類型
        html_file = self.output_dir / "index.html"
        assert html_file.exists()
        assert "<!DOCTYPE html>" in html_file.read_text()
        
        js_file = self.output_dir / "app.js"
        assert js_file.exists()
        assert "class BuildApp" in js_file.read_text()

    def test_docs_module_build(self):
        """測試文檔模組建置"""
        docs_module = DocsModule("test-docs", self.cache_manager)
        
        result = docs_module.build(self.output_dir, use_cache=False)
        
        assert result['module'] == 'test-docs'
        assert len(result['output_files']) == 4
        
        # 檢查 Markdown 檔案
        readme_file = self.output_dir / "README.md"
        assert readme_file.exists()
        assert "# Stage 5" in readme_file.read_text()

    def test_module_caching(self):
        """測試模組快取功能"""
        core_module = CoreModule("test-core-cache", self.cache_manager)
        
        # 第一次建置（無快取）
        start_time = time.time()
        result1 = core_module.build(self.output_dir, use_cache=True)
        first_build_time = time.time() - start_time
        
        # 第二次建置（使用快取）
        start_time = time.time()
        result2 = core_module.build(self.output_dir, use_cache=True)
        second_build_time = time.time() - start_time
        
        # 快取建置應該更快
        assert second_build_time < first_build_time
        assert result1['source_hash'] == result2['source_hash']

    def test_file_hash_calculation(self):
        """測試檔案雜湊計算"""
        core_module = CoreModule("test-hash", self.cache_manager)
        
        # 建立測試檔案
        test_file = Path(self.temp_dir) / "test.py"
        test_file.write_text("print('hello world')")
        
        hash1 = core_module.calculate_file_hash(test_file)
        hash2 = core_module.calculate_file_hash(test_file)
        
        assert hash1 == hash2  # 相同檔案應該有相同雜湊
        assert len(hash1) == 32  # MD5 雜湊長度
        
        # 修改檔案
        test_file.write_text("print('hello universe')")
        hash3 = core_module.calculate_file_hash(test_file)
        
        assert hash1 != hash3  # 不同內容應該有不同雜湊


class TestBuildApp:
    """建置應用程式測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.temp_dir = tempfile.mkdtemp()
        self.build_app = BuildApp(self.temp_dir)

    def teardown_method(self):
        """每個測試後的清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_build_single_module(self):
        """測試單一模組建置"""
        result = self.build_app.build_module('core', use_cache=False)
        
        assert result['module'] == 'core-single'
        assert 'build_time' in result
        assert 'output_files' in result
        assert result['build_duration'] > 0

    def test_build_with_parallel_id(self):
        """測試帶並行 ID 的模組建置"""
        result = self.build_app.build_module('api', parallel_id=2, use_cache=False)
        
        assert result['module'] == 'api-2'
        
        # 檢查輸出目錄結構
        output_dir = Path("build") / "api" / "parallel-2"
        assert output_dir.exists()

    def test_parallel_build(self):
        """測試並行建置"""
        modules = ['core', 'api']
        results = self.build_app.build_parallel(modules, use_cache=False)
        
        assert len(results) == 2
        assert 'core' in results
        assert 'api' in results
        
        for module_name, result in results.items():
            assert result['module'].startswith(module_name)

    def test_incremental_build(self):
        """測試增量建置"""
        # 第一次完整建置
        self.build_app.full_build()
        
        # 增量建置應該使用快取
        result = self.build_app.incremental_build()
        
        assert result['status'] in ['cached', 'incremental']

    def test_full_build(self):
        """測試完整建置"""
        result = self.build_app.full_build()
        
        assert result['status'] == 'full'
        assert len(result['modules_built']) == 4  # core, api, frontend, docs
        assert 'results' in result

    def test_build_stats(self):
        """測試建置統計"""
        # 執行一些建置
        self.build_app.build_module('core')
        
        stats = self.build_app.get_build_stats()
        
        assert 'total_duration' in stats
        assert 'cache_stats' in stats
        assert 'build_files' in stats
        assert 'modules_available' in stats
        assert len(stats['modules_available']) == 4

    @patch('time.sleep')  # 加速測試
    def test_deploy_simulation(self, mock_sleep):
        """測試部署模擬"""
        # 先建立一些建置產出物
        build_dir = Path("build")
        build_dir.mkdir(exist_ok=True)
        (build_dir / "test.txt").write_text("test")
        
        result = self.build_app.deploy("5.0.0")
        assert result is True

    @patch('time.sleep')  # 加速測試
    def test_cache_warming(self, mock_sleep):
        """測試快取預熱"""
        result = self.build_app.warm_cache()
        assert result is True

    def test_unknown_module(self):
        """測試未知模組處理"""
        with pytest.raises(ValueError, match="未知的模組"):
            self.build_app.build_module('unknown_module')


class TestPerformance:
    """效能測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.temp_dir = tempfile.mkdtemp()
        self.build_app = BuildApp(self.temp_dir)

    def teardown_method(self):
        """每個測試後的清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_cache_performance(self):
        """測試快取效能"""
        # 第一次建置（建立快取）
        start_time = time.time()
        self.build_app.build_module('core', use_cache=True)
        first_build_time = time.time() - start_time
        
        # 第二次建置（使用快取）
        start_time = time.time()
        self.build_app.build_module('core', use_cache=True)
        cached_build_time = time.time() - start_time
        
        # 快取建置應該明顯更快
        assert cached_build_time < first_build_time * 0.8

    def test_parallel_vs_sequential_performance(self):
        """測試並行 vs 序列建置效能"""
        modules = ['core', 'api']
        
        # 序列建置
        start_time = time.time()
        for module in modules:
            self.build_app.build_module(module, use_cache=False)
        sequential_time = time.time() - start_time
        
        # 清理建置結果
        shutil.rmtree("build", ignore_errors=True)
        
        # 並行建置
        start_time = time.time()
        self.build_app.build_parallel(modules, use_cache=False)
        parallel_time = time.time() - start_time
        
        # 並行建置可能更快（取決於系統）
        print(f"Sequential: {sequential_time:.2f}s, Parallel: {parallel_time:.2f}s")
        
        # 至少應該不會慢太多
        assert parallel_time < sequential_time * 1.5

    def test_cache_size_management(self):
        """測試快取大小管理"""
        cache_manager = self.build_app.cache_manager
        
        # 建立多個快取項目
        for i in range(10):
            large_data = {'data': 'x' * 1000 * (i + 1)}  # 遞增大小
            cache_manager.save_to_cache(f"test_key_{i}", large_data)
        
        stats = cache_manager.get_cache_stats()
        assert stats['total_files'] == 10
        assert stats['total_size_mb'] > 0

    def test_memory_usage(self):
        """測試記憶體使用"""
        import gc
        
        # 建置多個模組
        modules = ['core', 'api', 'frontend', 'docs']
        
        for module in modules:
            self.build_app.build_module(module, use_cache=False)
            gc.collect()  # 強制垃圾收集
        
        # 這個測試主要確保沒有記憶體洩漏
        # 在實際應用中，可以使用 memory_profiler 等工具進行詳細分析


class TestIntegration:
    """整合測試"""

    def setup_method(self):
        """每個測試前的設定"""
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """每個測試後的清理"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_full_workflow(self):
        """測試完整工作流程"""
        build_app = BuildApp(self.temp_dir)
        
        # 1. 完整建置
        full_result = build_app.full_build()
        assert full_result['status'] == 'full'
        
        # 2. 增量建置（應該使用快取）
        incremental_result = build_app.incremental_build()
        assert incremental_result['status'] == 'cached'
        
        # 3. 檢查統計
        stats = build_app.get_build_stats()
        assert stats['build_files'] > 0
        
        # 4. 模擬部署
        deploy_result = build_app.deploy("5.0.0")
        assert deploy_result is True

    @patch('subprocess.run')
    def test_external_tools_integration(self, mock_subprocess):
        """測試外部工具整合"""
        mock_subprocess.return_value.returncode = 0
        
        build_app = BuildApp(self.temp_dir)
        
        # 這裡可以測試與外部工具的整合
        # 例如：Docker 建置、npm 安裝等
        result = build_app.build_module('frontend')
        assert result is not None

    def test_error_handling(self):
        """測試錯誤處理"""
        build_app = BuildApp("/invalid/path/that/should/not/exist")
        
        # 應用程式應該能夠處理無效路徑
        try:
            result = build_app.build_module('core')
            # 如果成功，至少應該有基本結果
            assert result is not None
        except Exception as e:
            # 如果失敗，錯誤應該是可預期的
            assert "permission" in str(e).lower() or "not found" in str(e).lower()


if __name__ == "__main__":
    # 執行所有測試
    pytest.main([__file__, '-v', '--tb=short', '--cov=build_app'])

