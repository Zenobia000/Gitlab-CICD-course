@echo off
chcp 65001 >nul
REM 🚀 Stage 7 - Windows 本地部署策略測試腳本
REM 部署策略和容器化

echo.
echo ========================================
echo 🚀 Stage 7 - 部署策略和容器化
echo ========================================
echo.

REM 檢查環境
echo 📋 步驟 1: 環境檢查
python --version
if %errorlevel% neq 0 (
    echo ❌ Python 未安裝
    pause
    exit /b 1
)

REM 檢查 Docker
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Docker 可用
    set DOCKER_AVAILABLE=true
) else (
    echo ⚠️ Docker 不可用，跳過容器測試
    set DOCKER_AVAILABLE=false
)

REM 檢查 kubectl
kubectl version --client >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ kubectl 可用
    set KUBECTL_AVAILABLE=true
) else (
    echo ⚠️ kubectl 不可用，跳過 Kubernetes 測試
    set KUBECTL_AVAILABLE=false
)

REM 檢查 Helm
helm version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Helm 可用
    set HELM_AVAILABLE=true
) else (
    echo ⚠️ Helm 不可用，跳過 Helm 測試
    set HELM_AVAILABLE=false
)

REM 安裝 Python 依賴
echo.
echo 📋 步驟 2: 安裝依賴
pip install Flask requests pyyaml psutil >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 依賴安裝失敗
    pause
    exit /b 1
)
echo ✅ Python 依賴安裝完成

REM 建立必要目錄
echo.
echo 📋 步驟 3: 建立目錄結構
mkdir logs >nul 2>&1
mkdir config >nul 2>&1
mkdir manifests >nul 2>&1
mkdir charts >nul 2>&1
mkdir monitoring >nul 2>&1
mkdir k6 >nul 2>&1
echo ✅ 目錄結構建立完成

REM 測試部署應用程式
echo.
echo 📋 步驟 4: 測試部署應用程式
echo 🧪 測試應用程式基本功能...
python deployment_app.py --help >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 部署應用程式正常
) else (
    echo ❌ 部署應用程式異常
)

REM 測試健康檢查
echo.
echo 📋 步驟 5: 測試健康檢查功能
echo 🏥 啟動應用並測試健康檢查...
start /B python deployment_app.py --start-server >nul 2>&1
timeout /T 5 >nul 2>&1

curl -f http://localhost:5000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 健康檢查通過
) else (
    echo ❌ 健康檢查失敗
)

curl -f http://localhost:5000/ready >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 就緒檢查通過
) else (
    echo ❌ 就緒檢查失敗
)

curl -f http://localhost:5000/version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 版本端點正常
) else (
    echo ❌ 版本端點異常
)

taskkill /F /IM python.exe >nul 2>&1

REM Docker 測試
if "%DOCKER_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 6: Docker 容器測試
    echo 🐳 測試 Docker 建置...
    
    docker build -t deployment-app:test --target development . >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker 開發映像建置成功
    ) else (
        echo ❌ Docker 開發映像建置失敗
    )
    
    docker build -t deployment-app:prod --target production . >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker 生產映像建置成功
    ) else (
        echo ❌ Docker 生產映像建置失敗
    )
    
    echo 🐳 測試容器運行...
    docker run --name test-app -d -p 8080:5000 deployment-app:test >nul 2>&1
    if %errorlevel% equ 0 (
        timeout /T 10 >nul 2>&1
        curl -f http://localhost:8080/health >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ 容器健康檢查通過
        ) else (
            echo ❌ 容器健康檢查失敗
        )
        docker stop test-app >nul 2>&1
        docker rm test-app >nul 2>&1
    ) else (
        echo ❌ 容器啟動失敗
    )
) else (
    echo.
    echo 📋 步驟 6: 跳過 Docker 測試 (Docker 不可用)
)

REM Docker Compose 測試
if "%DOCKER_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 7: Docker Compose 測試
    echo 🐳 檢查 Docker Compose 配置...
    
    docker-compose config >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Docker Compose 配置有效
    ) else (
        echo ❌ Docker Compose 配置無效
    )
    
    echo 🚀 啟動多服務環境...
    docker-compose up -d deployment-app redis >nul 2>&1
    if %errorlevel% equ 0 (
        timeout /T 15 >nul 2>&1
        curl -f http://localhost:5000/health >nul 2>&1
        if %errorlevel% equ 0 (
            echo ✅ Docker Compose 服務正常
        ) else (
            echo ❌ Docker Compose 服務異常
        )
        docker-compose down >nul 2>&1
    ) else (
        echo ❌ Docker Compose 啟動失敗
    )
) else (
    echo.
    echo 📋 步驟 7: 跳過 Docker Compose 測試 (Docker 不可用)
)

REM Kubernetes 配置驗證
if "%KUBECTL_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 8: Kubernetes 配置驗證
    echo ☸️ 驗證 Kubernetes 配置...
    
    kubectl apply --dry-run=client -f k8s/ >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Kubernetes 配置有效
    ) else (
        echo ❌ Kubernetes 配置無效
    )
    
    echo ☸️ 檢查命名空間配置...
    kubectl apply --dry-run=client -f k8s/namespace.yaml >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ 命名空間配置有效
    ) else (
        echo ❌ 命名空間配置無效
    )
) else (
    echo.
    echo 📋 步驟 8: 跳過 Kubernetes 測試 (kubectl 不可用)
)

REM Helm Chart 測試
if "%HELM_AVAILABLE%"=="true" (
    echo.
    echo 📋 步驟 9: Helm Chart 驗證
    echo ⎈ 驗證 Helm Chart...
    
    helm lint helm/ >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Helm Chart 語法正確
    ) else (
        echo ❌ Helm Chart 語法錯誤
    )
    
    helm template test-release helm/ --dry-run >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Helm 模板渲染成功
    ) else (
        echo ❌ Helm 模板渲染失敗
    )
    
    echo ⎈ 打包 Helm Chart...
    helm package helm/ --destination charts/ >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ Helm Chart 打包成功
    ) else (
        echo ❌ Helm Chart 打包失敗
    )
) else (
    echo.
    echo 📋 步驟 9: 跳過 Helm 測試 (Helm 不可用)
)

REM 部署策略模擬測試
echo.
echo 📋 步驟 10: 部署策略模擬測試
echo 🔄 測試滾動更新策略...
python deployment_app.py --deploy --strategy rolling --environment development --app-name test-app --replicas 1 --image-tag test >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 滾動更新策略測試通過
) else (
    echo ❌ 滾動更新策略測試失敗
)

echo 🔵🟢 測試藍綠部署策略...
python deployment_app.py --deploy --strategy blue-green --environment development --app-name test-app --replicas 1 --image-tag test >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 藍綠部署策略測試通過
) else (
    echo ❌ 藍綠部署策略測試失敗
)

echo 🐤 測試金絲雀部署策略...
python deployment_app.py --deploy --strategy canary --environment development --app-name test-app --replicas 1 --image-tag test >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 金絲雀部署策略測試通過
) else (
    echo ❌ 金絲雀部署策略測試失敗
)

REM 煙霧測試
echo.
echo 📋 步驟 11: 煙霧測試
echo 💨 執行煙霧測試...
start /B python deployment_app.py --start-server >nul 2>&1
timeout /T 5 >nul 2>&1

python deployment_app.py --smoke-test --environment development >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 煙霧測試通過
) else (
    echo ❌ 煙霧測試失敗
)

taskkill /F /IM python.exe >nul 2>&1

REM 安全和效能檢查
echo.
echo 📋 步驟 12: 安全和效能檢查
echo 🛡️ 執行安全檢查...
if "%DOCKER_AVAILABLE%"=="true" (
    docker run --rm -v %cd%:/workspace aquasec/trivy:latest filesystem --format table /workspace >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✅ 安全掃描完成
    ) else (
        echo ⚠️ 安全掃描異常（可能發現問題）
    )
) else (
    echo ⚠️ 跳過安全掃描 (Docker 不可用)
)

echo ⚡ 執行效能檢查...
python deployment_app.py --comprehensive-health-check --endpoints http://localhost:5000 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ 效能檢查通過
) else (
    echo ❌ 效能檢查失敗
)

REM 配置文件驗證
echo.
echo 📋 步驟 13: 配置檔案驗證
echo 📄 驗證 YAML 配置...
python -c "import yaml; yaml.safe_load(open('docker-compose.yml'))" 2>nul
if %errorlevel% equ 0 (
    echo ✅ Docker Compose YAML 有效
) else (
    echo ❌ Docker Compose YAML 無效
)

if exist "helm\values.yaml" (
    python -c "import yaml; yaml.safe_load(open('helm/values.yaml'))" 2>nul
    if %errorlevel% equ 0 (
        echo ✅ Helm Values YAML 有效
    ) else (
        echo ❌ Helm Values YAML 無效
    )
)

REM 文檔和檔案完整性檢查
echo.
echo 📋 步驟 14: 檔案完整性檢查
echo 📚 檢查必要檔案...
set REQUIRED_FILES=deployment_app.py docker-compose.yml Dockerfile .gitlab-ci.yml.example README.md
set MISSING_FILES=

for %%f in (%REQUIRED_FILES%) do (
    if not exist "%%f" (
        set MISSING_FILES=!MISSING_FILES! %%f
    )
)

if "%MISSING_FILES%"=="" (
    echo ✅ 所有必要檔案都存在
) else (
    echo ❌ 缺少檔案: %MISSING_FILES%
)

echo 📁 檢查目錄結構...
set REQUIRED_DIRS=k8s helm monitoring
for %%d in (%REQUIRED_DIRS%) do (
    if not exist "%%d" (
        echo ❌ 缺少目錄: %%d
    ) else (
        echo ✅ 目錄存在: %%d
    )
)

REM 報告總結
echo.
echo ========================================
echo 🎉 Stage 7 部署策略測試完成！
echo ========================================
echo.
echo 📚 本階段學習重點:
echo 1. 學會了現代化的部署策略技術
echo 2. 掌握了容器編排和微服務架構
echo 3. 理解了 Kubernetes 和 Helm 的使用
echo 4. 學會了藍綠、金絲雀、滾動部署
echo 5. 掌握了監控、日誌和服務網格
echo.
echo 🎯 新學到的部署技術:
echo 1. 滾動更新: 零停機時間部署
echo 2. 藍綠部署: 快速切換和回滾
echo 3. 金絲雀發布: 風險控制的漸進部署
echo 4. Kubernetes: 容器編排和管理
echo 5. Helm Charts: 應用程式包管理
echo 6. Docker Compose: 多服務協調
echo 7. 服務發現: 微服務間通訊
echo 8. 負載均衡: 流量分散和高可用
echo.
echo 🚀 企業級部署最佳實踐:
echo - 多階段容器建置：開發、測試、生產環境分離
echo - 自動化部署流程：GitLab CI/CD 完整整合
echo - 監控和可觀測性：Prometheus + Grafana + Jaeger
echo - 高可用性設計：自動擴縮、健康檢查、故障轉移
echo - 安全性考量：最小權限、網路策略、映像掃描
echo.
echo 🎊 恭喜完成整個 CI/CD 學習旅程！
echo 你現在已經掌握了從基礎到企業級的完整 DevOps 技能！
echo.
echo 🚀 接下來可以：
echo 1. 在實際專案中應用這些技術
echo 2. 探索更進階的 GitOps 和 Service Mesh
echo 3. 學習雲端原生技術 (Cloud Native)
echo 4. 考慮 DevOps 相關認證 (CKA, CKAD, GitLab Certified)
echo.
pause

