@echo off
chcp 65001 >nul
REM 🧪 Stage 2 - Windows 本地測試腳本
REM 模擬完整的 4 階段 CI/CD 流程

echo.
echo ========================================
echo 🚀 Stage 2 - 多 Jobs 和 Stages 本地測試
echo ========================================
echo.

REM 檢查 Python 環境
echo 📋 階段 1: 準備階段 (PREPARE)
echo.
echo 🔍 檢查執行環境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安裝或不在 PATH 中
    pause
    exit /b 1
)
echo Python 版本檢查完成
echo 專案：stage2-multi-jobs
echo 分支：main-local
echo Commit：local-test
echo.

echo 📦 安裝相依套件...
python -m pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 依賴安裝失敗
    pause
    exit /b 1
)
echo ✅ 相依套件安裝完成
echo.

REM 建置階段
echo 📋 階段 2: 建置階段 (BUILD)
echo.
echo 🔍 執行程式碼品質檢查...
flake8 app.py test_app.py --max-line-length=88 >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 程式碼風格檢查失敗
    echo 執行 'flake8 app.py test_app.py --max-line-length=88' 查看詳細錯誤
) else (
    echo ✅ 程式碼風格檢查通過
)
echo.

echo 🛡️ 執行安全掃描...
bandit -r . -f json -o bandit-report.json >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️ 安全掃描發現問題（但不阻止流程）
) else (
    echo ✅ 安全掃描通過
)
echo.

REM 測試階段
echo 📋 階段 3: 測試階段 (TEST)
echo.
echo 🧪 執行單元測試...
python -m pytest test_app.py -v --cov=app --cov-report=term >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 單元測試失敗
    echo 執行 'python -m pytest test_app.py -v' 查看詳細錯誤
    pause
    exit /b 1
)
echo ✅ 單元測試完成
echo.

echo 🔗 執行整合測試...
start /b python app.py >nul 2>&1
timeout /t 3 /nobreak >nul

REM 使用 PowerShell 進行 HTTP 測試
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:5000/health' -UseBasicParsing | Out-Null; Write-Host '✅ 整合測試通過' } catch { Write-Host '❌ 整合測試失敗' }"

REM 清理背景程序
taskkill /f /im python.exe >nul 2>&1
echo.

REM 部署階段
echo 📋 階段 4: 部署階段 (DEPLOY)
echo.
echo 🚀 部署到測試環境...
echo 環境：STAGING
echo 版本：local-test
echo ✅ 測試環境部署完成
echo.

echo 🌟 模擬生產環境部署（手動觸發）...
echo 環境：PRODUCTION
echo 版本：local-test
echo ✅ 生產環境部署完成
echo.

echo ========================================
echo 🎉 Stage 2 本地測試全部完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了 4 階段 CI/CD 流程：prepare → build → test → deploy
echo 2. 理解了並行執行：同一 stage 內的 jobs 同時執行
echo 3. 掌握了條件控制：only、when、allow_failure
echo 4. 建立了完整的 Flask 應用和測試
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄的 .gitlab-ci.yml
echo 2. 將代碼推送到 GitLab 觀察 Pipeline 執行
echo 3. 進入 Stage 3 學習環境變數和配置管理
echo.
pause


