#!/bin/bash
# 🧪 Stage 3 - Linux/Mac 本地測試腳本
# 環境變數和配置管理測試

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 3 - 環境變數和配置管理測試${NC}"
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

# 步驟 2: 安裝依賴
echo
echo -e "${BLUE}📋 步驟 2: 安裝依賴${NC}"
pip install -r requirements.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 依賴安裝完成${NC}"
else
    echo -e "${RED}❌ 依賴安裝失敗${NC}"
    exit 1
fi

# 步驟 3: 測試開發環境配置
echo
echo -e "${BLUE}📋 步驟 3: 測試開發環境配置${NC}"
echo "🛠️ 設定開發環境變數..."
export APP_NAME="cicd-config-app-dev"
export APP_VERSION="3.0.0-dev"
export ENVIRONMENT="development"
export DEBUG="true"
export DATABASE_URL="sqlite:///test_dev.db"
export LOG_LEVEL="DEBUG"

echo "執行開發環境測試..."
python3 config_app.py > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 開發環境測試完成${NC}"
else
    echo -e "${RED}❌ 開發環境測試失敗${NC}"
    exit 1
fi

# 步驟 4: 測試測試環境配置
echo
echo -e "${BLUE}📋 步驟 4: 測試測試環境配置${NC}"
echo "🧪 設定測試環境變數..."
export APP_NAME="cicd-config-app-staging"
export APP_VERSION="3.0.0-staging"
export ENVIRONMENT="staging"
export DEBUG="false"
export DATABASE_URL="postgresql://staging_test"
export API_KEY="staging-test-key-123"
export LOG_LEVEL="INFO"

echo "執行測試環境測試..."
python3 config_app.py > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 測試環境測試完成${NC}"
else
    echo -e "${RED}❌ 測試環境測試失敗${NC}"
    exit 1
fi

# 步驟 5: 測試生產環境配置
echo
echo -e "${BLUE}📋 步驟 5: 測試生產環境配置${NC}"
echo "🌟 設定生產環境變數..."
export APP_NAME="cicd-config-app"
export APP_VERSION="3.0.0"
export ENVIRONMENT="production"
export DEBUG="false"
export DATABASE_URL="postgresql://production_test"
export API_KEY="production-test-key-456"
export LOG_LEVEL="WARNING"

echo "執行生產環境測試..."
python3 config_app.py > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 生產環境測試完成${NC}"
else
    echo -e "${RED}❌ 生產環境測試失敗${NC}"
    exit 1
fi

# 步驟 6: 執行單元測試
echo
echo -e "${BLUE}📋 步驟 6: 執行單元測試${NC}"
echo "🧪 執行配置管理單元測試..."
python3 -m pytest test_config_app.py -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 單元測試完成${NC}"
else
    echo -e "${RED}❌ 單元測試失敗${NC}"
    echo "執行 'python3 -m pytest test_config_app.py -v' 查看詳細錯誤"
    exit 1
fi

# 步驟 7: 模擬 GitLab CI 環境
echo
echo -e "${BLUE}📋 步驟 7: 模擬 GitLab CI 環境${NC}"
echo "🔧 設定 CI 環境變數..."
export CI_PROJECT_NAME="cicd-allyouneed"
export CI_COMMIT_BRANCH="main"
export CI_COMMIT_SHORT_SHA="abc123"
export CI_PIPELINE_ID="999"
export CI_JOB_NAME="local_test"
export CI_RUNNER_DESCRIPTION="local-linux-runner"

echo "執行 CI 環境測試..."
python3 config_app.py > /dev/null
echo -e "${GREEN}✅ CI 環境測試完成${NC}"

# 步驟 8: 測試配置報告生成
echo
echo -e "${BLUE}📋 步驟 8: 生成配置報告${NC}"
if [ -f "config_report.json" ]; then
    echo "📊 配置報告已生成: config_report.json"
    echo "報告內容預覽:"
    head -10 config_report.json
else
    echo -e "${YELLOW}⚠️ 配置報告未生成${NC}"
fi

echo
echo "========================================"
echo -e "${GREEN}🎉 Stage 3 本地測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了多環境配置管理"
echo "2. 掌握了環境變數的使用和驗證"
echo "3. 理解了機密資訊的處理方式"
echo "4. 學會了配置報告的生成"
echo
echo -e "${YELLOW}🎯 新學到的 GitLab CI 功能:${NC}"
echo "1. variables: 全域和 job 層級變數定義"
echo "2. cache: 依賴快取和建置優化"
echo "3. artifacts: 跨 job 檔案傳遞"
echo "4. dependencies: 指定 artifacts 來源"
echo "5. environment: 部署環境定義"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄"
echo "2. 在 GitLab 設定機密變數 (Settings > CI/CD > Variables)"
echo "3. 推送代碼觀察快取和 artifacts 運作"
echo "4. 進入 Stage 4 學習條件執行和分支策略"
echo


