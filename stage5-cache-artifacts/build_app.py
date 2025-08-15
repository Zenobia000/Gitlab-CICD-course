#!/usr/bin/env python3
"""
🏗️ Stage 5 - 大型建置和快取管理應用程式
學習目標：展示快取策略、並行建置、增量建置和 Artifacts 管理
"""

import os
import sys
import json
import time
import shutil
import hashlib
import argparse
import datetime
import multiprocessing
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import subprocess
import tempfile


class CacheManager:
    """快取管理器"""
    
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def get_cache_key(self, *components: str) -> str:
        """生成快取鍵值"""
        combined = "|".join(str(c) for c in components)
        return hashlib.md5(combined.encode()).hexdigest()
    
    def is_cached(self, cache_key: str) -> bool:
        """檢查快取是否存在"""
        cache_file = self.cache_dir / f"{cache_key}.cache"
        return cache_file.exists()
    
    def get_cache_path(self, cache_key: str) -> Path:
        """取得快取檔案路徑"""
        return self.cache_dir / f"{cache_key}.cache"
    
    def save_to_cache(self, cache_key: str, data: Any) -> bool:
        """儲存資料到快取"""
        try:
            cache_file = self.get_cache_path(cache_key)
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            
            if isinstance(data, (str, bytes)):
                with open(cache_file, 'wb') as f:
                    f.write(data.encode() if isinstance(data, str) else data)
            else:
                with open(cache_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"❌ 快取儲存失敗: {e}")
            return False
    
    def load_from_cache(self, cache_key: str, as_json: bool = True) -> Any:
        """從快取載入資料"""
        try:
            cache_file = self.get_cache_path(cache_key)
            if not cache_file.exists():
                return None
            
            if as_json:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            print(f"❌ 快取載入失敗: {e}")
            return None
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """取得快取統計資訊"""
        cache_files = list(self.cache_dir.glob("*.cache"))
        total_size = sum(f.stat().st_size for f in cache_files)
        
        return {
            'total_files': len(cache_files),
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'cache_dir': str(self.cache_dir),
        }


class BuildModule:
    """建置模組基類"""
    
    def __init__(self, name: str, cache_manager: CacheManager):
        self.name = name
        self.cache_manager = cache_manager
        self.build_start_time = time.time()
        
    def calculate_file_hash(self, file_path: Path) -> str:
        """計算檔案雜湊值"""
        if not file_path.exists():
            return ""
        
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def get_source_files_hash(self, source_dir: Path) -> str:
        """計算來源檔案的總雜湊值"""
        all_hashes = []
        for file_path in sorted(source_dir.rglob("*.py")):
            file_hash = self.calculate_file_hash(file_path)
            all_hashes.append(f"{file_path.name}:{file_hash}")
        
        combined = "|".join(all_hashes)
        return hashlib.md5(combined.encode()).hexdigest()
    
    def simulate_build_work(self, duration: float = 2.0, description: str = "建置中"):
        """模擬建置工作"""
        print(f"  🔨 {description}...")
        
        # 模擬漸進式工作
        steps = 10
        step_duration = duration / steps
        
        for i in range(steps):
            time.sleep(step_duration)
            progress = ((i + 1) / steps) * 100
            print(f"    進度: {progress:.0f}%")
        
        print(f"  ✅ {description}完成")
    
    def build(self, output_dir: Path, use_cache: bool = True) -> Dict[str, Any]:
        """建置模組"""
        raise NotImplementedError


class CoreModule(BuildModule):
    """核心模組建置"""
    
    def build(self, output_dir: Path, use_cache: bool = True) -> Dict[str, Any]:
        print(f"🏗️ 建置核心模組: {self.name}")
        
        # 檢查快取
        source_hash = self.get_source_files_hash(Path("."))
        cache_key = self.cache_manager.get_cache_key("core", source_hash)
        
        if use_cache and self.cache_manager.is_cached(cache_key):
            print("  🎯 使用快取建置結果")
            cached_result = self.cache_manager.load_from_cache(cache_key)
            if cached_result:
                return cached_result
        
        # 執行實際建置
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self.simulate_build_work(3.0, "編譯核心程式碼")
        
        # 生成核心檔案
        core_files = [
            "core_engine.py",
            "data_processor.py",
            "cache_handler.py",
            "config_manager.py"
        ]
        
        for filename in core_files:
            file_path = output_dir / filename
            with open(file_path, 'w') as f:
                f.write(f"""# Generated core file: {filename}
# Build time: {datetime.datetime.now().isoformat()}
# Module: {self.name}

class {filename.replace('.py', '').title().replace('_', '')}:
    def __init__(self):
        self.version = "5.0.0"
        self.build_hash = "{source_hash[:8]}"
    
    def process(self):
        return "Core processing complete"
""")
        
        # 建置結果
        result = {
            'module': self.name,
            'build_time': datetime.datetime.now().isoformat(),
            'source_hash': source_hash,
            'output_files': core_files,
            'build_duration': time.time() - self.build_start_time,
            'cache_used': False
        }
        
        # 儲存到快取
        if use_cache:
            self.cache_manager.save_to_cache(cache_key, result)
        
        print(f"  ✅ 核心模組建置完成 ({result['build_duration']:.2f}s)")
        return result


class ApiModule(BuildModule):
    """API 模組建置"""
    
    def build(self, output_dir: Path, use_cache: bool = True) -> Dict[str, Any]:
        print(f"🌐 建置 API 模組: {self.name}")
        
        # 檢查快取
        source_hash = self.get_source_files_hash(Path("."))
        cache_key = self.cache_manager.get_cache_key("api", source_hash)
        
        if use_cache and self.cache_manager.is_cached(cache_key):
            print("  🎯 使用快取建置結果")
            cached_result = self.cache_manager.load_from_cache(cache_key)
            if cached_result:
                return cached_result
        
        # 執行實際建置
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self.simulate_build_work(2.5, "建置 API 端點")
        
        # 生成 API 檔案
        api_endpoints = [
            "user_api.py",
            "product_api.py", 
            "order_api.py",
            "analytics_api.py"
        ]
        
        for filename in api_endpoints:
            file_path = output_dir / filename
            with open(file_path, 'w') as f:
                f.write(f"""# Generated API file: {filename}
# Build time: {datetime.datetime.now().isoformat()}
# Module: {self.name}

from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/{filename.replace('_api.py', '')}')
def {filename.replace('_api.py', '')}_endpoint():
    return jsonify({{
        'module': '{self.name}',
        'endpoint': '{filename.replace('_api.py', '')}',
        'version': '5.0.0',
        'build_hash': '{source_hash[:8]}'
    }})

if __name__ == '__main__':
    app.run(debug=True)
""")
        
        # 建置結果
        result = {
            'module': self.name,
            'build_time': datetime.datetime.now().isoformat(),
            'source_hash': source_hash,
            'output_files': api_endpoints,
            'build_duration': time.time() - self.build_start_time,
            'cache_used': False
        }
        
        # 儲存到快取
        if use_cache:
            self.cache_manager.save_to_cache(cache_key, result)
        
        print(f"  ✅ API 模組建置完成 ({result['build_duration']:.2f}s)")
        return result


class FrontendModule(BuildModule):
    """前端模組建置"""
    
    def build(self, output_dir: Path, use_cache: bool = True) -> Dict[str, Any]:
        print(f"🎨 建置前端模組: {self.name}")
        
        # 檢查快取
        source_hash = self.get_source_files_hash(Path("."))
        cache_key = self.cache_manager.get_cache_key("frontend", source_hash)
        
        if use_cache and self.cache_manager.is_cached(cache_key):
            print("  🎯 使用快取建置結果")
            cached_result = self.cache_manager.load_from_cache(cache_key)
            if cached_result:
                return cached_result
        
        # 執行實際建置
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self.simulate_build_work(4.0, "編譯前端資源")
        
        # 生成前端檔案
        frontend_files = [
            "index.html",
            "app.js",
            "styles.css",
            "manifest.json"
        ]
        
        for filename in frontend_files:
            file_path = output_dir / filename
            
            if filename.endswith('.html'):
                content = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stage 5 - 大型建置應用</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <h1>🏗️ Stage 5 建置應用</h1>
    <p>建置時間: {datetime.datetime.now().isoformat()}</p>
    <p>模組: {self.name}</p>
    <p>版本雜湊: {source_hash[:8]}</p>
    <script src="app.js"></script>
</body>
</html>"""
            elif filename.endswith('.js'):
                content = f"""// Generated JavaScript file: {filename}
// Build time: {datetime.datetime.now().isoformat()}
// Module: {self.name}

class BuildApp {{
    constructor() {{
        this.version = '5.0.0';
        this.buildHash = '{source_hash[:8]}';
        this.module = '{self.name}';
    }}
    
    init() {{
        console.log('🚀 Build App initialized');
        console.log('Version:', this.version);
        console.log('Build Hash:', this.buildHash);
    }}
}}

const app = new BuildApp();
app.init();
"""
            elif filename.endswith('.css'):
                content = f"""/* Generated CSS file: {filename} */
/* Build time: {datetime.datetime.now().isoformat()} */
/* Module: {self.name} */

body {{
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
}}

h1 {{
    color: #2c3e50;
    text-align: center;
}}

p {{
    background: white;
    padding: 10px;
    border-radius: 5px;
    margin: 10px 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}}
"""
            else:  # JSON files
                content = json.dumps({
                    "name": "stage5-build-app",
                    "version": "5.0.0",
                    "module": self.name,
                    "build_time": datetime.datetime.now().isoformat(),
                    "build_hash": source_hash[:8]
                }, indent=2)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        # 建置結果
        result = {
            'module': self.name,
            'build_time': datetime.datetime.now().isoformat(),
            'source_hash': source_hash,
            'output_files': frontend_files,
            'build_duration': time.time() - self.build_start_time,
            'cache_used': False
        }
        
        # 儲存到快取
        if use_cache:
            self.cache_manager.save_to_cache(cache_key, result)
        
        print(f"  ✅ 前端模組建置完成 ({result['build_duration']:.2f}s)")
        return result


class DocsModule(BuildModule):
    """文檔模組建置"""
    
    def build(self, output_dir: Path, use_cache: bool = True) -> Dict[str, Any]:
        print(f"📚 建置文檔模組: {self.name}")
        
        # 檢查快取
        source_hash = self.get_source_files_hash(Path("."))
        cache_key = self.cache_manager.get_cache_key("docs", source_hash)
        
        if use_cache and self.cache_manager.is_cached(cache_key):
            print("  🎯 使用快取建置結果")
            cached_result = self.cache_manager.load_from_cache(cache_key)
            if cached_result:
                return cached_result
        
        # 執行實際建置
        output_dir.mkdir(parents=True, exist_ok=True)
        
        self.simulate_build_work(1.5, "生成文檔")
        
        # 生成文檔檔案
        doc_files = [
            "README.md",
            "API_GUIDE.md",
            "DEPLOYMENT.md",
            "CHANGELOG.md"
        ]
        
        for filename in doc_files:
            file_path = output_dir / filename
            
            if filename == "README.md":
                content = f"""# Stage 5 - 大型建置應用程式

## 概述
這是一個展示大型專案建置和快取管理的應用程式。

## 建置資訊
- **建置時間**: {datetime.datetime.now().isoformat()}
- **模組**: {self.name}
- **版本**: 5.0.0
- **建置雜湊**: {source_hash[:8]}

## 特色功能
- 🏗️ 模組化建置
- 🗂️ 智能快取管理
- ⚡ 並行建置支援
- 🔄 增量建置
- 📦 Artifacts 管理

## 使用方式
```bash
python build_app.py --module all --parallel
```
"""
            elif filename == "API_GUIDE.md":
                content = f"""# API 使用指南

## 建置 API
```python
from build_app import BuildApp

app = BuildApp()
result = app.build_module('api')
```

## 建置資訊
- 建置時間: {datetime.datetime.now().isoformat()}
- 模組: {self.name}
- 版本雜湊: {source_hash[:8]}
"""
            else:
                content = f"""# {filename.replace('.md', '').replace('_', ' ').title()}

文檔建置時間: {datetime.datetime.now().isoformat()}
模組: {self.name}
版本雜湊: {source_hash[:8]}

## 內容

此文檔由自動建置系統生成。
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        # 建置結果
        result = {
            'module': self.name,
            'build_time': datetime.datetime.now().isoformat(),
            'source_hash': source_hash,
            'output_files': doc_files,
            'build_duration': time.time() - self.build_start_time,
            'cache_used': False
        }
        
        # 儲存到快取
        if use_cache:
            self.cache_manager.save_to_cache(cache_key, result)
        
        print(f"  ✅ 文檔模組建置完成 ({result['build_duration']:.2f}s)")
        return result


class BuildApp:
    """主要建置應用程式"""
    
    def __init__(self, cache_dir: str = ".cache"):
        self.cache_manager = CacheManager(cache_dir)
        self.modules = {
            'core': CoreModule,
            'api': ApiModule,
            'frontend': FrontendModule,
            'docs': DocsModule
        }
        self.start_time = time.time()
        
    def build_module(self, module_name: str, parallel_id: Optional[int] = None, 
                    use_cache: bool = True) -> Dict[str, Any]:
        """建置單一模組"""
        if module_name not in self.modules:
            raise ValueError(f"未知的模組: {module_name}")
        
        # 建立模組實例
        module_class = self.modules[module_name]
        module_instance = module_class(f"{module_name}-{parallel_id or 'single'}", 
                                     self.cache_manager)
        
        # 建立輸出目錄
        output_dir = Path("build") / module_name
        if parallel_id:
            output_dir = output_dir / f"parallel-{parallel_id}"
        
        # 執行建置
        return module_instance.build(output_dir, use_cache)
    
    def build_parallel(self, modules: List[str], use_cache: bool = True) -> Dict[str, Any]:
        """並行建置多個模組"""
        print(f"🚀 並行建置模組: {', '.join(modules)}")
        
        results = {}
        processes = []
        
        # 啟動並行建置程序
        for i, module_name in enumerate(modules, 1):
            print(f"  🔧 啟動建置程序 {i}: {module_name}")
            result = self.build_module(module_name, parallel_id=i, use_cache=use_cache)
            results[module_name] = result
        
        print(f"✅ 並行建置完成，共建置 {len(modules)} 個模組")
        return results
    
    def incremental_build(self, cache_dir: Optional[str] = None) -> Dict[str, Any]:
        """增量建置"""
        print("🔄 執行增量建置")
        
        if cache_dir:
            self.cache_manager = CacheManager(cache_dir)
        
        # 檢查哪些模組需要重新建置
        modules_to_build = []
        
        for module_name in self.modules.keys():
            source_hash = self._get_module_source_hash(module_name)
            cache_key = self.cache_manager.get_cache_key(module_name, source_hash)
            
            if not self.cache_manager.is_cached(cache_key):
                modules_to_build.append(module_name)
                print(f"  📝 {module_name} 需要重新建置")
            else:
                print(f"  ✅ {module_name} 使用快取")
        
        if not modules_to_build:
            print("🎯 所有模組都有有效快取，跳過建置")
            return {'status': 'cached', 'modules_built': []}
        
        # 建置需要更新的模組
        results = {}
        for module_name in modules_to_build:
            results[module_name] = self.build_module(module_name, use_cache=True)
        
        return {
            'status': 'incremental',
            'modules_built': modules_to_build,
            'results': results
        }
    
    def full_build(self, cache_dir: Optional[str] = None) -> Dict[str, Any]:
        """完整建置"""
        print("🏗️ 執行完整建置")
        
        if cache_dir:
            self.cache_manager = CacheManager(cache_dir)
        
        results = {}
        for module_name in self.modules.keys():
            results[module_name] = self.build_module(module_name, use_cache=False)
        
        return {
            'status': 'full',
            'modules_built': list(self.modules.keys()),
            'results': results
        }
    
    def _get_module_source_hash(self, module_name: str) -> str:
        """取得模組來源檔案雜湊值"""
        # 簡化實作，實際應用中會掃描模組特定檔案
        source_files = list(Path(".").glob("*.py"))
        all_hashes = []
        
        for file_path in sorted(source_files):
            if file_path.exists():
                with open(file_path, 'rb') as f:
                    file_hash = hashlib.md5(f.read()).hexdigest()
                all_hashes.append(f"{file_path.name}:{file_hash}")
        
        combined = f"{module_name}|" + "|".join(all_hashes)
        return hashlib.md5(combined.encode()).hexdigest()
    
    def deploy(self, version: str) -> bool:
        """模擬部署"""
        print(f"🚀 部署版本 {version}")
        
        # 檢查建置產出物
        build_dir = Path("build")
        if not build_dir.exists():
            print("❌ 找不到建置產出物，請先執行建置")
            return False
        
        # 模擬部署過程
        deployment_steps = [
            "檢查建置產出物",
            "驗證檔案完整性", 
            "上傳到伺服器",
            "更新配置檔案",
            "重啟服務",
            "執行健康檢查"
        ]
        
        for step in deployment_steps:
            print(f"  🔧 {step}...")
            time.sleep(0.5)
        
        print(f"✅ 版本 {version} 部署完成")
        return True
    
    def warm_cache(self) -> bool:
        """預熱快取"""
        print("🔥 預熱應用快取")
        
        cache_warming_tasks = [
            "載入配置檔案",
            "初始化資料庫連線池",
            "預載入常用資料",
            "建立 Redis 連線",
            "載入路由表"
        ]
        
        for task in cache_warming_tasks:
            print(f"  🔥 {task}...")
            time.sleep(0.3)
        
        print("✅ 快取預熱完成")
        return True
    
    def get_build_stats(self) -> Dict[str, Any]:
        """取得建置統計資訊"""
        cache_stats = self.cache_manager.get_cache_stats()
        
        build_dir = Path("build")
        build_files = list(build_dir.rglob("*")) if build_dir.exists() else []
        build_size = sum(f.stat().st_size for f in build_files if f.is_file())
        
        return {
            'total_duration': time.time() - self.start_time,
            'cache_stats': cache_stats,
            'build_files': len(build_files),
            'build_size_mb': round(build_size / (1024 * 1024), 2),
            'modules_available': list(self.modules.keys())
        }


def main():
    """主函數"""
    parser = argparse.ArgumentParser(description='Stage 5 - 大型建置應用程式')
    parser.add_argument('--module', choices=['core', 'api', 'frontend', 'docs', 'all'],
                       default='all', help='要建置的模組')
    parser.add_argument('--parallel-id', type=int, help='並行建置 ID')
    parser.add_argument('--parallel', action='store_true', help='啟用並行建置')
    parser.add_argument('--incremental', action='store_true', help='增量建置')
    parser.add_argument('--full', action='store_true', help='完整建置')
    parser.add_argument('--cache-dir', default='.cache', help='快取目錄')
    parser.add_argument('--no-cache', action='store_true', help='停用快取')
    parser.add_argument('--deploy', action='store_true', help='執行部署')
    parser.add_argument('--warm-cache', action='store_true', help='預熱快取')
    parser.add_argument('--stats', action='store_true', help='顯示建置統計')
    parser.add_argument('--version', default='5.0.0', help='版本號')
    
    args = parser.parse_args()
    
    try:
        print("🏗️ Stage 5 - 大型建置應用程式")
        print("=" * 60)
        
        app = BuildApp(args.cache_dir)
        
        # 執行相應動作
        if args.deploy:
            success = app.deploy(args.version)
            sys.exit(0 if success else 1)
        
        elif args.warm_cache:
            success = app.warm_cache()
            sys.exit(0 if success else 1)
        
        elif args.stats:
            stats = app.get_build_stats()
            print("📊 建置統計資訊:")
            print(json.dumps(stats, indent=2, ensure_ascii=False))
            sys.exit(0)
        
        elif args.incremental:
            result = app.incremental_build(args.cache_dir)
            print("🔄 增量建置結果:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        
        elif args.full:
            result = app.full_build(args.cache_dir)
            print("🏗️ 完整建置結果:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        
        else:
            # 一般建置
            use_cache = not args.no_cache
            
            if args.module == 'all':
                if args.parallel:
                    modules = ['core', 'api', 'frontend', 'docs']
                    result = app.build_parallel(modules, use_cache)
                else:
                    result = {}
                    for module in ['core', 'api', 'frontend', 'docs']:
                        result[module] = app.build_module(module, use_cache=use_cache)
            else:
                result = app.build_module(args.module, args.parallel_id, use_cache)
            
            print("✅ 建置完成！")
            print("📊 建置結果:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        
        # 顯示統計資訊
        stats = app.get_build_stats()
        print(f"\n📈 建置統計: {stats['total_duration']:.2f}s, "
              f"快取檔案: {stats['cache_stats']['total_files']}, "
              f"建置檔案: {stats['build_files']}")
        
        sys.exit(0)
        
    except Exception as e:
        print(f"❌ 建置失敗: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

