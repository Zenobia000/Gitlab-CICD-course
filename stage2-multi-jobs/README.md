# 🎯 Stage 2: 多 Jobs 和 Stages

歡迎來到第二階段！這裡你將學習如何建立完整的 CI/CD 流程，包含多個階段和並行執行的任務。

## 📚 學習目標

在這個階段，你將學會：

1. **完整的 CI/CD 流程設計**
   - 4 個主要階段：準備 → 建置 → 測試 → 部署
   - 理解每個階段的作用和目的

2. **Jobs 執行策略**
   - 同一 stage 內 jobs 並行執行
   - 不同 stages 序列執行
   - Job 依賴關係管理

3. **進階控制機制**
   - 條件執行：`only`、`when`
   - 容錯處理：`allow_failure`
   - 手動觸發和自動觸發

4. **實際應用開發**
   - Flask Web 應用程式
   - 單元測試和整合測試
   - 程式碼品質檢查和安全掃描

## 📁 檔案說明

| 檔案名稱 | 用途 |
|---------|------|
| `.gitlab-ci.yml.example` | 完整的 4 階段 CI/CD 配置 |
| `app.py` | Flask Web 應用程式 |
| `test_app.py` | 單元測試檔案 |
| `requirements.txt` | Python 依賴清單 |
| `local_test.bat` | Windows 本地測試腳本 |
| `local_test.sh` | Linux/Mac 本地測試腳本 |
| `README.md` | 本說明檔案 |

## 🚀 如何使用

### 步驟 1: 本地測試

**Windows 用戶：**
```cmd
cd stage2-multi-jobs
local_test.bat
```

**Linux/Mac 用戶：**
```bash
cd stage2-multi-jobs
./local_test.sh
```

### 步驟 2: GitLab 部署

1. 複製配置檔案到根目錄：
   ```cmd
   # Windows
   copy stage2-multi-jobs\.gitlab-ci.yml.example .gitlab-ci.yml
   
   # Linux/Mac
   cp stage2-multi-jobs/.gitlab-ci.yml.example .gitlab-ci.yml
   ```

2. 提交並推送：
   ```bash
   git add .
   git commit -m "feat: 添加 Stage 2 多階段 CI/CD 流程"
   git push origin main
   ```

## 🎓 Pipeline 架構解析

### 📊 執行流程圖
```
prepare: [check_environment] [install_dependencies]
   ↓
build:   [code_quality_check] [security_scan]
   ↓  
test:    [unit_tests] [integration_tests]
   ↓
deploy:  [deploy_staging] → [deploy_production] (manual)
```

### 🔄 並行 vs 序列執行

**並行執行（同一 stage 內）：**
- `check_environment` 和 `install_dependencies` 同時執行
- `code_quality_check` 和 `security_scan` 同時執行
- `unit_tests` 和 `integration_tests` 同時執行

**序列執行（不同 stages 間）：**
- prepare 完成後才執行 build
- build 完成後才執行 test
- test 完成後才執行 deploy

### 🎮 關鍵控制字段

| 關鍵字 | 功能 | 使用場景 |
|--------|------|----------|
| `only: - main` | 只在 main 分支執行 | 生產部署 |
| `when: manual` | 需要手動觸發 | 重要的部署步驟 |
| `allow_failure: true` | 允許失敗不影響流程 | 安全掃描、非關鍵檢查 |

## 🧪 應用程式功能

### Flask Web 應用 (`app.py`)
- **主頁面** (`/`)：歡迎訊息和系統資訊
- **健康檢查** (`/health`)：應用程式狀態檢查
- **API 資訊** (`/api/info`)：應用程式版本資訊

### 測試涵蓋範圍 (`test_app.py`)
- **單元測試**：測試個別函數功能
- **API 測試**：測試所有 HTTP 端點
- **整合測試**：測試應用程式整體運作

### 品質保證工具
- **flake8**：程式碼風格檢查
- **bandit**：安全漏洞掃描
- **pytest**：測試框架和覆蓋率報告

## 🔍 學習重點詳解

### 1. Stage 設計原則
每個 stage 都有明確的目的：
- **prepare**: 環境準備，確保後續步驟能順利執行
- **build**: 程式碼檢查，確保品質和安全性
- **test**: 功能驗證，確保程式碼正確運作
- **deploy**: 部署發布，將程式碼交付到目標環境

### 2. 錯誤處理策略
- **嚴格模式**：測試失敗立即停止 pipeline
- **寬鬆模式**：安全掃描失敗不阻止流程（`allow_failure: true`）
- **條件部署**：只有 main 分支才能部署到生產環境

### 3. GitLab CI 變數活用
```yaml
script:
  - echo "專案：$CI_PROJECT_NAME"
  - echo "分支：$CI_COMMIT_BRANCH" 
  - echo "版本：$CI_COMMIT_SHORT_SHA"
```

## ✅ 完成檢查清單

學完這個階段後，你應該能夠：

- [ ] 設計 4 階段的完整 CI/CD 流程
- [ ] 理解 jobs 並行和序列執行的差異
- [ ] 使用條件控制 (`only`, `when`, `allow_failure`)
- [ ] 建立包含測試的 Flask 應用程式
- [ ] 整合程式碼品質檢查工具
- [ ] 設計漸進式部署策略（staging → production）
- [ ] 在 GitLab 介面觀察 Pipeline 執行過程

## 🚀 下一步

完成這個階段後，你可以進入：
**Stage 3: 環境變數和配置** - 學習管理不同環境的配置

---

**🎉 恭喜！你現在已經掌握了企業級 CI/CD 的核心技能！**


