# GitLab CI/CD 完整學習指南

## 🎯 學習路線圖

### 🏗️ 專案重構完成 ✅
- [x] 重新設計為階段性學習結構
- [x] 建立 7 個獨立學習階段
- [x] 每個階段包含完整的學習材料
- [x] 本地測試腳本 (Windows + Linux/Mac)

### 階段一：基礎入門 ✅
- [x] 理解 CI/CD 概念
- [x] 建立第一個 `.gitlab-ci.yml`
- [x] Hello World Pipeline
- [x] GitLab CI 變數使用

### 階段二：多 Jobs 和 Stages ✅
- [x] 建立完整的 CI/CD 流程
- [x] 理解 stages 執行順序
- [x] 學習 job 並行執行
- [x] 掌握分支和觸發策略
- [x] Flask 應用和測試整合

### 階段三：環境變數和配置 ✅
- [x] 多層級變數系統設計
- [x] 快取機制和 Artifacts 管理
- [x] 機密資訊安全處理
- [x] 多環境配置策略
- [x] 配置驗證和報告系統

### 階段四：條件執行 ✅
- [x] 複雜分支規則設計
- [x] 功能分支 CI/CD 策略
- [x] 合併請求自動化處理
- [x] 智能觸發機制實作

### 階段五：快取和 Artifacts ✅
- [x] 大型專案快取策略
- [x] 分散式快取管理
- [x] Docker 建置優化
- [x] 建置產出物版本管理

### 階段六：安全掃描和測試 ✅
- [x] SAST/DAST 安全掃描整合
- [x] 依賴漏洞檢查 (Safety)
- [x] 程式碼覆蓋率分析
- [x] 品質門檻設定

### 階段七：部署策略 ✅
- [x] 容器化部署流程
- [x] Kubernetes 部署策略
- [x] Helm Charts 管理
- [x] 微服務 CI/CD 架構

### 階段八：真實部署 ✅
- [x] 企業級 Docker 部署流程
- [x] SSH 遠端部署自動化
- [x] 零停機滾動更新策略
- [x] 健康檢查和自動回滾

**當前成果：**
- 🏗️ 完整的階段性學習架構，包含 8 個學習階段
- 📁 每個階段都有獨立的資料夾和完整學習材料
- 🧪 本地測試腳本支援 Windows 和 Linux/Mac
- 📚 詳細的學習路徑和最佳實踐指南
- 🎯 企業級 CI/CD 技能涵蓋：基礎→進階→專家→真實部署
- 🚀 真實世界部署流程，涵蓋完整的企業級 Docker 部署

## 🏗️ 新的專案結構

```
cicd-allyouneed/
├── 📁 stage1-basics/              # ✅ 階段一：基礎入門
│   ├── .gitlab-ci.yml.example     # Hello World Pipeline
│   ├── simple_app.py              # 最簡單的應用
│   ├── local_test.bat/.sh         # 本地測試腳本
│   └── README.md                  # 階段說明
│
├── 📁 stage2-multi-jobs/          # ✅ 階段二：多任務流程
│   ├── .gitlab-ci.yml.example     # 4階段完整流程
│   ├── app.py + test_app.py       # Flask 應用和測試
│   ├── requirements.txt           # 依賴清單
│   └── README.md                  # 階段說明
│
├── 📁 stage3-variables/           # ✅ 階段三：配置管理
│   ├── .gitlab-ci.yml.example     # 變數、快取、Artifacts
│   ├── config_app.py              # 配置管理應用
│   ├── configs/                   # 多環境配置
│   └── README.md                  # 階段說明
│
├── 📁 stage4-conditions/          # ✅ 階段四：條件執行
│   ├── .gitlab-ci.yml.example     # 分支策略和條件執行
│   ├── feature_app.py             # 功能分支應用
│   └── README.md                  # 階段說明
│
├── 📁 stage5-cache-artifacts/     # ✅ 階段五：快取優化
│   ├── .gitlab-ci.yml.example     # 進階快取和 Artifacts
│   ├── build_app.py + Dockerfile  # Docker 建置應用
│   └── README.md                  # 階段說明
│
├── 📁 stage6-security-tests/      # ✅ 階段六：安全測試
│   ├── .gitlab-ci.yml.example     # 安全掃描和品質保證
│   ├── security_app.py            # 安全型應用
│   └── README.md                  # 階段說明
│
├── 📁 stage7-deployment/          # ✅ 階段七：部署策略
│   ├── .gitlab-ci.yml.example     # 容器化和 K8s 部署
│   ├── deployment_app.py          # 微服務應用
│   ├── k8s/ + helm/               # Kubernetes 和 Helm 配置
│   └── README.md                  # 階段說明
│
├── 📁 stage8-real-deployment/     # ✅ 階段八：真實部署
│   ├── .gitlab-ci.yml.example     # 企業級部署流程
│   ├── deployment_app.py          # 真實世界應用
│   ├── Dockerfile                 # 多階段建置
│   ├── deployment_guide.md        # 詳細部署指南
│   └── README.md                  # 階段說明
├── 📁 docs/                       # 📚 完整學習文檔
├── .gitlab-ci.yml                 # 當前使用的 Pipeline
├── README.md                      # 專案總覽
└── LEARNING_PATH.md               # 詳細學習路徑
```

## 🎓 已掌握的關鍵技能

### 💡 基礎技能 (Stage 1)
- Pipeline、Stage、Job 概念理解
- GitLab CI YAML 語法掌握
- 內建環境變數使用
- Runner 和 tags 配置

### 🔧 中級技能 (Stage 2)
- 4 階段 CI/CD 流程設計：prepare → build → test → deploy
- 並行 vs 序列執行控制
- 條件執行：`only`、`when`、`allow_failure`
- 實際應用開發和測試整合

### 🏢 高級技能 (Stage 3)
- 多層級變數系統：全域、Job、GitLab UI
- 快取策略和效能優化
- Artifacts 跨 Job 檔案傳遞
- 多環境配置管理
- 機密資訊安全處理
- 配置驗證和報告系統

### 🚀 專家技能 (Stage 4-6)
- 複雜分支策略和條件觸發
- Docker 建置優化和多階段建置
- 安全掃描整合：Bandit、Safety
- 程式碼覆蓋率和品質門檻
- 大型專案快取管理
- 依賴漏洞檢查自動化

### 🏆 企業級技能 (Stage 7-8)
- Kubernetes 部署和服務編排
- Helm Charts 套件管理
- 微服務 CI/CD 架構設計
- 企業級 Docker 部署流程
- SSH 遠端部署自動化
- 零停機滾動更新策略
- 健康檢查和自動回滾機制

### 📊 Pipeline 進化歷程
```
Stage 1: [hello_world] [environment_info]
         (2 個 jobs，基礎概念)

Stage 2: prepare → build → test → deploy
         (8 個 jobs，完整流程)

Stage 3: setup → build → test → package → deploy
         (9 個 jobs，企業級配置)

Stage 4: 條件觸發 + 分支策略
         (智能執行，功能分支)

Stage 5: Docker 建置 + 進階快取
         (建置優化，檔案管理)

Stage 6: 安全掃描 + 品質保證
         (SAST/DAST，漏洞檢查)

Stage 7: K8s 部署 + 微服務
         (容器編排，服務網格)

Stage 8: 真實部署 + 零停機更新
         (企業級流程，SSH 部署)
```

## 🎓 GitLab CI 預定義變數

| 變數名稱 | 說明 | 範例 |
|---------|------|------|
| `CI_COMMIT_SHA` | 當前提交的 SHA | `a1b2c3d4...` |
| `CI_COMMIT_BRANCH` | 當前分支名稱 | `main` |
| `CI_PROJECT_NAME` | 專案名稱 | `cicd-allyouneed` |
| `CI_RUNNER_DESCRIPTION` | Runner 描述 | `gitlab-gitlab-runner-8cb8c594b-vth5b` |
| `CI_PIPELINE_ID` | Pipeline ID | `12345` |

## 🎉 完整學習之旅已達成！

### 🏆 所有階段均已完成
你已經成功掌握了從基礎到企業級的完整 CI/CD 技能：

**🎯 基礎掌握 (Stage 1-3)**
- Pipeline 設計和概念理解
- 多階段 CI/CD 流程建置  
- 環境變數和配置管理

**🚀 進階技能 (Stage 4-6)**
- 條件執行和分支策略
- Docker 建置和快取優化
- 安全掃描和品質保證

**🏆 專家級技能 (Stage 7-8)**
- Kubernetes 和微服務部署
- 企業級真實部署流程
- 零停機滾動更新策略

## 🎯 學習成就解鎖

### 🥉 入門級成就 (Stage 1-2 完成) ✅
- [x] **First Pipeline** - 成功執行第一個 GitLab Pipeline
- [x] **Multi-Stage Master** - 掌握多階段 CI/CD 流程
- [x] **Job Controller** - 理解並行和序列執行

### 🥈 進階級成就 (Stage 3-4 完成) ✅
- [x] **Config Master** - 精通環境變數和配置管理
- [x] **Cache Optimizer** - 掌握快取策略優化
- [x] **Artifact Manager** - 熟練使用 Artifacts 傳遞
- [x] **Branch Strategist** - 設計複雜分支策略

### 🥇 專家級成就 (Stage 5-7 完成) ✅
- [x] **Security Guardian** - 整合安全掃描和測試
- [x] **Docker Expert** - 精通容器建置和優化
- [x] **K8s Architect** - 掌握 Kubernetes 部署策略

### 🏆 大師級成就 (Stage 8 完成) ✅
- [x] **Deployment Master** - 精通企業級部署流程
- [x] **Zero-Downtime Pro** - 掌握零停機滾動更新
- [x] **DevOps Engineer** - 具備完整 DevOps 技能

## 🚀 使用方式

### 🎯 方式一：順序學習（推薦新手）

```bash
# 1. 從基礎開始
cd stage1-basics
cat README.md              # 閱讀學習目標
./local_test.sh            # 本地測試 (Linux/Mac)
# 或 local_test.bat        # 本地測試 (Windows)

# 2. 部署到 GitLab
cp .gitlab-ci.yml.example ../.gitlab-ci.yml
git add . && git commit -m "feat: Stage 1 學習"
git push origin main

# 3. 進入下一階段
cd ../stage2-multi-jobs
# 重複上述步驟...
```

### ⚡ 方式二：快速體驗（有經驗者）

```bash
# 直接體驗最完整的配置
cp stage3-variables/.gitlab-ci.yml.example .gitlab-ci.yml

# 設定 GitLab Variables (Settings > CI/CD > Variables)
# - STAGING_DATABASE_URL, STAGING_API_KEY
# - PRODUCTION_DATABASE_URL, PRODUCTION_API_KEY

git add . && git commit -m "feat: 完整 CI/CD 流程"
git push origin main
```

### 📚 學習資源

- 📖 **專案總覽**：`README.md`
- 🎓 **學習路徑**：`LEARNING_PATH.md`  
- 📁 **階段說明**：每個 `stage*/README.md`
- 🧪 **本地測試**：每個階段的 `local_test.*`

## 🛠️ 技術要求

### 環境需求
- Python 3.x
- GitLab Runner (#88 wd-5P5wkc)
- Runner 標籤：`analytics`, `devops`

### 學習時間估計
- **快速路徑**：1-2週 (有開發經驗)
- **穩健路徑**：3-4週 (CI/CD 新手)
- **深度路徑**：6-8週 (成為團隊專家)

---
**專案完成時間：** 2025年8月  
**Runner 配置：** #88 (wd-5P5wkc) - analytics, devops  
**專案狀態：** 🎉 所有 8 個學習階段均已完成！

### 🎯 最新成就
- ✅ **8 個完整學習階段** - 從基礎到企業級的完整 CI/CD 技能
- ✅ **真實部署流程** - 包含 SSH 遠端部署和零停機更新
- ✅ **CI/CD 問題修復** - 解決了重複路由和測試語法錯誤
- ✅ **完整文檔體系** - 詳細的學習指南和部署指南

**🚀 你現在擁有完整的 DevOps CI/CD 技能！**
