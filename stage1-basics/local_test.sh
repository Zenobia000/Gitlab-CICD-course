#!/bin/bash
# 🧪 Stage 1 - Linux/Mac 本地測試腳本
# 學習目標：在本地環境模擬 GitLab CI 的執行

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 1 - 基礎 CI/CD 本地測試${NC}"
echo "========================================"
echo

# 檢查 Python 是否安裝
echo -e "${BLUE}📋 步驟 1: 檢查 Python 環境${NC}"
if command -v python3 &> /dev/null; then
    echo "Python 版本: $(python3 --version)"
    echo -e "${GREEN}✅ Python 環境檢查完成${NC}"
else
    echo -e "${RED}❌ Python3 未安裝或不在 PATH 中${NC}"
    echo "請先安裝 Python 3.x"
    exit 1
fi
echo

# 模擬 GitLab CI 環境變數
echo -e "${BLUE}📋 步驟 2: 設定模擬環境變數${NC}"
export CI_PROJECT_NAME="cicd-allyouneed"
export CI_COMMIT_BRANCH="main"
export CI_JOB_NAME="local_test"
export CI_RUNNER_DESCRIPTION="local-linux-runner"
export CI_PIPELINE_ID="999"
export CI_COMMIT_SHORT_SHA="abc123"
echo -e "${GREEN}✅ 環境變數設定完成${NC}"
echo

# 執行 Hello World 模擬
echo -e "${BLUE}📋 步驟 3: 執行 Hello World 任務${NC}"
echo "🚀 歡迎來到 GitLab CI/CD 世界！"
echo "當前時間：$(date)"
echo "執行的 Runner：$CI_RUNNER_DESCRIPTION"
echo "專案名稱：$CI_PROJECT_NAME"
echo "分支名稱：$CI_COMMIT_BRANCH"
echo "提交 ID：$CI_COMMIT_SHORT_SHA"
echo -e "${GREEN}✅ Hello World 任務完成${NC}"
echo

# 執行環境資訊檢查
echo -e "${BLUE}📋 步驟 4: 環境資訊檢查${NC}"
echo "🔍 檢查執行環境資訊"
echo "作業系統：$(uname -a)"
echo "目前路徑：$(pwd)"
echo "環境變數："
echo "  CI_JOB_NAME = $CI_JOB_NAME"
echo "  CI_JOB_STAGE = hello"
echo "  CI_PIPELINE_ID = $CI_PIPELINE_ID"
echo -e "${GREEN}✅ 環境檢查完成${NC}"
echo

# 執行 Python 應用程式
echo -e "${BLUE}📋 步驟 5: 執行 Python 應用程式${NC}"
python3 simple_app.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Python 應用程式執行完成${NC}"
else
    echo -e "${RED}❌ Python 應用程式執行失敗${NC}"
    exit 1
fi
echo

echo "========================================"
echo -e "${GREEN}🎉 Stage 1 本地測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 學習總結:${NC}"
echo "1. 理解了 GitLab CI 的基本概念"
echo "2. 學會了 stages 和 jobs 的設定"
echo "3. 了解了 GitLab CI 環境變數的使用"
echo "4. 建立了第一個可執行的 Python 應用"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄的 .gitlab-ci.yml"
echo "2. 將代碼推送到 GitLab 觸發真正的 Pipeline"
echo "3. 進入 Stage 2 學習多 Jobs 和 Stages"
echo
