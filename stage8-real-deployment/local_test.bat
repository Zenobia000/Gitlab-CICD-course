@echo off
chcp 65001 >nul
REM 🚀 Stage 8 - Windows 本地測試腳本 (真實部署流程)

echo.
echo ===============================================
echo 🚀 Stage 8 - 真實部署流程本地測試
echo ===============================================
echo.

REM 設定環境變數
set ENVIRONMENT=development
set SECRET_KEY=local-dev-secret-key
set DATABASE_URL=sqlite:///local_dev.db
set HOST=127.0.0.1
set PORT=5000

echo 📋 環境設定:
echo    ENVIRONMENT: %ENVIRONMENT%
echo    HOST: %HOST%
echo    PORT: %PORT%
echo    DATABASE_URL: %DATABASE_URL%
echo.

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 錯誤: 找不到 Python，請先安裝 Python 3.11+
    pause
    exit /b 1
)

echo ✅ Python 版本檢查通過
python --version
echo.

REM 安裝相依套件
echo 📦 安裝相依套件...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ 相依套件安裝失敗
    pause
    exit /b 1
)
echo ✅ 相依套件安裝完成
echo.

REM 執行測試
echo 🧪 執行單元測試...
python -m pytest test_deployment_app.py -v --cov=deployment_app
if errorlevel 1 (
    echo ❌ 測試失敗
    pause
    exit /b 1
)
echo ✅ 所有測試通過
echo.

REM 程式碼品質檢查
echo 🔍 程式碼品質檢查...
flake8 deployment_app.py test_deployment_app.py --max-line-length=120
if errorlevel 1 (
    echo ⚠️  程式碼品質檢查發現問題
) else (
    echo ✅ 程式碼品質檢查通過
)
echo.

REM Docker 相關測試 (可選)
docker --version >nul 2>&1
if not errorlevel 1 (
    echo 🐳 Docker 可用，執行容器測試...
    
    echo    建置 Docker Image...
    docker build -t cicd-learning-local:latest .
    if errorlevel 1 (
        echo ❌ Docker Image 建置失敗
    ) else (
        echo ✅ Docker Image 建置成功
        
        echo    測試 Docker 容器...
        docker run --rm -d --name cicd-learning-test -p 5001:5000 -e ENVIRONMENT=testing cicd-learning-local:latest
        timeout /t 5 >nul
        
        REM 健康檢查
        curl -f http://localhost:5001/health >nul 2>&1
        if errorlevel 1 (
            echo ❌ Docker 容器健康檢查失敗
        ) else (
            echo ✅ Docker 容器健康檢查通過
        )
        
        echo    停止測試容器...
        docker stop cicd-learning-test >nul 2>&1
    )
    echo.
) else (
    echo ⚠️  Docker 未安裝，跳過容器測試
    echo.
)

REM 啟動本地開發伺服器
echo 🎯 準備啟動本地開發伺服器...
echo.
echo 📍 應用程式將在以下位置啟動:
echo    🏠 首頁: http://%HOST%:%PORT%/
echo    🏥 健康檢查: http://%HOST%:%PORT%/health
echo    📊 系統狀態: http://%HOST%:%PORT%/api/status
echo    🏷️  版本資訊: http://%HOST%:%PORT%/api/version
echo    📈 應用程式指標: http://%HOST%:%PORT%/api/metrics
echo    🧪 測試端點: http://%HOST%:%PORT%/api/test
echo.
echo 按任意鍵啟動伺服器，或 Ctrl+C 退出...
pause >nul

echo 🚀 啟動本地開發伺服器...
python deployment_app.py


