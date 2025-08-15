#!/bin/bash
# 🛡️ Stage 6 - Linux/Mac 本地安全測試腳本
# 安全掃描和進階測試

# 設定顏色輸出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo
echo "========================================"
echo -e "${BLUE}🛡️ Stage 6 - 安全掃描和進階測試${NC}"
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
    echo -e "${YELLOW}⚠️ Docker 不可用，跳過容器安全測試${NC}"
    DOCKER_AVAILABLE=false
fi

# 步驟 2: 安裝安全掃描依賴
echo
echo -e "${BLUE}📋 步驟 2: 安裝安全掃描依賴${NC}"
echo "安裝基本依賴..."
pip install Flask requests pytest pytest-cov bandit safety > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 基本依賴安裝完成${NC}"
else
    echo -e "${RED}❌ 基本依賴安裝失敗${NC}"
    exit 1
fi

echo "安裝額外安全工具..."
pip install flake8 pylint psutil > /dev/null 2>&1
echo -e "${GREEN}✅ 依賴安裝完成${NC}"

# 步驟 3: 建立報告目錄
echo
echo -e "${BLUE}📋 步驟 3: 建立報告目錄${NC}"
mkdir -p reports
echo -e "${GREEN}✅ 報告目錄建立完成${NC}"

# 步驟 4: 測試機密掃描功能
echo
echo -e "${BLUE}📋 步驟 4: 測試機密掃描功能${NC}"
echo "🔍 執行機密掃描..."
python3 security_app.py --secret-scan --output reports/secrets.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 機密掃描成功${NC}"
    if [ -f "reports/secrets.json" ]; then
        echo "  📊 報告已生成: reports/secrets.json"
    fi
else
    echo -e "${RED}❌ 機密掃描失敗${NC}"
fi

# 步驟 5: 測試 OWASP Top 10 檢查
echo
echo -e "${BLUE}📋 步驟 5: 測試 OWASP Top 10 檢查${NC}"
echo "🔟 執行 OWASP 檢查..."
python3 security_app.py --owasp-check --output reports/owasp.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ OWASP 檢查成功${NC}"
    if [ -f "reports/owasp.json" ]; then
        echo "  📊 報告已生成: reports/owasp.json"
    fi
else
    echo -e "${RED}❌ OWASP 檢查失敗${NC}"
fi

# 步驟 6: 測試合規性檢查
echo
echo -e "${BLUE}📋 步驟 6: 測試合規性檢查${NC}"
echo "🇪🇺 執行 GDPR 合規檢查..."
python3 security_app.py --gdpr-check --output reports/gdpr.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ GDPR 檢查成功${NC}"
else
    echo -e "${RED}❌ GDPR 檢查失敗${NC}"
fi

echo "🔒 執行 ISO 27001 檢查..."
python3 security_app.py --iso27001-check --output reports/iso27001.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ ISO 27001 檢查成功${NC}"
else
    echo -e "${RED}❌ ISO 27001 檢查失敗${NC}"
fi

echo "💳 執行 PCI DSS 檢查..."
python3 security_app.py --pci-check --output reports/pci.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ PCI DSS 檢查成功${NC}"
else
    echo -e "${RED}❌ PCI DSS 檢查失敗${NC}"
fi

echo "🏛️ 執行 NIST 檢查..."
python3 security_app.py --nist-check --output reports/nist.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ NIST 檢查成功${NC}"
else
    echo -e "${RED}❌ NIST 檢查失敗${NC}"
fi

# 步驟 7: 測試效能分析
echo
echo -e "${BLUE}📋 步驟 7: 測試效能分析${NC}"
echo "💾 執行記憶體分析..."
python3 security_app.py --memory-profile --output reports/memory.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 記憶體分析成功${NC}"
else
    echo -e "${RED}❌ 記憶體分析失敗${NC}"
fi

# 步驟 8: 測試 Bandit 安全掃描
echo
echo -e "${BLUE}📋 步驟 8: 測試 Bandit 安全掃描${NC}"
echo "🛡️ 執行 Bandit SAST 掃描..."
bandit -r . -f json -o reports/bandit.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Bandit 掃描成功${NC}"
    if [ -f "reports/bandit.json" ]; then
        echo "  📊 報告已生成: reports/bandit.json"
    fi
else
    echo -e "${YELLOW}⚠️ Bandit 掃描完成（可能有發現）${NC}"
fi

# 步驟 9: 測試 Safety 依賴掃描
echo
echo -e "${BLUE}📋 步驟 9: 測試 Safety 依賴掃描${NC}"
echo "📦 執行 Safety 依賴掃描..."
safety check --json --output reports/safety.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Safety 掃描成功${NC}"
else
    echo -e "${YELLOW}⚠️ Safety 掃描完成（可能發現漏洞）${NC}"
fi

# 步驟 10: 測試程式碼品質檢查
echo
echo -e "${BLUE}📋 步驟 10: 測試程式碼品質檢查${NC}"
echo "📏 執行 Flake8 程式碼風格檢查..."
flake8 . --output-file=reports/flake8.txt > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Flake8 檢查通過${NC}"
else
    echo -e "${YELLOW}⚠️ Flake8 檢查完成（有風格問題）${NC}"
fi

echo "🔍 執行 Pylint 程式碼分析..."
pylint *.py --output-format=json > reports/pylint.json 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Pylint 分析成功${NC}"
else
    echo -e "${YELLOW}⚠️ Pylint 分析完成（有改善建議）${NC}"
fi

# 步驟 11: 執行安全功能單元測試
echo
echo -e "${BLUE}📋 步驟 11: 執行安全功能單元測試${NC}"
echo "🧪 執行安全配置測試..."
python3 -m pytest test_security_app.py::TestSecurityConfig -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 安全配置測試通過${NC}"
else
    echo -e "${RED}❌ 安全配置測試失敗${NC}"
    echo "執行 'python3 -m pytest test_security_app.py::TestSecurityConfig -v' 查看詳細錯誤"
fi

echo "🧪 執行機密掃描器測試..."
python3 -m pytest test_security_app.py::TestSecretScanner -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 機密掃描器測試通過${NC}"
else
    echo -e "${RED}❌ 機密掃描器測試失敗${NC}"
    echo "執行 'python3 -m pytest test_security_app.py::TestSecretScanner -v' 查看詳細錯誤"
fi

echo "🧪 執行合規性檢查器測試..."
python3 -m pytest test_security_app.py::TestComplianceChecker -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 合規性檢查器測試通過${NC}"
else
    echo -e "${RED}❌ 合規性檢查器測試失敗${NC}"
    echo "執行 'python3 -m pytest test_security_app.py::TestComplianceChecker -v' 查看詳細錯誤"
fi

# 步驟 12: 測試 Web 安全功能
echo
echo -e "${BLUE}📋 步驟 12: 測試 Web 安全功能${NC}"
echo "🌐 執行 Web 安全測試..."
python3 -m pytest test_security_app.py::TestWebSecurityTester -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Web 安全測試通過${NC}"
else
    echo -e "${RED}❌ Web 安全測試失敗${NC}"
    echo "執行 'python3 -m pytest test_security_app.py::TestWebSecurityTester -v' 查看詳細錯誤"
fi

# 步驟 13: 效能基準測試
echo
echo -e "${BLUE}📋 步驟 13: 效能基準測試${NC}"
echo "⚡ 執行效能測試..."
python3 -m pytest test_security_app.py::TestPerformance -v > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 效能測試通過${NC}"
else
    echo -e "${RED}❌ 效能測試失敗${NC}"
    echo "執行 'python3 -m pytest test_security_app.py::TestPerformance -v' 查看詳細錯誤"
fi

# 步驟 14: Docker 安全測試 (如果可用)
if [ "$DOCKER_AVAILABLE" = true ]; then
    echo
    echo -e "${BLUE}📋 步驟 14: Docker 安全測試${NC}"
    echo "🐳 建置安全測試容器..."
    docker build -t stage6-security --target testing . > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Docker 建置成功${NC}"
        
        echo "🐳 執行容器安全測試..."
        docker run --rm stage6-security > /dev/null 2>&1
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ 容器安全測試成功${NC}"
        else
            echo -e "${RED}❌ 容器安全測試失敗${NC}"
        fi
    else
        echo -e "${RED}❌ Docker 建置失敗${NC}"
    fi
else
    echo
    echo -e "${BLUE}📋 步驟 14: 跳過 Docker 測試 (Docker 不可用)${NC}"
fi

# 步驟 15: 負載測試 (短時間)
echo
echo -e "${BLUE}📋 步驟 15: 負載測試${NC}"
echo "⚡ 執行短時間負載測試..."
python3 security_app.py --start-server &
SERVER_PID=$!
sleep 3
python3 security_app.py --load-test --duration 5 --output reports/load_test.json > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 負載測試成功${NC}"
else
    echo -e "${RED}❌ 負載測試失敗${NC}"
fi
kill $SERVER_PID > /dev/null 2>&1

# 步驟 16: 生成報告摘要
echo
echo -e "${BLUE}📋 步驟 16: 生成報告摘要${NC}"
echo "📊 分析安全掃描報告..."
if [ -d "reports" ]; then
    echo "  報告目錄內容:"
    ls -la reports/*.json 2>/dev/null | head -10
    
    echo
    echo "  📈 報告統計:"
    for report in reports/*.json; do
        if [ -f "$report" ]; then
            size=$(du -h "$report" | cut -f1)
            echo "    $(basename "$report"): $size"
        fi
    done
    
    # 計算總報告數
    report_count=$(ls -1 reports/*.json 2>/dev/null | wc -l)
    echo "  📊 總報告數量: $report_count 個"
else
    echo -e "  ${YELLOW}⚠️ 報告目錄不存在${NC}"
fi

echo
echo "========================================"
echo -e "${GREEN}🎉 Stage 6 安全測試全部完成！${NC}"
echo "========================================"
echo
echo -e "${YELLOW}📚 本階段學習重點:${NC}"
echo "1. 學會了企業級安全掃描策略"
echo "2. 掌握了 SAST/DAST 安全測試技術"
echo "3. 理解了機密檢測和依賴漏洞掃描"
echo "4. 學會了多種合規性框架檢查"
echo "5. 掌握了程式碼品質和效能分析"
echo
echo -e "${YELLOW}🎯 新學到的安全技術:${NC}"
echo "1. Bandit: Python 程式碼安全掃描"
echo "2. Safety: 依賴套件漏洞檢查"
echo "3. Secret Detection: 機密資訊洩漏防護"
echo "4. OWASP Top 10: Web 應用安全標準"
echo "5. 合規性檢查: GDPR、ISO27001、PCI DSS、NIST"
echo "6. 程式碼品質: Flake8、Pylint、Radon"
echo "7. 效能測試: 記憶體分析、負載測試"
echo "8. 容器安全: Docker 映像掃描"
echo
echo -e "${YELLOW}🛡️ 企業級安全最佳實踐:${NC}"
echo "- 多層次安全掃描：SAST + DAST + 依賴掃描"
echo "- 自動化合規檢查：法規要求自動驗證"
echo "- 機密管理：防止敏感資訊洩漏"
echo "- 品質門檻：安全和品質並重"
echo "- 持續監控：效能和安全狀態監控"
echo
echo -e "${YELLOW}🚀 接下來請:${NC}"
echo "1. 複製 .gitlab-ci.yml.example 到根目錄"
echo "2. 在 GitLab 體驗完整的安全掃描流程"
echo "3. 設定安全門檻和品質標準"
echo "4. 進入 Stage 7 學習部署策略和容器化"
echo

