#!/bin/bash
# 🧪 Stage 2 - Linux/Mac 本地測試腳本
# 模擬完整的 4 階段 CI/CD 流程

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 2 - 多 Jobs 和 Stages 本地測試${NC}"
echo "========================================"
echo

# 階段 1: 準備階段
echo -e "${BLUE}📋 階段 1: 準備階段 (PREPARE)${NC}"
echo

echo "🔍 檢查執行環境..."
if command -v python3 &> /dev/null; then
    echo "Python 版本：$(python3 --version)"
    echo "專案：stage2-multi-jobs"
    echo "分支：main-local"
    echo "Commit：local-test"
else
    echo -e "${RED}❌ Python3 未安裝或不在 PATH 中${NC}"
    exit 1
fi
echo

echo "📦 安裝相依套件..."
python3 -m pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 相依套件安裝完成${NC}"
else
    echo -e "${RED}❌ 依賴安裝失敗${NC}"
    exit 1
fi
echo

# 階段 2: 建置階段
echo -e "${BLUE}📋 階段 2: 建置階段 (BUILD)${NC}"
echo

echo "🔍 執行程式碼品質檢查..."
if flake8 app.py test_app.py --max-line-length=88 > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 程式碼風格檢查通過${NC}"
else
    echo -e "${RED}❌ 程式碼風格檢查失敗${NC}"
    echo "執行 'flake8 app.py test_app.py --max-line-length=88' 查看詳細錯誤"
fi
echo

echo "🛡️ 執行安全掃描..."
if bandit -r . -f json -o bandit-report.json > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 安全掃描通過${NC}"
else
    echo -e "${YELLOW}⚠️ 安全掃描發現問題（但不阻止流程）${NC}"
fi
echo

# 階段 3: 測試階段
echo -e "${BLUE}📋 階段 3: 測試階段 (TEST)${NC}"
echo

echo "🧪 執行單元測試..."
if python3 -m pytest test_app.py -v --cov=app --cov-report=term > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 單元測試完成${NC}"
else
    echo -e "${RED}❌ 單元測試失敗${NC}"
    echo "執行 'python3 -m pytest test_app.py -v' 查看詳細錯誤"
    exit 1
fi
echo

echo "🔗 執行整合測試..."
python3 app.py > /dev/null 2>&1 &
APP_PID=$!
sleep 3

if curl -f http://localhost:5000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ 整合測試通過${NC}"
else
    echo -e "${RED}❌ 整合測試失敗${NC}"
    echo "應用程式無法正常啟動"
fi

# 清理背景程序
kill $APP_PID > /dev/null 2>&1
echo

# 階段 4: 部署階段
echo -e "${BLUE}📋 階段 4: 部署階段 (DEPLOY)${NC}"
echo

echo "🚀 部署到測試環境..."
echo "環境：STAGING"
echo "版本：local-test"
echo -e "${GREEN}✅ 測試環境部署完成${NC}"
echo

echo "🌟 模擬生產環境部署（手動觸發）..."
echo "環境：PRODUCTION"
echo "版本：local-test"
echo -e "${GREEN}✅ 生產環境部署完成${NC}"
echo

echo "========================================"
echo -e "${GREEN}🎉 Stage 2 本地測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了 4 階段 CI/CD 流程：prepare → build → test → deploy"
echo "2. 理解了並行執行：同一 stage 內的 jobs 同時執行"
echo "3. 掌握了條件控制：only、when、allow_failure"
echo "4. 建立了完整的 Flask 應用和測試"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄的 .gitlab-ci.yml"
echo "2. 將代碼推送到 GitLab 觀察 Pipeline 執行"
echo "3. 進入 Stage 3 學習環境變數和配置管理"
echo


