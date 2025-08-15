# 🚀 GitLab CI/CD 階段性學習專案

歡迎來到 GitLab CI/CD 的完整學習之旅！這個專案將帶你從零開始，循序漸進地掌握所有 CI/CD 技能。

## 🎯 專案特色

✅ **階段性學習**：7 個漸進式學習階段  
✅ **實際案例**：每階段都有可運行的真實應用  
✅ **本地測試**：Windows 和 Linux/Mac 本地測試腳本  
✅ **完整文檔**：詳細的學習指南和概念解析  
✅ **企業級技能**：涵蓋生產環境所需的所有技術  

## 📚 學習路線圖

| 階段 | 名稱 | 狀態 | 學習重點 | 應用類型 |
|------|------|------|----------|----------|
| 1️⃣ | [基礎入門](stage1-basics/) | ✅ 完成 | Pipeline、Stage、Job 概念 | Hello World 應用 |
| 2️⃣ | [多 Jobs 和 Stages](stage2-multi-jobs/) | ✅ 完成 | 完整 CI/CD 流程設計 | Flask Web 應用 |
| 3️⃣ | [環境變數和配置](stage3-variables/) | ✅ 完成 | 配置管理、快取、Artifacts | 配置驅動應用 |
| 4️⃣ | [條件執行](stage4-conditions/) | ✅ 完成 | 分支策略、觸發條件 | 功能分支應用 |
| 5️⃣ | [快取和 Artifacts](stage5-cache-artifacts/) | ✅ 完成 | 效能優化、檔案管理 | Docker 建置應用 |
| 6️⃣ | [安全和測試](stage6-security-tests/) | ✅ 完成 | 安全掃描、品質保證 | 安全型應用 |
| 7️⃣ | [部署策略](stage7-deployment/) | ✅ 完成 | 容器化、微服務部署 | K8s 生產級應用 |
| 8️⃣ | [真實部署](stage8-real-deployment/) | ✅ 完成 | 企業級 Docker 部署 | 真實世界應用 |

## 🗂️ 專案結構

```
cicd-allyouneed/
├── 📁 stage1-basics/              # 🎯 階段一：基礎入門
│   ├── .gitlab-ci.yml.example     # Hello World Pipeline
│   ├── simple_app.py              # 最簡單的 Python 應用
│   ├── local_test.bat/.sh         # 本地測試腳本
│   └── README.md                  # 階段說明
│
├── 📁 stage2-multi-jobs/          # 🎯 階段二：多任務流程
│   ├── .gitlab-ci.yml.example     # 4階段完整流程
│   ├── app.py                     # Flask Web 應用
│   ├── test_app.py                # 單元測試
│   ├── requirements.txt           # 依賴清單
│   └── README.md                  # 階段說明
│
├── 📁 stage3-variables/           # 🎯 階段三：配置管理
│   ├── .gitlab-ci.yml.example     # 變數和快取範例
│   ├── config_app.py              # 配置管理應用
│   ├── test_config_app.py         # 配置測試
│   ├── configs/                   # 多環境配置
│   │   ├── development.env
│   │   ├── staging.env
│   │   └── production.env
│   └── README.md                  # 階段說明
│
├── 📁 stage4-conditions/          # 🎯 階段四：條件執行
│   ├── .gitlab-ci.yml.example     # 分支策略和條件執行
│   ├── feature_app.py             # 功能分支應用
│   └── README.md                  # 階段說明
│
├── 📁 stage5-cache-artifacts/     # 🎯 階段五：快取優化  
│   ├── .gitlab-ci.yml.example     # 進階快取和 Artifacts
│   ├── build_app.py + Dockerfile  # Docker 建置應用
│   └── README.md                  # 階段說明
│
├── 📁 stage6-security-tests/      # 🎯 階段六：安全測試
│   ├── .gitlab-ci.yml.example     # 安全掃描和品質保證
│   ├── security_app.py            # 安全型應用
│   └── README.md                  # 階段說明
│
├── 📁 stage7-deployment/          # 🎯 階段七：部署策略
│   ├── .gitlab-ci.yml.example     # 容器化和 K8s 部署
│   ├── deployment_app.py          # 微服務應用
│   ├── k8s/                       # Kubernetes 配置
│   └── README.md                  # 階段說明
│
├── 📁 stage8-real-deployment/     # 🎯 階段八：真實部署
│   ├── .gitlab-ci.yml.example     # 企業級部署流程
│   ├── deployment_app.py          # 真實世界應用
│   ├── Dockerfile                 # 多階段建置
│   ├── deployment_guide.md        # 部署指南
│   └── README.md                  # 階段說明
├── 📁 docs/                       # 📚 完整文檔
├── .gitlab-ci.yml                 # 當前使用的 Pipeline
├── README.md                      # 本檔案
└── LEARNING_PATH.md               # 詳細學習路徑
```

## 🚀 快速開始

### 方式一：順序學習（推薦）

從第一階段開始，逐步學習：

```bash
# 1. 進入階段一
cd stage1-basics

# 2. 閱讀說明
cat README.md

# 3. 本地測試
./local_test.sh    # Linux/Mac
# 或
local_test.bat     # Windows

# 4. 部署到 GitLab
cp .gitlab-ci.yml.example ../.gitlab-ci.yml
git add . && git commit -m "feat: Stage 1 基礎學習"
git push origin main
```

### 方式二：快速體驗

想直接看到完整的 CI/CD 流程：

```bash
# 使用最完整的階段三配置
cp stage3-variables/.gitlab-ci.yml.example .gitlab-ci.yml
git add . && git commit -m "feat: 完整 CI/CD 流程"
git push origin main
```

## 🎓 你的 Runner 配置

確保你的 GitLab Runner 配置正確：

- **Runner ID**: #88 (wd-5P5wkc)
- **Runner 名稱**: gitlab-gitlab-runner-8cb8c594b-vth5b
- **標籤**: `analytics`, `devops`

所有的 `.gitlab-ci.yml.example` 都已配置使用這些標籤。

## 📊 學習進度追蹤

### 🎯 基礎技能 ✅ 完成
- [x] **Stage 1 完成**: 理解 Pipeline、Stage、Job 概念
- [x] **Stage 2 完成**: 掌握多階段 CI/CD 流程設計
- [x] **Stage 3 完成**: 學會環境變數和配置管理

### 🔧 進階技能 ✅ 完成
- [x] **Stage 4 完成**: 掌握條件執行和分支策略
- [x] **Stage 5 完成**: 精通快取和 Artifacts 管理
- [x] **Stage 6 完成**: 實作安全掃描和品質保證

### 🚀 專家技能 ✅ 完成
- [x] **Stage 7 完成**: 精通部署策略和容器化
- [x] **Stage 8 完成**: 掌握企業級真實部署流程

### 🎉 學習成就解鎖
- 🥉 **CI/CD 入門者** - 完成基礎 Pipeline 設計
- 🥈 **自動化工程師** - 掌握完整 CI/CD 流程  
- 🥇 **DevOps 專家** - 精通企業級部署策略

## 🛠️ 每個階段你將學到

### 📚 Stage 1: 基礎入門
```yaml
# 學習重點
- Pipeline 基本概念
- GitLab CI YAML 語法
- Runner 和 tags 使用
- 內建環境變數

# 實際技能
- 建立第一個 .gitlab-ci.yml
- 使用 GitLab 預定義變數
- 觀察 Pipeline 執行過程
```

### 📚 Stage 2: 多 Jobs 和 Stages
```yaml
# 學習重點
- 4 階段流程設計
- 並行 vs 序列執行
- 條件控制語法
- 實際應用開發

# 實際技能
- Flask 應用和測試
- 程式碼品質檢查
- 部署策略設計
```

### 📚 Stage 3: 環境變數和配置
```yaml
# 學習重點
- 多層級變數系統
- 快取機制優化
- Artifacts 檔案傳遞
- 機密資訊管理

# 實際技能
- GitLab Variables 設定
- 多環境配置管理
- 建置優化策略
```

### 📚 Stage 4: 條件執行
```yaml
# 學習重點
- 分支策略設計
- 條件觸發機制
- 功能分支 CI/CD
- 合併請求自動化

# 實際技能
- only/except 規則設計
- 智能觸發策略
- 分支保護和驗證
```

### 📚 Stage 5: 快取和 Artifacts
```yaml
# 學習重點
- 進階快取策略
- Docker 建置優化
- 分散式快取管理
- 建置產出物管理

# 實際技能
- Docker 多階段建置
- 快取層設計
- 檔案版本管理
```

### 📚 Stage 6: 安全和測試
```yaml
# 學習重點
- SAST/DAST 安全掃描
- 依賴漏洞檢查
- 程式碼覆蓋率分析
- 品質門檻設定

# 實際技能
- Bandit 安全掃描
- Safety 漏洞檢查
- SonarQube 整合
```

### 📚 Stage 7: 部署策略
```yaml
# 學習重點
- Kubernetes 部署
- Helm Charts 管理
- 藍綠部署策略
- 微服務架構

# 實際技能
- K8s YAML 編寫
- Helm 套件管理
- 服務網格配置
```

### 📚 Stage 8: 真實部署
```yaml
# 學習重點
- 企業級部署流程
- SSH 遠端部署
- 零停機滾動更新
- 健康檢查和回滾

# 實際技能
- Docker Registry 管理
- 生產環境部署
- 監控和告警設定
```

## 🔧 在 GitLab 中設定機密變數

對於 Stage 3 及以後的階段，你需要在 GitLab 中設定機密變數：

1. 進入你的 GitLab 專案
2. 選擇 **Settings** > **CI/CD**
3. 展開 **Variables** 部分
4. 添加以下變數：

| 變數名稱 | 值 | 環境 | 說明 |
|---------|---|------|------|
| `STAGING_DATABASE_URL` | `postgresql://staging...` | staging | 測試環境資料庫 |
| `STAGING_API_KEY` | `your-staging-key` | staging | 測試環境 API 金鑰 |
| `PRODUCTION_DATABASE_URL` | `postgresql://prod...` | production | 生產環境資料庫 |
| `PRODUCTION_API_KEY` | `your-production-key` | production | 生產環境 API 金鑰 |

## 📖 詳細學習資源

- 📋 [完整學習路徑](LEARNING_PATH.md) - 詳細的學習計劃和時程安排
- 📚 [最佳實踐指南](docs/) - 企業級 CI/CD 最佳實踐
- 🔧 [故障排除指南](docs/) - 常見問題和解決方案

## 💡 學習建議

### 🎯 給初學者
1. **按順序學習**：從 Stage 1 開始，不要跳躍
2. **實際操作**：每個階段都要在本地和 GitLab 實際執行
3. **理解概念**：不只是復製代碼，要理解每個配置的作用

### 🚀 給有經驗的開發者
1. **快速瀏覽**：可以快速瀏覽前幾個階段
2. **重點學習**：專注於你不熟悉的概念（如 Artifacts、快取）
3. **企業應用**：思考如何將這些技術應用到你的專案

### 🏢 給團隊管理者
1. **標準化流程**：使用這些範例建立團隊標準
2. **培訓計劃**：作為團隊 CI/CD 培訓教材
3. **最佳實踐**：參考安全和部署策略

## 🤝 參與貢獻

這個專案持續改進中，歡迎：

- 🐛 回報問題和 Bug
- 💡 提供改進建議
- 📚 補充說明文檔
- 🚀 分享使用經驗

## 📞 獲得幫助

如果在學習過程中遇到問題：

1. 📖 先查看對應階段的 README.md
2. 🔍 檢查本地測試腳本的輸出
3. 📊 觀察 GitLab Pipeline 的執行日誌
4. 💬 在專案中提出 Issue

---

**🎉 開始你的 GitLab CI/CD 學習之旅吧！**

> 記住：每個專家都曾經是初學者。重要的是開始行動，持續學習，不斷實踐！