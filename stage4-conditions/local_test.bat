@echo off
chcp 65001 >nul
REM 🧪 Stage 4 - Windows 本地測試腳本
REM 條件執行和分支策略測試

echo.
echo ========================================
echo 🚀 Stage 4 - 條件執行和分支策略測試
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

REM 測試主分支模式
echo.
echo 📋 步驟 3: 測試主分支模式
echo 🌟 模擬主分支環境...
set CI_COMMIT_BRANCH=main
set CI_COMMIT_SHA=abc123def456
set CI_PIPELINE_SOURCE=push
set ENABLE_EXPERIMENTAL_FEATURES=false

echo 執行生產模式測試...
python feature_app.py --mode production --validate
if %errorlevel% neq 0 (
    echo ❌ 主分支測試失敗
    pause
    exit /b 1
)
echo ✅ 主分支測試完成

REM 測試開發分支模式
echo.
echo 📋 步驟 4: 測試開發分支模式
echo 🔧 模擬開發分支環境...
set CI_COMMIT_BRANCH=develop
set CI_COMMIT_SHA=dev456abc123
set ENABLE_EXPERIMENTAL_FEATURES=true

echo 執行開發模式測試...
python feature_app.py --mode development --validate
if %errorlevel% neq 0 (
    echo ❌ 開發分支測試失敗
    pause
    exit /b 1
)
echo ✅ 開發分支測試完成

REM 測試功能分支模式
echo.
echo 📋 步驟 5: 測試功能分支模式
echo 🌟 模擬功能分支環境...
set CI_COMMIT_BRANCH=feature/user-authentication
set CI_COMMIT_SHA=feat789abc123
set ENABLE_EXPERIMENTAL_FEATURES=true

echo 執行功能分支測試...
python feature_app.py --mode feature --feature-name "user-authentication" --validate
if %errorlevel% neq 0 (
    echo ❌ 功能分支測試失敗
    pause
    exit /b 1
)
echo ✅ 功能分支測試完成

REM 測試修復分支模式
echo.
echo 📋 步驟 6: 測試修復分支模式
echo 🚨 模擬修復分支環境...
set CI_COMMIT_BRANCH=hotfix/critical-security-fix
set CI_COMMIT_SHA=fix123abc456
set ENABLE_EXPERIMENTAL_FEATURES=false

echo 執行修復模式測試...
python feature_app.py --mode hotfix --validate
if %errorlevel% neq 0 (
    echo ❌ 修復分支測試失敗
    pause
    exit /b 1
)
echo ✅ 修復分支測試完成

REM 測試合併請求模式
echo.
echo 📋 步驟 7: 測試合併請求模式
echo 🔀 模擬合併請求環境...
set CI_COMMIT_BRANCH=feature/new-ui
set CI_MERGE_REQUEST_ID=123
set CI_MERGE_REQUEST_SOURCE_BRANCH_NAME=feature/new-ui
set CI_MERGE_REQUEST_TARGET_BRANCH_NAME=develop
set CI_PIPELINE_SOURCE=merge_request_event

echo 執行合併請求測試...
python feature_app.py --mode feature --feature-name "new-ui" --validate
if %errorlevel% neq 0 (
    echo ❌ 合併請求測試失敗
    pause
    exit /b 1
)
echo ✅ 合併請求測試完成

REM 執行單元測試
echo.
echo 📋 步驟 8: 執行單元測試
echo 🧪 執行基本功能測試...
python -m pytest test_feature_app.py::TestBasicFeatures -v >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 基本功能測試失敗
    echo 執行 'python -m pytest test_feature_app.py::TestBasicFeatures -v' 查看詳細錯誤
) else (
    echo ✅ 基本功能測試通過
)

echo.
echo 🧪 執行功能分支測試...
python -m pytest test_feature_app.py::TestFeatureBranch -v >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 功能分支測試失敗
    echo 執行 'python -m pytest test_feature_app.py::TestFeatureBranch -v' 查看詳細錯誤
) else (
    echo ✅ 功能分支測試通過
)

REM 測試不同動作
echo.
echo 📋 步驟 9: 測試不同動作
echo 🎬 測試處理動作...
set CI_COMMIT_BRANCH=develop
python feature_app.py --mode development --action process >nul 2>&1
echo ✅ 處理動作測試完成

echo 🚀 測試部署動作...
python feature_app.py --mode staging --action deploy >nul 2>&1
echo ✅ 部署動作測試完成

REM 檢查生成的報告
echo.
echo 📋 步驟 10: 檢查生成的報告
if exist app_report.json (
    echo 📊 應用程式報告已生成: app_report.json
    echo 報告內容預覽:
    type app_report.json | head -15
) else (
    echo ⚠️ 應用程式報告未生成
)

echo.
echo ========================================
echo 🎉 Stage 4 本地測試全部完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了複雜的條件執行語法
echo 2. 掌握了分支策略的設計和實作
echo 3. 理解了合併請求的自動化處理
echo 4. 學會了功能開關的管理和使用
echo 5. 掌握了環境變數的條件覆蓋
echo.
echo 🎯 新學到的 GitLab CI 功能:
echo 1. only/except: 精確控制 job 執行條件
echo 2. 正規表示式分支匹配: /^feature\/.*$/
echo 3. merge_requests: 合併請求專用 job
echo 4. environment: 動態環境管理 (review apps)
echo 5. when: manual/on_success/on_failure 觸發條件
echo 6. schedules: 定時任務執行
echo 7. variables: 條件變數設定
echo.
echo 🌟 分支策略最佳實踐:
echo - main: 完整測試 + 生產部署 (手動)
echo - develop: 開發測試 + 測試環境部署
echo - feature/*: 功能測試 + Review App
echo - hotfix/*: 緊急修復 + 快速部署
echo - merge_requests: 自動 Review App 部署
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄
echo 2. 建立不同的分支測試條件執行
echo 3. 實際體驗 Review App 的自動部署
echo 4. 進入 Stage 5 學習快取和 Artifacts 進階技術
echo.
pause

