@echo off
chcp 65001 >nul
REM 🛡️ Stage 6 - Windows 本地安全測試腳本
REM 安全掃描和進階測試

echo.
echo ========================================
echo 🛡️ Stage 6 - 安全掃描和進階測試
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
    echo ⚠️ Docker 不可用，跳過容器安全測試
    set DOCKER_AVAILABLE=false
)

REM 安裝依賴
echo.
echo 📋 步驟 2: 安裝安全掃描依賴
echo 安裝基本依賴...
pip install Flask requests pytest pytest-cov bandit safety >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 基本依賴安裝失敗
    pause
    exit /b 1
)

echo 安裝額外安全工具...
pip install flake8 pylint psutil >nul 2>&1
echo ✅ 依賴安裝完成

REM 建立報告目錄
echo.
echo 📋 步驟 3: 建立報告目錄
mkdir reports >nul 2>&1
echo ✅ 報告目錄建立完成

REM 測試機密掃描
echo.
echo 📋 步驟 4: 測試機密掃描功能
echo 🔍 執行機密掃描...
python security_app.py --secret-scan --output reports\secrets.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 機密掃描成功
    if exist "reports\secrets.json" (
        echo   📊 報告已生成: reports\secrets.json
    )
) else (
    echo ❌ 機密掃描失敗
)

REM 測試 OWASP 檢查
echo.
echo 📋 步驟 5: 測試 OWASP Top 10 檢查
echo 🔟 執行 OWASP 檢查...
python security_app.py --owasp-check --output reports\owasp.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ OWASP 檢查成功
    if exist "reports\owasp.json" (
        echo   📊 報告已生成: reports\owasp.json
    )
) else (
    echo ❌ OWASP 檢查失敗
)

REM 測試合規性檢查
echo.
echo 📋 步驟 6: 測試合規性檢查
echo 🇪🇺 執行 GDPR 合規檢查...
python security_app.py --gdpr-check --output reports\gdpr.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ GDPR 檢查成功
) else (
    echo ❌ GDPR 檢查失敗
)

echo 🔒 執行 ISO 27001 檢查...
python security_app.py --iso27001-check --output reports\iso27001.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ ISO 27001 檢查成功
) else (
    echo ❌ ISO 27001 檢查失敗
)

echo 💳 執行 PCI DSS 檢查...
python security_app.py --pci-check --output reports\pci.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ PCI DSS 檢查成功
) else (
    echo ❌ PCI DSS 檢查失敗
)

echo 🏛️ 執行 NIST 檢查...
python security_app.py --nist-check --output reports\nist.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ NIST 檢查成功
) else (
    echo ❌ NIST 檢查失敗
)

REM 測試效能分析
echo.
echo 📋 步驟 7: 測試效能分析
echo 💾 執行記憶體分析...
python security_app.py --memory-profile --output reports\memory.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 記憶體分析成功
) else (
    echo ❌ 記憶體分析失敗
)

REM 測試 Bandit 安全掃描
echo.
echo 📋 步驟 8: 測試 Bandit 安全掃描
echo 🛡️ 執行 Bandit SAST 掃描...
bandit -r . -f json -o reports\bandit.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Bandit 掃描成功
    if exist "reports\bandit.json" (
        echo   📊 報告已生成: reports\bandit.json
    )
) else (
    echo ⚠️ Bandit 掃描完成（可能有發現）
)

REM 測試 Safety 依賴掃描
echo.
echo 📋 步驟 9: 測試 Safety 依賴掃描
echo 📦 執行 Safety 依賴掃描...
safety check --json --output reports\safety.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Safety 掃描成功
) else (
    echo ⚠️ Safety 掃描完成（可能發現漏洞）
)

REM 測試程式碼品質檢查
echo.
echo 📋 步驟 10: 測試程式碼品質檢查
echo 📏 執行 Flake8 程式碼風格檢查...
flake8 . --output-file=reports\flake8.txt >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Flake8 檢查通過
) else (
    echo ⚠️ Flake8 檢查完成（有風格問題）
)

echo 🔍 執行 Pylint 程式碼分析...
pylint *.py --output-format=json > reports\pylint.json 2>nul
if %errorlevel% equ 0 (
    echo ✅ Pylint 分析成功
) else (
    echo ⚠️ Pylint 分析完成（有改善建議）
)

REM 執行單元測試
echo.
echo 📋 步驟 11: 執行安全功能單元測試
echo 🧪 執行安全配置測試...
python -m pytest test_security_app.py::TestSecurityConfig -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 安全配置測試通過
) else (
    echo ❌ 安全配置測試失敗
    echo 執行 'python -m pytest test_security_app.py::TestSecurityConfig -v' 查看詳細錯誤
)

echo 🧪 執行機密掃描器測試...
python -m pytest test_security_app.py::TestSecretScanner -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 機密掃描器測試通過
) else (
    echo ❌ 機密掃描器測試失敗
    echo 執行 'python -m pytest test_security_app.py::TestSecretScanner -v' 查看詳細錯誤
)

echo 🧪 執行合規性檢查器測試...
python -m pytest test_security_app.py::TestComplianceChecker -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 合規性檢查器測試通過
) else (
    echo ❌ 合規性檢查器測試失敗
    echo 執行 'python -m pytest test_security_app.py::TestComplianceChecker -v' 查看詳細錯誤
)

REM 測試 Web 安全功能
echo.
echo 📋 步驟 12: 測試 Web 安全功能
echo 🌐 執行 Web 安全測試...
python -m pytest test_security_app.py::TestWebSecurityTester -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Web 安全測試通過
) else (
    echo ❌ Web 安全測試失敗
    echo 執行 'python -m pytest test_security_app.py::TestWebSecurityTester -v' 查看詳細錯誤
)

REM 效能基準測試
echo.
echo 📋 步驟 13: 效能基準測試
echo ⚡ 執行效能測試...
python -m pytest test_security_app.py::TestPerformance -v >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 效能測試通過
) else (
    echo ❌ 效能測試失敗
    echo 執行 'python -m pytest test_security_app.py::TestPerformance -v' 查看詳細錯誤
)

REM Docker 安全測試 (如果可用)
if "%DOCKER_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 14: Docker 安全測試
    echo 🐳 建置安全測試容器...
    docker build -t stage6-security --target testing . >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker 建置成功
        
        echo 🐳 執行容器安全測試...
        docker run --rm stage6-security >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ 容器安全測試成功
        ) else (
            echo ❌ 容器安全測試失敗
        )
    ) else (
        echo ❌ Docker 建置失敗
    )
) else (
    echo.
    echo 📋 步驟 14: 跳過 Docker 測試 (Docker 不可用)
)

REM 負載測試 (短時間)
echo.
echo 📋 步驟 15: 負載測試
echo ⚡ 執行短時間負載測試...
start /B python security_app.py --start-server >nul 2>&1
timeout /T 3 >nul 2>&1
python security_app.py --load-test --duration 5 --output reports\load_test.json >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 負載測試成功
) else (
    echo ❌ 負載測試失敗
)
taskkill /F /IM python.exe >nul 2>&1

REM 報告摘要分析
echo.
echo 📋 步驟 16: 生成報告摘要
echo 📊 分析安全掃描報告...
if exist "reports\" (
    echo   報告目錄內容:
    dir reports /b | findstr .json | head -10
    
    echo.
    echo   📈 報告統計:
    for %%f in (reports\*.json) do (
        echo     %%f: 存在
    )
) else (
    echo   ⚠️ 報告目錄不存在
)

echo.
echo ========================================
echo 🎉 Stage 6 安全測試全部完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了企業級安全掃描策略
echo 2. 掌握了 SAST/DAST 安全測試技術
echo 3. 理解了機密檢測和依賴漏洞掃描
echo 4. 學會了多種合規性框架檢查
echo 5. 掌握了程式碼品質和效能分析
echo.
echo 🎯 新學到的安全技術:
echo 1. Bandit: Python 程式碼安全掃描
echo 2. Safety: 依賴套件漏洞檢查
echo 3. Secret Detection: 機密資訊洩漏防護
echo 4. OWASP Top 10: Web 應用安全標準
echo 5. 合規性檢查: GDPR、ISO27001、PCI DSS、NIST
echo 6. 程式碼品質: Flake8、Pylint、Radon
echo 7. 效能測試: 記憶體分析、負載測試
echo 8. 容器安全: Docker 映像掃描
echo.
echo 🛡️ 企業級安全最佳實踐:
echo - 多層次安全掃描：SAST + DAST + 依賴掃描
echo - 自動化合規檢查：法規要求自動驗證
echo - 機密管理：防止敏感資訊洩漏
echo - 品質門檻：安全和品質並重
echo - 持續監控：效能和安全狀態監控
echo.
echo 🚀 接下來請:
echo 1. 複製 .gitlab-ci.yml.example 到根目錄
echo 2. 在 GitLab 體驗完整的安全掃描流程
echo 3. 設定安全門檻和品質標準
echo 4. 進入 Stage 7 學習部署策略和容器化
echo.
pause

