@echo off
chcp 65001 >nul
REM 🧪 Stage 3 - Windows 本地測試腳本
REM 環境變數和配置管理測試

echo.
echo ========================================
echo 🚀 Stage 3 - 環境變數和配置管理測試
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

REM 測試開發環境配置
echo.
echo 📋 步驟 3: 測試開發環境配置
echo 🛠️ 設定開發環境變數...
set APP_NAME=cicd-config-app-dev
set APP_VERSION=3.0.0-dev
set ENVIRONMENT=development
set DEBUG=true
set DATABASE_URL=sqlite:///test_dev.db
set LOG_LEVEL=DEBUG

echo 執行開發環境測試...
python config_app.py
if %errorlevel% neq 0 (
    echo ❌ 開發環境測試失敗
    pause
    exit /b 1
)
echo ✅ 開發環境測試完成

REM 測試測試環境配置
echo.
echo 📋 步驟 4: 測試測試環境配置
echo 🧪 設定測試環境變數...
set APP_NAME=cicd-config-app-staging
set APP_VERSION=3.0.0-staging
set ENVIRONMENT=staging
set DEBUG=false
set DATABASE_URL=postgresql://staging_test
set API_KEY=staging-test-key-123
set LOG_LEVEL=INFO

echo 執行測試環境測試...
python config_app.py
if %errorlevel% neq 0 (
    echo ❌ 測試環境測試失敗
    pause
    exit /b 1
)
echo ✅ 測試環境測試完成

REM 測試生產環境配置
echo.
echo 📋 步驟 5: 測試生產環境配置
echo 🌟 設定生產環境變數...
set APP_NAME=cicd-config-app
set APP_VERSION=3.0.0
set ENVIRONMENT=production
set DEBUG=false
set DATABASE_URL=postgresql://production_test
set API_KEY=production-test-key-456
set LOG_LEVEL=WARNING

echo 執行生產環境測試...
python config_app.py
if %errorlevel% neq 0 (
    echo ❌ 生產環境測試失敗
    pause
    exit /b 1
)
echo ✅ 生產環境測試完成

REM 執行單元測試
echo.
echo 📋 步驟 6: 執行單元測試
echo 🧪 執行配置管理單元測試...
python -m pytest test_config_app.py -v
if %errorlevel% neq 0 (
    echo ❌ 單元測試失敗
    pause
    exit /b 1
)
echo ✅ 單元測試完成

REM 模擬 GitLab CI 環境變數
echo.
echo 📋 步驟 7: 模擬 GitLab CI 環境
echo 🔧 設定 CI 環境變數...
set CI_PROJECT_NAME=cicd-allyouneed
set CI_COMMIT_BRANCH=main
set CI_COMMIT_SHORT_SHA=abc123
set CI_PIPELINE_ID=999
set CI_JOB_NAME=local_test
set CI_RUNNER_DESCRIPTION=local-windows-runner

echo 執行 CI 環境測試...
python config_app.py
echo ✅ CI 環境測試完成

REM 測試配置報告生成
echo.
echo 📋 步驟 8: 生成配置報告
if exist config_report.json (
    echo 📊 配置報告已生成: config_report.json
    echo 報告內容預覽:
    type config_report.json | head -10
) else (
    echo ⚠️ 配置報告未生成
)

echo.
echo ========================================
echo 🎉 Stage 3 本地測試全部完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了多環境配置管理
echo 2. 掌握了環境變數的使用和驗證
echo 3. 理解了機密資訊的處理方式
echo 4. 學會了配置報告的生成
echo.
echo 🎯 新學到的 GitLab CI 功能:
echo 1. variables: 全域和 job 層級變數定義
echo 2. cache: 依賴快取和建置優化
echo 3. artifacts: 跨 job 檔案傳遞
echo 4. dependencies: 指定 artifacts 來源
echo 5. environment: 部署環境定義
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄
echo 2. 在 GitLab 設定機密變數 (Settings ^> CI/CD ^> Variables)
echo 3. 推送代碼觀察快取和 artifacts 運作
echo 4. 進入 Stage 4 學習條件執行和分支策略
echo.
pause


