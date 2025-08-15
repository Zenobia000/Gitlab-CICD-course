@echo off
chcp 65001 >nul
REM 🧪 Stage 5 - Windows 本地測試腳本
REM 快取和 Artifacts 進階測試

echo.
echo ========================================
echo 🚀 Stage 5 - 快取和 Artifacts 進階測試
echo ========================================
echo.

REM 檢查 Python 環境
echo 📋 步驟 1: 環境檢查
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安裝
    pause
    exit /b 1
)

REM 檢查 Docker (可選)
echo 檢查 Docker 環境...
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker 可用
    set DOCKER_AVAILABLE=true
) else (
    echo ⚠️ Docker 不可用，跳過容器測試
    set DOCKER_AVAILABLE=false
)

REM 安裝依賴
echo.
echo 📋 步驟 2: 安裝依賴
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 依賴安裝失敗
    pause
    exit /b 1
)
echo ✅ 依賴安裝完成

REM 測試快取管理器
echo.
echo 📋 步驟 3: 測試快取管理器
echo 🗂️ 測試基本快取功能...
python -c "
from build_app import CacheManager
cache = CacheManager('.cache/test')
cache.save_to_cache('test_key', {'test': 'data'})
result = cache.load_from_cache('test_key')
print('快取測試:', '✅ 成功' if result else '❌ 失敗')
print('快取統計:', cache.get_cache_stats())
"
echo ✅ 快取管理器測試完成

REM 測試單一模組建置
echo.
echo 📋 步驟 4: 測試單一模組建置
echo 🏗️ 建置核心模組...
python build_app.py --module core --cache-dir .cache/single >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 核心模組建置成功
) else (
    echo ❌ 核心模組建置失敗
)

echo 🌐 建置 API 模組...
python build_app.py --module api --cache-dir .cache/single >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ API 模組建置成功
) else (
    echo ❌ API 模組建置失敗
)

REM 測試並行建置
echo.
echo 📋 步驟 5: 測試並行建置
echo ⚡ 執行並行建置...
python build_app.py --module all --parallel --cache-dir .cache/parallel >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 並行建置成功
) else (
    echo ❌ 並行建置失敗
)

REM 測試快取效果
echo.
echo 📋 步驟 6: 測試快取效果
echo 🎯 第一次建置（建立快取）...
set start_time=%time%
python build_app.py --module core --cache-dir .cache/speed >nul 2>&1
set first_time=%time%

echo 🎯 第二次建置（使用快取）...
python build_app.py --module core --cache-dir .cache/speed >nul 2>&1
set second_time=%time%

echo ✅ 快取效果測試完成
echo   第一次建置時間: %first_time%
echo   第二次建置時間: %second_time%

REM 測試增量建置
echo.
echo 📋 步驟 7: 測試增量建置
echo 🔄 執行完整建置...
python build_app.py --full --cache-dir .cache/incremental >nul 2>&1

echo 🔄 執行增量建置...
python build_app.py --incremental --cache-dir .cache/incremental >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 增量建置成功
) else (
    echo ❌ 增量建置失敗
)

REM 測試建置統計
echo.
echo 📋 步驟 8: 建置統計和報告
echo 📊 生成建置統計...
python build_app.py --stats --cache-dir .cache/main
echo ✅ 建置統計完成

REM 測試 Artifacts 管理
echo.
echo 📋 步驟 9: 測試 Artifacts 管理
echo 📦 檢查建置產出物...
if exist "build\" (
    echo ✅ 建置目錄存在
    dir build /s /b | head -10
    
    echo 📊 建置產出物統計:
    for /f %%i in ('dir build /s /-c ^| find "檔案"') do echo   %%i
) else (
    echo ⚠️ 建置目錄不存在
)

REM 測試部署模擬
echo.
echo 📋 步驟 10: 測試部署模擬
echo 🚀 模擬部署流程...
python build_app.py --deploy --version 5.0.0 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 部署模擬成功
) else (
    echo ❌ 部署模擬失敗
)

REM 測試快取預熱
echo 🔥 測試快取預熱...
python build_app.py --warm-cache >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 快取預熱成功
) else (
    echo ❌ 快取預熱失敗
)

REM 執行單元測試
echo.
echo 📋 步驟 11: 執行單元測試
echo 🧪 執行快取管理器測試...
python -m pytest test_build_app.py::TestCacheManager -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 快取管理器測試通過
) else (
    echo ❌ 快取管理器測試失敗
    echo 執行 'python -m pytest test_build_app.py::TestCacheManager -v' 查看詳細錯誤
)

echo 🧪 執行建置模組測試...
python -m pytest test_build_app.py::TestBuildModules -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 建置模組測試通過
) else (
    echo ❌ 建置模組測試失敗
    echo 執行 'python -m pytest test_build_app.py::TestBuildModules -v' 查看詳細錯誤
)

echo 🧪 執行建置應用測試...
python -m pytest test_build_app.py::TestBuildApp -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 建置應用測試通過
) else (
    echo ❌ 建置應用測試失敗
    echo 執行 'python -m pytest test_build_app.py::TestBuildApp -v' 查看詳細錯誤
)

REM Docker 測試 (如果可用)
if "%DOCKER_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 12: Docker 容器測試
    echo 🐳 測試 Docker 建置...
    docker build -t stage5-test --target testing . >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker 建置成功
        
        echo 🐳 執行容器測試...
        docker run --rm stage5-test echo "Container test passed" >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ 容器測試成功
        ) else (
            echo ❌ 容器測試失敗
        )
    ) else (
        echo ❌ Docker 建置失敗
    )
) else (
    echo.
    echo 📋 步驟 12: 跳過 Docker 測試 (Docker 不可用)
)

REM 快取分析
echo.
echo 📋 步驟 13: 快取效能分析
echo 📊 快取目錄分析:
if exist ".cache\" (
    for /f "tokens=*" %%d in ('dir .cache /ad /b') do (
        echo   快取類型: %%d
        for /f %%s in ('dir ".cache\%%d" /s /-c ^| find "位元組" ^| find /v "可用"') do (
            echo     大小: %%s
        )
    )
) else (
    echo   ⚠️ 快取目錄不存在
)

echo.
echo 📊 建置產出物分析:
if exist "build\" (
    echo   模組數量: 
    for /f %%c in ('dir build /ad /b ^| find /c /v ""') do echo     %%c 個模組
    
    echo   總檔案數量:
    for /f %%c in ('dir build /s /a-d ^| find /c "檔案"') do echo     %%c 個檔案
) else (
    echo   ⚠️ 建置目錄不存在
)

echo.
echo ========================================
echo 🎉 Stage 5 本地測試全部完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了多層次快取策略設計
echo 2. 掌握了並行建置和增量建置
echo 3. 理解了 Docker 多階段建置快取
echo 4. 學會了大型專案的 Artifacts 管理
echo 5. 掌握了建置效能最佳化技術
echo.
echo 🎯 新學到的 GitLab CI 進階功能:
echo 1. cache: 複雜的快取策略和快取鍵值設計
echo 2. parallel: 矩陣建置和並行任務
echo 3. artifacts: 版本化產出物和長期保存
echo 4. dependencies: 精確的依賴關係控制
echo 5. 增量建置: 檔案變更檢測和快取重用
echo 6. Docker BuildKit: 多階段快取和最佳化
echo.
echo 🏗️ 大型專案建置最佳實踐:
echo - 多層次快取：全域 ^> 依賴 ^> 建置 ^> Docker
echo - 並行策略：模組並行 + 環境矩陣
echo - 增量建置：雜湊檢測 + 智能快取
echo - Artifacts 管理：版本化 + 最佳化 + 歸檔
echo - 效能監控：建置時間 + 快取命中率
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄
echo 2. 在 GitLab 體驗並行建置和快取效果
echo 3. 嘗試使用 Docker 多階段建置
echo 4. 進入 Stage 6 學習安全掃描和進階測試
echo.
pause
