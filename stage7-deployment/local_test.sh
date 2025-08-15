#!/bin/bash
# 🚀 Stage 7 - Linux/Mac 本地部署策略測試腳本
# 部署策略和容器化

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 7 - 部署策略和容器化${NC}"
echo "========================================"
echo

# 步驟 1: 環境檢查
echo -e "${BLUE}📋 步驟 1: 環境檢查${NC}"
if command -v python3 &> /dev/null; then
    echo "Python 版本：$(python3 --version)"
else
    echo -e "${RED}❌ Python3 未安裝${NC}"
    exit 1
fi

# 檢查 Docker
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✅ Docker 可用: $(docker --version)${NC}"
    DOCKER_AVAILABLE=true
else
    echo -e "${YELLOW}⚠️ Docker 不可用，跳過容器測試${NC}"
    DOCKER_AVAILABLE=false
fi

# 檢查 kubectl
if command -v kubectl &> /dev/null; then
    echo -e "${GREEN}✅ kubectl 可用: $(kubectl version --client --short 2>/dev/null)${NC}"
    KUBECTL_AVAILABLE=true
else
    echo -e "${YELLOW}⚠️ kubectl 不可用，跳過 Kubernetes 測試${NC}"
    KUBECTL_AVAILABLE=false
fi

# 檢查 Helm
if command -v helm &> /dev/null; then
    echo -e "${GREEN}✅ Helm 可用: $(helm version --short 2>/dev/null)${NC}"
    HELM_AVAILABLE=true
else
    echo -e "${YELLOW}⚠️ Helm 不可用，跳過 Helm 測試${NC}"
    HELM_AVAILABLE=false
fi

# 步驟 2: 安裝 Python 依賴
echo
echo -e "${BLUE}📋 步驟 2: 安裝依賴${NC}"
pip install Flask requests pyyaml psutil > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Python 依賴安裝完成${NC}"
else
    echo -e "${RED}❌ 依賴安裝失敗${NC}"
    exit 1
fi

# 步驟 3: 建立必要目錄
echo
echo -e "${BLUE}📋 步驟 3: 建立目錄結構${NC}"
mkdir -p logs config manifests charts monitoring k6
echo -e "${GREEN}✅ 目錄結構建立完成${NC}"

# 步驟 4: 測試部署應用程式
echo
echo -e "${BLUE}📋 步驟 4: 測試部署應用程式${NC}"
echo "🧪 測試應用程式基本功能..."
python3 deployment_app.py --help > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 部署應用程式正常${NC}"
else
    echo -e "${RED}❌ 部署應用程式異常${NC}"
fi

# 步驟 5: 測試健康檢查
echo
echo -e "${BLUE}📋 步驟 5: 測試健康檢查功能${NC}"
echo "🏥 啟動應用並測試健康檢查..."
python3 deployment_app.py --start-server &
SERVER_PID=$!
sleep 5

# 測試健康檢查端點
if curl -f http://localhost:5000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 健康檢查通過${NC}"
else
    echo -e "${RED}❌ 健康檢查失敗${NC}"
fi

if curl -f http://localhost:5000/ready > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 就緒檢查通過${NC}"
else
    echo -e "${RED}❌ 就緒檢查失敗${NC}"
fi

if curl -f http://localhost:5000/version > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 版本端點正常${NC}"
else
    echo -e "${RED}❌ 版本端點異常${NC}"
fi

# 停止測試伺服器
kill $SERVER_PID > /dev/null 2>&1

# 步驟 6: Docker 測試
if [ "$DOCKER_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 6: Docker 容器測試${NC}"
    echo "🐳 測試 Docker 建置..."
    
    # 建置開發映像
    if docker build -t deployment-app:test --target development . > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Docker 開發映像建置成功${NC}"
    else
        echo -e "${RED}❌ Docker 開發映像建置失敗${NC}"
    fi
    
    # 建置生產映像
    if docker build -t deployment-app:prod --target production . > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Docker 生產映像建置成功${NC}"
    else
        echo -e "${RED}❌ Docker 生產映像建置失敗${NC}"
    fi
    
    echo "🐳 測試容器運行..."
    if docker run --name test-app -d -p 8080:5000 deployment-app:test > /dev/null 2>&1; then
        sleep 10
        if curl -f http://localhost:8080/health > /dev/null 2>&1; then
            echo -e "${GREEN}✅ 容器健康檢查通過${NC}"
        else
            echo -e "${RED}❌ 容器健康檢查失敗${NC}"
        fi
        docker stop test-app > /dev/null 2>&1
        docker rm test-app > /dev/null 2>&1
    else
        echo -e "${RED}❌ 容器啟動失敗${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 6: 跳過 Docker 測試 (Docker 不可用)${NC}"
fi

# 步驟 7: Docker Compose 測試
if [ "$DOCKER_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 7: Docker Compose 測試${NC}"
    echo "🐳 檢查 Docker Compose 配置..."
    
    if docker-compose config > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Docker Compose 配置有效${NC}"
    else
        echo -e "${RED}❌ Docker Compose 配置無效${NC}"
    fi
    
    echo "🚀 啟動多服務環境..."
    if docker-compose up -d deployment-app redis > /dev/null 2>&1; then
        sleep 15
        if curl -f http://localhost:5000/health > /dev/null 2>&1; then
            echo -e "${GREEN}✅ Docker Compose 服務正常${NC}"
        else
            echo -e "${RED}❌ Docker Compose 服務異常${NC}"
        fi
        docker-compose down > /dev/null 2>&1
    else
        echo -e "${RED}❌ Docker Compose 啟動失敗${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 7: 跳過 Docker Compose 測試 (Docker 不可用)${NC}"
fi

# 步驟 8: Kubernetes 配置驗證
if [ "$KUBECTL_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 8: Kubernetes 配置驗證${NC}"
    echo "☸️ 驗證 Kubernetes 配置..."
    
    if kubectl apply --dry-run=client -f k8s/ > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Kubernetes 配置有效${NC}"
    else
        echo -e "${RED}❌ Kubernetes 配置無效${NC}"
    fi
    
    echo "☸️ 檢查命名空間配置..."
    if kubectl apply --dry-run=client -f k8s/namespace.yaml > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 命名空間配置有效${NC}"
    else
        echo -e "${RED}❌ 命名空間配置無效${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 8: 跳過 Kubernetes 測試 (kubectl 不可用)${NC}"
fi

# 步驟 9: Helm Chart 測試
if [ "$HELM_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 9: Helm Chart 驗證${NC}"
    echo "⎈ 驗證 Helm Chart..."
    
    if helm lint helm/ > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Helm Chart 語法正確${NC}"
    else
        echo -e "${RED}❌ Helm Chart 語法錯誤${NC}"
    fi
    
    if helm template test-release helm/ --dry-run > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Helm 模板渲染成功${NC}"
    else
        echo -e "${RED}❌ Helm 模板渲染失敗${NC}"
    fi
    
    echo "⎈ 打包 Helm Chart..."
    if helm package helm/ --destination charts/ > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Helm Chart 打包成功${NC}"
    else
        echo -e "${RED}❌ Helm Chart 打包失敗${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 9: 跳過 Helm 測試 (Helm 不可用)${NC}"
fi

# 步驟 10: 部署策略模擬測試
echo
echo -e "${BLUE}📋 步驟 10: 部署策略模擬測試${NC}"
echo "🔄 測試滾動更新策略..."
if python3 deployment_app.py --deploy --strategy rolling --environment development --app-name test-app --replicas 1 --image-tag test > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 滾動更新策略測試通過${NC}"
else
    echo -e "${RED}❌ 滾動更新策略測試失敗${NC}"
fi

echo "🔵🟢 測試藍綠部署策略..."
if python3 deployment_app.py --deploy --strategy blue-green --environment development --app-name test-app --replicas 1 --image-tag test > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 藍綠部署策略測試通過${NC}"
else
    echo -e "${RED}❌ 藍綠部署策略測試失敗${NC}"
fi

echo "🐤 測試金絲雀部署策略..."
if python3 deployment_app.py --deploy --strategy canary --environment development --app-name test-app --replicas 1 --image-tag test > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 金絲雀部署策略測試通過${NC}"
else
    echo -e "${RED}❌ 金絲雀部署策略測試失敗${NC}"
fi

# 步驟 11: 煙霧測試
echo
echo -e "${BLUE}📋 步驟 11: 煙霧測試${NC}"
echo "💨 執行煙霧測試..."
python3 deployment_app.py --start-server &
SERVER_PID=$!
sleep 5

if python3 deployment_app.py --smoke-test --environment development > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 煙霧測試通過${NC}"
else
    echo -e "${RED}❌ 煙霧測試失敗${NC}"
fi

kill $SERVER_PID > /dev/null 2>&1

# 步驟 12: 安全和效能檢查
echo
echo -e "${BLUE}📋 步驟 12: 安全和效能檢查${NC}"
echo "🛡️ 執行安全檢查..."
if [ "$DOCKER_AVAILABLE" = true ]; then
    if docker run --rm -v $(pwd):/workspace aquasec/trivy:latest filesystem --format table /workspace > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 安全掃描完成${NC}"
    else
        echo -e "${YELLOW}⚠️ 安全掃描異常（可能發現問題）${NC}"
    fi
else
    echo -e "${YELLOW}⚠️ 跳過安全掃描 (Docker 不可用)${NC}"
fi

echo "⚡ 執行效能檢查..."
if python3 deployment_app.py --comprehensive-health-check --endpoints http://localhost:5000 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 效能檢查通過${NC}"
else
    echo -e "${RED}❌ 效能檢查失敗${NC}"
fi

# 步驟 13: 配置文件驗證
echo
echo -e "${BLUE}📋 步驟 13: 配置檔案驗證${NC}"
echo "📄 驗證 YAML 配置..."
if python3 -c "import yaml; yaml.safe_load(open('docker-compose.yml'))" 2>/dev/null; then
    echo -e "${GREEN}✅ Docker Compose YAML 有效${NC}"
else
    echo -e "${RED}❌ Docker Compose YAML 無效${NC}"
fi

if [ -f "helm/values.yaml" ]; then
    if python3 -c "import yaml; yaml.safe_load(open('helm/values.yaml'))" 2>/dev/null; then
        echo -e "${GREEN}✅ Helm Values YAML 有效${NC}"
    else
        echo -e "${RED}❌ Helm Values YAML 無效${NC}"
    fi
fi

# 步驟 14: 檔案完整性檢查
echo
echo -e "${BLUE}📋 步驟 14: 檔案完整性檢查${NC}"
echo "📚 檢查必要檔案..."
REQUIRED_FILES="deployment_app.py docker-compose.yml Dockerfile .gitlab-ci.yml.example README.md"
MISSING_FILES=""

for file in $REQUIRED_FILES; do
    if [ ! -f "$file" ]; then
        MISSING_FILES="$MISSING_FILES $file"
    fi
done

if [ -z "$MISSING_FILES" ]; then
    echo -e "${GREEN}✅ 所有必要檔案都存在${NC}"
else
    echo -e "${RED}❌ 缺少檔案:$MISSING_FILES${NC}"
fi

echo "📁 檢查目錄結構..."
REQUIRED_DIRS="k8s helm monitoring"
for dir in $REQUIRED_DIRS; do
    if [ ! -d "$dir" ]; then
        echo -e "${RED}❌ 缺少目錄: $dir${NC}"
    else
        echo -e "${GREEN}✅ 目錄存在: $dir${NC}"
    fi
done

# 報告總結
echo
echo "========================================"
echo -e "${GREEN}🎉 Stage 7 部署策略測試完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了現代化的部署策略技術"
echo "2. 掌握了容器編排和微服務架構"
echo "3. 理解了 Kubernetes 和 Helm 的使用"
echo "4. 學會了藍綠、金絲雀、滾動部署"
echo "5. 掌握了監控、日誌和服務網格"
echo
echo -e "${YELLOW}🎯 新學到的部署技術:${NC}"
echo "1. 滾動更新: 零停機時間部署"
echo "2. 藍綠部署: 快速切換和回滾"
echo "3. 金絲雀發布: 風險控制的漸進部署"
echo "4. Kubernetes: 容器編排和管理"
echo "5. Helm Charts: 應用程式包管理"
echo "6. Docker Compose: 多服務協調"
echo "7. 服務發現: 微服務間通訊"
echo "8. 負載均衡: 流量分散和高可用"
echo
echo -e "${YELLOW}🚀 企業級部署最佳實踐:${NC}"
echo "- 多階段容器建置：開發、測試、生產環境分離"
echo "- 自動化部署流程：GitLab CI/CD 完整整合"
echo "- 監控和可觀測性：Prometheus + Grafana + Jaeger"
echo "- 高可用性設計：自動擴縮、健康檢查、故障轉移"
echo "- 安全性考量：最小權限、網路策略、映像掃描"
echo
echo -e "${PURPLE}🎊 恭喜完成整個 CI/CD 學習旅程！${NC}"
echo -e "${PURPLE}你現在已經掌握了從基礎到企業級的完整 DevOps 技能！${NC}"
echo
echo -e "${YELLOW}🚀 接下來可以：${NC}"
echo "1. 在實際專案中應用這些技術"
echo "2. 探索更進階的 GitOps 和 Service Mesh"
echo "3. 學習雲端原生技術 (Cloud Native)"
echo "4. 考慮 DevOps 相關認證 (CKA, CKAD, GitLab Certified)"
echo

