#!/bin/bash
# 🧪 Stage 4 - Linux/Mac 本地測試腳本
# 條件執行和分支策略測試

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 4 - 條件執行和分支策略測試${NC}"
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

# 步驟 3: 測試主分支模式
echo
echo -e "${BLUE}📋 步驟 3: 測試主分支模式${NC}"
echo "🌟 模擬主分支環境..."
export CI_COMMIT_BRANCH="main"
export CI_COMMIT_SHA="abc123def456"
export CI_PIPELINE_SOURCE="push"
export ENABLE_EXPERIMENTAL_FEATURES="false"

echo "執行生產模式測試..."
python3 feature_app.py --mode production --validate > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 主分支測試完成${NC}"
else
    echo -e "${RED}❌ 主分支測試失敗${NC}"
    exit 1
fi

# 步驟 4: 測試開發分支模式
echo
echo -e "${BLUE}📋 步驟 4: 測試開發分支模式${NC}"
echo "🔧 模擬開發分支環境..."
export CI_COMMIT_BRANCH="develop"
export CI_COMMIT_SHA="dev456abc123"
export ENABLE_EXPERIMENTAL_FEATURES="true"

echo "執行開發模式測試..."
python3 feature_app.py --mode development --validate > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 開發分支測試完成${NC}"
else
    echo -e "${RED}❌ 開發分支測試失敗${NC}"
    exit 1
fi

# 步驟 5: 測試功能分支模式
echo
echo -e "${BLUE}📋 步驟 5: 測試功能分支模式${NC}"
echo "🌟 模擬功能分支環境..."
export CI_COMMIT_BRANCH="feature/user-authentication"
export CI_COMMIT_SHA="feat789abc123"
export ENABLE_EXPERIMENTAL_FEATURES="true"

echo "執行功能分支測試..."
python3 feature_app.py --mode feature --feature-name "user-authentication" --validate > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 功能分支測試完成${NC}"
else
    echo -e "${RED}❌ 功能分支測試失敗${NC}"
    exit 1
fi

# 步驟 6: 測試修復分支模式
echo
echo -e "${BLUE}📋 步驟 6: 測試修復分支模式${NC}"
echo "🚨 模擬修復分支環境..."
export CI_COMMIT_BRANCH="hotfix/critical-security-fix"
export CI_COMMIT_SHA="fix123abc456"
export ENABLE_EXPERIMENTAL_FEATURES="false"

echo "執行修復模式測試..."
python3 feature_app.py --mode hotfix --validate > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 修復分支測試完成${NC}"
else
    echo -e "${RED}❌ 修復分支測試失敗${NC}"
    exit 1
fi

# 步驟 7: 測試合併請求模式
echo
echo -e "${BLUE}📋 步驟 7: 測試合併請求模式${NC}"
echo "🔀 模擬合併請求環境..."
export CI_COMMIT_BRANCH="feature/new-ui"
export CI_MERGE_REQUEST_ID="123"
export CI_MERGE_REQUEST_SOURCE_BRANCH_NAME="feature/new-ui"
export CI_MERGE_REQUEST_TARGET_BRANCH_NAME="develop"
export CI_PIPELINE_SOURCE="merge_request_event"

echo "執行合併請求測試..."
python3 feature_app.py --mode feature --feature-name "new-ui" --validate > /dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 合併請求測試完成${NC}"
else
    echo -e "${RED}❌ 合併請求測試失敗${NC}"
    exit 1
fi

# 步驟 8: 執行單元測試
echo
echo -e "${BLUE}📋 步驟 8: 執行單元測試${NC}"
echo "🧪 執行基本功能測試..."
python3 -m pytest test_feature_app.py::TestBasicFeatures -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 基本功能測試通過${NC}"
else
    echo -e "${RED}❌ 基本功能測試失敗${NC}"
    echo "執行 'python3 -m pytest test_feature_app.py::TestBasicFeatures -v' 查看詳細錯誤"
fi

echo "🧪 執行功能分支測試..."
python3 -m pytest test_feature_app.py::TestFeatureBranch -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 功能分支測試通過${NC}"
else
    echo -e "${RED}❌ 功能分支測試失敗${NC}"
    echo "執行 'python3 -m pytest test_feature_app.py::TestFeatureBranch -v' 查看詳細錯誤"
fi

# 步驟 9: 測試不同動作
echo
echo -e "${BLUE}📋 步驟 9: 測試不同動作${NC}"
echo "🎬 測試處理動作..."
export CI_COMMIT_BRANCH="develop"
python3 feature_app.py --mode development --action process > /dev/null 2>&1
echo -e "${GREEN}✅ 處理動作測試完成${NC}"

echo "🚀 測試部署動作..."
python3 feature_app.py --mode staging --action deploy > /dev/null 2>&1
echo -e "${GREEN}✅ 部署動作測試完成${NC}"

# 步驟 10: 檢查生成的報告
echo
echo -e "${BLUE}📋 步驟 10: 檢查生成的報告${NC}"
if [ -f "app_report.json" ]; then
    echo "📊 應用程式報告已生成: app_report.json"
    echo "報告內容預覽:"
    head -15 app_report.json
else
    echo -e "${YELLOW}⚠️ 應用程式報告未生成${NC}"
fi

echo
echo "========================================"
echo -e "${GREEN}🎉 Stage 4 本地測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了複雜的條件執行語法"
echo "2. 掌握了分支策略的設計和實作"
echo "3. 理解了合併請求的自動化處理"
echo "4. 學會了功能開關的管理和使用"
echo "5. 掌握了環境變數的條件覆蓋"
echo
echo -e "${YELLOW}🎯 新學到的 GitLab CI 功能:${NC}"
echo "1. only/except: 精確控制 job 執行條件"
echo "2. 正規表示式分支匹配: /^feature\/.*$/"
echo "3. merge_requests: 合併請求專用 job"
echo "4. environment: 動態環境管理 (review apps)"
echo "5. when: manual/on_success/on_failure 觸發條件"
echo "6. schedules: 定時任務執行"
echo "7. variables: 條件變數設定"
echo
echo -e "${YELLOW}🌟 分支策略最佳實踐:${NC}"
echo "- main: 完整測試 + 生產部署 (手動)"
echo "- develop: 開發測試 + 測試環境部署"
echo "- feature/*: 功能測試 + Review App"
echo "- hotfix/*: 緊急修復 + 快速部署"
echo "- merge_requests: 自動 Review App 部署"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄"
echo "2. 建立不同的分支測試條件執行"
echo "3. 實際體驗 Review App 的自動部署"
echo "4. 進入 Stage 5 學習快取和 Artifacts 進階技術"
echo

