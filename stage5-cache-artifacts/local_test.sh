#!/bin/bash
# 🧪 Stage 5 - Linux/Mac 本地測試腳本
# 快取和 Artifacts 進階測試

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🚀 Stage 5 - 快取和 Artifacts 進階測試${NC}"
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

# 檢查 Docker (可選)
echo "檢查 Docker 環境..."
if command -v docker &> /dev/null; then
    echo -e "${GREEN}✅ Docker 可用: $(docker --version)${NC}"
    DOCKER_AVAILABLE=true
else
    echo -e "${YELLOW}⚠️ Docker 不可用，跳過容器測試${NC}"
    DOCKER_AVAILABLE=false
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

# 步驟 3: 測試快取管理器
echo
echo -e "${BLUE}📋 步驟 3: 測試快取管理器${NC}"
echo "🗂️ 測試基本快取功能..."
python3 -c "
from build_app import CacheManager
cache = CacheManager('.cache/test')
cache.save_to_cache('test_key', {'test': 'data'})
result = cache.load_from_cache('test_key')
print('快取測試:', '✅ 成功' if result else '❌ 失敗')
print('快取統計:', cache.get_cache_stats())
"
echo -e "${GREEN}✅ 快取管理器測試完成${NC}"

# 步驟 4: 測試單一模組建置
echo
echo -e "${BLUE}📋 步驟 4: 測試單一模組建置${NC}"
echo "🏗️ 建置核心模組..."
python3 build_app.py --module core --cache-dir .cache/single > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 核心模組建置成功${NC}"
else
    echo -e "${RED}❌ 核心模組建置失敗${NC}"
fi

echo "🌐 建置 API 模組..."
python3 build_app.py --module api --cache-dir .cache/single > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ API 模組建置成功${NC}"
else
    echo -e "${RED}❌ API 模組建置失敗${NC}"
fi

# 步驟 5: 測試並行建置
echo
echo -e "${BLUE}📋 步驟 5: 測試並行建置${NC}"
echo "⚡ 執行並行建置..."
python3 build_app.py --module all --parallel --cache-dir .cache/parallel > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 並行建置成功${NC}"
else
    echo -e "${RED}❌ 並行建置失敗${NC}"
fi

# 步驟 6: 測試快取效果
echo
echo -e "${BLUE}📋 步驟 6: 測試快取效果${NC}"
echo "🎯 第一次建置（建立快取）..."
start_time=$(date +%s.%N)
python3 build_app.py --module core --cache-dir .cache/speed > /dev/null 2>&1
first_end_time=$(date +%s.%N)
first_duration=$(echo "$first_end_time - $start_time" | bc -l)

echo "🎯 第二次建置（使用快取）..."
start_time=$(date +%s.%N)
python3 build_app.py --module core --cache-dir .cache/speed > /dev/null 2>&1
second_end_time=$(date +%s.%N)
second_duration=$(echo "$second_end_time - $start_time" | bc -l)

echo -e "${GREEN}✅ 快取效果測試完成${NC}"
printf "  第一次建置時間: %.2fs\n" $first_duration
printf "  第二次建置時間: %.2fs\n" $second_duration
if (( $(echo "$second_duration < $first_duration" | bc -l) )); then
    echo -e "  ${GREEN}🎯 快取有效，建置時間減少！${NC}"
else
    echo -e "  ${YELLOW}⚠️ 快取效果不明顯${NC}"
fi

# 步驟 7: 測試增量建置
echo
echo -e "${BLUE}📋 步驟 7: 測試增量建置${NC}"
echo "🔄 執行完整建置..."
python3 build_app.py --full --cache-dir .cache/incremental > /dev/null 2>&1

echo "🔄 執行增量建置..."
python3 build_app.py --incremental --cache-dir .cache/incremental > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 增量建置成功${NC}"
else
    echo -e "${RED}❌ 增量建置失敗${NC}"
fi

# 步驟 8: 建置統計和報告
echo
echo -e "${BLUE}📋 步驟 8: 建置統計和報告${NC}"
echo "📊 生成建置統計..."
python3 build_app.py --stats --cache-dir .cache/main
echo -e "${GREEN}✅ 建置統計完成${NC}"

# 步驟 9: 測試 Artifacts 管理
echo
echo -e "${BLUE}📋 步驟 9: 測試 Artifacts 管理${NC}"
echo "📦 檢查建置產出物..."
if [ -d "build" ]; then
    echo -e "${GREEN}✅ 建置目錄存在${NC}"
    find build -type f | head -10
    
    echo "📊 建置產出物統計:"
    file_count=$(find build -type f | wc -l)
    dir_count=$(find build -type d | wc -l)
    total_size=$(du -sh build 2>/dev/null | cut -f1)
    echo "  檔案數量: $file_count"
    echo "  目錄數量: $dir_count"
    echo "  總大小: $total_size"
else
    echo -e "${YELLOW}⚠️ 建置目錄不存在${NC}"
fi

# 步驟 10: 測試部署模擬
echo
echo -e "${BLUE}📋 步驟 10: 測試部署模擬${NC}"
echo "🚀 模擬部署流程..."
python3 build_app.py --deploy --version 5.0.0 > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 部署模擬成功${NC}"
else
    echo -e "${RED}❌ 部署模擬失敗${NC}"
fi

echo "🔥 測試快取預熱..."
python3 build_app.py --warm-cache > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 快取預熱成功${NC}"
else
    echo -e "${RED}❌ 快取預熱失敗${NC}"
fi

# 步驟 11: 執行單元測試
echo
echo -e "${BLUE}📋 步驟 11: 執行單元測試${NC}"
echo "🧪 執行快取管理器測試..."
python3 -m pytest test_build_app.py::TestCacheManager -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 快取管理器測試通過${NC}"
else
    echo -e "${RED}❌ 快取管理器測試失敗${NC}"
    echo "執行 'python3 -m pytest test_build_app.py::TestCacheManager -v' 查看詳細錯誤"
fi

echo "🧪 執行建置模組測試..."
python3 -m pytest test_build_app.py::TestBuildModules -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 建置模組測試通過${NC}"
else
    echo -e "${RED}❌ 建置模組測試失敗${NC}"
    echo "執行 'python3 -m pytest test_build_app.py::TestBuildModules -v' 查看詳細錯誤"
fi

echo "🧪 執行建置應用測試..."
python3 -m pytest test_build_app.py::TestBuildApp -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 建置應用測試通過${NC}"
else
    echo -e "${RED}❌ 建置應用測試失敗${NC}"
    echo "執行 'python3 -m pytest test_build_app.py::TestBuildApp -v' 查看詳細錯誤"
fi

# 步驟 12: Docker 測試 (如果可用)
if [ "$DOCKER_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 12: Docker 容器測試${NC}"
    echo "🐳 測試 Docker 建置..."
    docker build -t stage5-test --target testing . > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Docker 建置成功${NC}"
        
        echo "🐳 執行容器測試..."
        docker run --rm stage5-test echo "Container test passed" > /dev/null 2>&1
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ 容器測試成功${NC}"
        else
            echo -e "${RED}❌ 容器測試失敗${NC}"
        fi
    else
        echo -e "${RED}❌ Docker 建置失敗${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 12: 跳過 Docker 測試 (Docker 不可用)${NC}"
fi

# 步驟 13: 快取效能分析
echo
echo -e "${BLUE}📋 步驟 13: 快取效能分析${NC}"
echo "📊 快取目錄分析:"
if [ -d ".cache" ]; then
    for cache_type in $(find .cache -maxdepth 1 -type d | tail -n +2 | sort); do
        cache_name=$(basename "$cache_type")
        cache_size=$(du -sh "$cache_type" 2>/dev/null | cut -f1)
        cache_files=$(find "$cache_type" -type f | wc -l)
        echo "  快取類型: $cache_name"
        echo "    大小: $cache_size"
        echo "    檔案數: $cache_files"
    done
else
    echo -e "  ${YELLOW}⚠️ 快取目錄不存在${NC}"
fi

echo
echo "📊 建置產出物分析:"
if [ -d "build" ]; then
    module_count=$(find build -maxdepth 1 -type d | tail -n +2 | wc -l)
    total_files=$(find build -type f | wc -l)
    total_size=$(du -sh build 2>/dev/null | cut -f1)
    
    echo "  模組數量: $module_count 個模組"
    echo "  總檔案數量: $total_files 個檔案"
    echo "  總大小: $total_size"
    
    echo "  各模組詳情:"
    for module_dir in $(find build -maxdepth 1 -type d | tail -n +2 | sort); do
        module_name=$(basename "$module_dir")
        module_files=$(find "$module_dir" -type f | wc -l)
        module_size=$(du -sh "$module_dir" 2>/dev/null | cut -f1)
        echo "    $module_name: $module_files 檔案, $module_size"
    done
else
    echo -e "  ${YELLOW}⚠️ 建置目錄不存在${NC}"
fi

echo
echo "========================================"
echo -e "${GREEN}🎉 Stage 5 本地測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了多層次快取策略設計"
echo "2. 掌握了並行建置和增量建置"
echo "3. 理解了 Docker 多階段建置快取"
echo "4. 學會了大型專案的 Artifacts 管理"
echo "5. 掌握了建置效能最佳化技術"
echo
echo -e "${YELLOW}🎯 新學到的 GitLab CI 進階功能:${NC}"
echo "1. cache: 複雜的快取策略和快取鍵值設計"
echo "2. parallel: 矩陣建置和並行任務"
echo "3. artifacts: 版本化產出物和長期保存"
echo "4. dependencies: 精確的依賴關係控制"
echo "5. 增量建置: 檔案變更檢測和快取重用"
echo "6. Docker BuildKit: 多階段快取和最佳化"
echo
echo -e "${YELLOW}🏗️ 大型專案建置最佳實踐:${NC}"
echo "- 多層次快取：全域 > 依賴 > 建置 > Docker"
echo "- 並行策略：模組並行 + 環境矩陣"
echo "- 增量建置：雜湊檢測 + 智能快取"
echo "- Artifacts 管理：版本化 + 最佳化 + 歸檔"
echo "- 效能監控：建置時間 + 快取命中率"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄"
echo "2. 在 GitLab 體驗並行建置和快取效果"
echo "3. 嘗試使用 Docker 多階段建置"
echo "4. 進入 Stage 6 學習安全掃描和進階測試"
echo

